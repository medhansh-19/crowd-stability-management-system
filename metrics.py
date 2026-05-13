"""
CSMS Metrics Module - IMPROVED VERSION
Features:
- Multi-frame validation (5-frame buffer before raising CSI)
- Temporal smoothing to prevent single-frame spikes
- Historical baseline calibration from database
- Stricter danger signal requirements
"""

import numpy as np
from typing import List, Dict, Tuple
import config
from collections import deque


class MetricsEngine:
    """
    Calculates all crowd metrics and CSI with ENHANCED ACCURACY
    """
    
    def __init__(self, frame_width: int, frame_height: int):
        """
        Initialize metrics engine
        
        Args:
            frame_width: Width of video frame
            frame_height: Height of video frame
        """
        self.frame_width = frame_width
        self.frame_height = frame_height
        self.frame_area = frame_width * frame_height
        
        # History for trend detection - EXTENDED
        self.density_history = deque(maxlen=30)  # Increased from 10
        self.movement_history = deque(maxlen=30)
        self.csi_history = deque(maxlen=30)
        
        # NEW: Multi-frame validation buffers
        self.raw_csi_buffer = deque(maxlen=5)  # Last 5 raw CSI values
        self.danger_signal_buffer = deque(maxlen=5)  # Last 5 danger counts
        
        # NEW: Scene baseline (learned from historical data)
        self.baseline_csi = 0
        self.baseline_density = 0
        self.baseline_movement = 100
        self.baseline_calibrated = False
        
        # NEW: Sustained alert tracking
        self.high_csi_frames = 0  # Consecutive frames with high CSI
        self.critical_threshold_frames = 5  # Must sustain for 5 frames
        
    def set_baseline_from_history(self, historical_metrics: Dict):
        """
        Calibrate baseline from database historical trends
        
        Args:
            historical_metrics: Dict with 'avg_csi', 'avg_density', 'avg_movement'
        """
        if historical_metrics and historical_metrics.get('has_data', False):
            self.baseline_csi = historical_metrics.get('avg_csi', 0)
            self.baseline_density = historical_metrics.get('avg_density', 0)
            self.baseline_movement = historical_metrics.get('avg_movement', 100)
            self.baseline_calibrated = True
            print(f"✅ Baseline calibrated: CSI={self.baseline_csi:.1f}, "
                  f"Density={self.baseline_density:.3f}, Movement={self.baseline_movement:.1f}")
        else:
            # Use conservative defaults
            self.baseline_csi = 15  # Low baseline
            self.baseline_density = 0.1
            self.baseline_movement = 80
            print("⚠️  No historical data - using conservative defaults")
    
    def calculate_movement_stability(self, 
                                     detections: List[Dict]) -> float:
        """
        Calculate movement stability score (0-100)
        Higher = more stable
        
        Args:
            detections: List of detections with movement data
        
        Returns:
            Movement stability score
        """
        if not detections:
            return 100.0  # Empty = stable
        
        # Count people moving smoothly
        moving_count = 0
        total_movement = 0
        erratic_count = 0
        
        for det in detections:
            movement = det.get('movement', 0)
            total_movement += movement
            
            if movement > config.MOVEMENT_THRESHOLD:
                moving_count += 1
                
            # NEW: Detect erratic movement (very high speed)
            if movement > 30:  # Unusually fast = panic
                erratic_count += 1
        
        # Calculate percentage of people moving
        movement_ratio = moving_count / len(detections) if detections else 0
        
        # Calculate average movement magnitude
        avg_movement = total_movement / len(detections) if detections else 0
        
        # NEW: Erratic movement penalty
        erratic_ratio = erratic_count / len(detections) if detections else 0
        
        # IMPROVED Stability logic:
        # Good: Many people moving at steady pace (5-20 movement units)
        # Bad: Too few moving OR too fast (erratic)
        
        if 5 <= avg_movement <= 20 and movement_ratio > 0.3:
            # Smooth, steady flow - BEST case
            stability_score = 90 - (erratic_ratio * 40)
        elif movement_ratio > config.STABILITY_GOOD and avg_movement < 25:
            # Good flow, slightly faster
            stability_score = 75 - (avg_movement * 1.5) - (erratic_ratio * 30)
        elif movement_ratio < config.STABILITY_POOR:
            # Too many stopped - BAD
            stability_score = max(20, 50 - (50 * (1 - movement_ratio)))
        else:
            # Middle ground
            stability_score = 60 - (erratic_ratio * 30)
        
        return max(0, min(100, stability_score))
    
    def calculate_density(self, detections: List[Dict]) -> float:
        """
        Calculate crowd density (people per unit area)
        
        Args:
            detections: List of detections
        
        Returns:
            Density value (0-1 normalized)
        """
        if not detections:
            return 0.0
        
        # Simple density: people / area
        density = len(detections) / (self.frame_area / 10000)  # Normalize
        
        # Cap at 1.0
        return min(1.0, density)
    
    def calculate_density_score(self, 
                                detections: List[Dict],
                                movement_stability: float) -> float:
        """
        Calculate density risk score with context (0-100)
        IMPROVED: Uses baseline calibration
        
        Args:
            detections: List of detections
            movement_stability: Current movement stability score
        
        Returns:
            Density risk score
        """
        density = self.calculate_density(detections)
        
        # NEW: Compare to baseline
        if self.baseline_calibrated:
            density_increase = (density - self.baseline_density) / (self.baseline_density + 0.1)
            # Only flag if density is SIGNIFICANTLY above baseline
            if density_increase < 0.3:  # Less than 30% increase
                return min(20, density * 20)  # Keep score low
        
        # Context-aware density scoring (STRICTER)
        if density < config.DENSITY_LOW:
            score = 0
        elif density < config.DENSITY_MEDIUM:
            # Medium density - MORE lenient if moving well
            if movement_stability > 75:
                score = 15  # Lower than before
            else:
                score = 40
        elif density < config.DENSITY_HIGH:
            # High density - check movement
            if movement_stability > 70:
                score = 35  # Lower than before
            else:
                score = 65
        else:
            # Very high density - CRITICAL only if NOT flowing
            if movement_stability > 65:
                score = 55  # Lower than before
            else:
                score = 85
        
        return score
    
    def detect_bottlenecks(self, 
                          detections: List[Dict],
                          zones: List[Dict]) -> Tuple[float, Dict]:
        """
        Detect bottleneck conditions - IMPROVED with stricter thresholds
        
        Args:
            detections: List of detections
            zones: List of zones
        
        Returns:
            Tuple of (bottleneck_score, zone_densities)
        """
        from utils import point_in_zone
        
        if not detections:
            return 0.0, {}
        
        # Count people per zone
        zone_counts = {zone['label']: 0 for zone in zones}
        
        for det in detections:
            center = det['center']
            for zone in zones:
                if point_in_zone(center, zone):
                    zone_counts[zone['label']] += 1
                    break
        
        # Calculate zone densities
        zone_densities = {}
        zone_area = self.frame_area / len(zones)
        
        for label, count in zone_counts.items():
            zone_densities[label] = count / (zone_area / 10000)
        
        # NEW: Detect bottleneck ONLY if imbalance is severe
        avg_density = np.mean(list(zone_densities.values()))
        max_density = max(zone_densities.values()) if zone_densities else 0
        
        if avg_density > 0:
            density_ratio = max_density / avg_density
            
            # STRICTER: Need 3x imbalance (was 1/config.BOTTLENECK_RATIO)
            if density_ratio > 3.0:
                # Severe imbalance confirmed
                bottleneck_score = min(100, (density_ratio - 3.0) * 40)
            else:
                bottleneck_score = 0
        else:
            bottleneck_score = 0
        
        return bottleneck_score, zone_densities
    
    def detect_behavior_change(self, 
                               current_metrics: Dict) -> float:
        """
        Detect sudden behavior changes - IMPROVED with baseline
        
        Args:
            current_metrics: Current frame metrics
        
        Returns:
            Behavior change score (0-100)
        """
        # Need MORE history now (15 frames instead of 5)
        if len(self.movement_history) < 15:
            return 0.0
        
        # Compare recent movement to historical average
        recent_avg = np.mean(list(self.movement_history)[-5:])
        older_avg = np.mean(list(self.movement_history)[-15:-5])
        current = current_metrics.get('movement_stability', 100)
        
        # NEW: Use baseline if available
        if self.baseline_calibrated:
            baseline_ref = self.baseline_movement
        else:
            baseline_ref = older_avg
        
        if baseline_ref > 0:
            # Calculate deviation from baseline
            change_ratio = abs(current - baseline_ref) / baseline_ref
            
            # STRICTER: Need 50% change (was 30%)
            if change_ratio > 0.5:
                behavior_score = min(100, change_ratio * 80)
            else:
                behavior_score = 0
        else:
            behavior_score = 0
        
        return behavior_score
    
    def calculate_csi(self, detections: List[Dict], 
                      zones: List[Dict]) -> Dict:
        """
        Calculate Crowd Stability Index and all metrics
        COMPLETELY REENGINEERED FOR ACCURACY
        
        Args:
            detections: List of detections
            zones: List of zones
        
        Returns:
            Dictionary with all metrics and VALIDATED CSI
        """
        # Calculate individual metrics
        movement_stability = self.calculate_movement_stability(detections)
        density_score = self.calculate_density_score(detections, movement_stability)
        bottleneck_score, zone_densities = self.detect_bottlenecks(detections, zones)
        
        # Store in history
        self.movement_history.append(movement_stability)
        self.density_history.append(density_score)
        
        # Detect behavior change
        current_metrics = {'movement_stability': movement_stability}
        behavior_score = self.detect_behavior_change(current_metrics)
        
        # Advanced metrics
        velocities = [det.get('movement', 0) for det in detections]
        avg_velocity = np.mean(velocities) if velocities else 0
        velocity_variance = np.var(velocities) if velocities else 0
        
        # Directional coherence
        directions = [det.get('direction', (0, 0)) for det in detections]
        if directions and len(directions) > 1:
            avg_dir_x = np.mean([d[0] for d in directions])
            avg_dir_y = np.mean([d[1] for d in directions])
            avg_magnitude = np.sqrt(avg_dir_x**2 + avg_dir_y**2)
            
            if avg_magnitude > 0:
                coherences = []
                for dx, dy in directions:
                    magnitude = np.sqrt(dx**2 + dy**2)
                    if magnitude > 0:
                        coherence = (dx * avg_dir_x + dy * avg_dir_y) / (magnitude * avg_magnitude)
                        coherences.append(coherence)
                directional_coherence = np.mean(coherences) if coherences else 0
            else:
                directional_coherence = 0
        else:
            directional_coherence = 0
        
        # IMPROVED: Crowd pressure (much stricter)
        stopped_count = sum(1 for det in detections if det.get('movement', 0) < 1.5)  # Stricter threshold
        if detections:
            stopped_ratio = stopped_count / len(detections)
            density = self.calculate_density(detections)
            
            # Only flag pressure if BOTH high density AND high stopped ratio
            if density > 0.5 and stopped_ratio > 0.75:  # VERY strict
                pressure_index = (density * 100) * (1 + stopped_ratio)
            else:
                pressure_index = (density * 30) * stopped_ratio  # Much lower baseline
        else:
            pressure_index = 0
        
        # IMPROVED: Panic probability (MUCH stricter)
        panic_factors = []
        
        # Only add factors for EXTREME conditions
        if self.calculate_density(detections) > 0.6:  # Very high density (was 0.5)
            panic_factors.append(0.25)
        
        if movement_stability < 15:  # Very low movement (was 20)
            panic_factors.append(0.25)
        
        if velocity_variance > 60:  # Very erratic (was 50)
            panic_factors.append(0.2)
        
        if directional_coherence < -0.4:  # Very chaotic (was -0.3)
            panic_factors.append(0.15)
        
        if bottleneck_score > 75:  # Severe bottleneck (was 70)
            panic_factors.append(0.15)
        
        panic_probability = sum(panic_factors) * 100
        
        # ==================================================================
        # CRITICAL: NEW CSI CALCULATION WITH MULTI-FRAME VALIDATION
        # ==================================================================
        
        # Step 1: Calculate raw CSI from core metrics
        base_csi = (
            (100 - movement_stability) * 0.30 +  # Movement is KEY indicator
            density_score * 0.25 +                # Density with context
            bottleneck_score * 0.25 +             # Severe bottlenecks
            behavior_score * 0.20                 # Sudden changes
        )
        
        # Step 2: Count STRICT danger signals
        danger_signals = 0
        
        if density_score > 75:  # Was 70
            danger_signals += 1
        if movement_stability < 25:  # Was 30
            danger_signals += 1
        if bottleneck_score > 65:  # Was 60
            danger_signals += 1
        if panic_probability > 60:  # Was 50
            danger_signals += 1
        if velocity_variance > 50:  # Was 40
            danger_signals += 1
        
        # Step 3: Store in buffer for multi-frame validation
        self.raw_csi_buffer.append(base_csi)
        self.danger_signal_buffer.append(danger_signals)
        
        # Step 4: ONLY raise CSI if sustained across multiple frames
        if len(self.raw_csi_buffer) >= 5:
            # Check if danger signals are CONSISTENT
            recent_danger_avg = np.mean(list(self.danger_signal_buffer))
            recent_csi_avg = np.mean(list(self.raw_csi_buffer))
            recent_csi_max = max(list(self.raw_csi_buffer))
            
            # Require SUSTAINED danger (not single spike)
            if recent_danger_avg >= 2.5:  # Average 2.5+ signals over 5 frames
                # Danger is sustained - use elevated CSI
                if danger_signals >= 3:
                    # Current frame also dangerous
                    amplification = 1 + (danger_signals * 0.12)
                    csi = min(100, base_csi * amplification)
                else:
                    # Use recent average (smoothed)
                    csi = min(100, recent_csi_avg * 1.15)
            elif recent_csi_max > 75:
                # At least one frame was very high recently
                if danger_signals >= 2:
                    # Current frame moderately dangerous
                    csi = min(100, base_csi * 1.1)
                else:
                    # Isolated spike - dampen
                    csi = min(75, base_csi * 0.85)
            else:
                # No sustained danger - apply strong dampening
                csi = base_csi * 0.6
        else:
            # Not enough frames yet - be very conservative
            csi = base_csi * 0.5
        
        # Step 5: BASELINE CALIBRATION
        if self.baseline_calibrated and csi < self.baseline_csi * 1.5:
            # CSI is close to baseline - further dampen
            csi = csi * 0.8
        
        # Step 6: FLOOR for sparse crowds with good movement
        if len(detections) < 5 and movement_stability > 70:
            csi = min(csi, 20)  # Hard cap at 20
        
        # Step 7: Track sustained high CSI
        if csi > 70:
            self.high_csi_frames += 1
        else:
            self.high_csi_frames = 0
        
        # Step 8: Final CSI with temporal smoothing
        self.csi_history.append(csi)
        
        if len(self.csi_history) >= 5:
            # Use weighted average: recent frames matter more
            weights = [0.1, 0.15, 0.2, 0.25, 0.3]  # Recent = higher weight
            smoothed_csi = np.average(list(self.csi_history)[-5:], weights=weights)
        else:
            smoothed_csi = csi
        
        # ==================================================================
        # COMPILE ALL METRICS
        # ==================================================================
        
        metrics = {
            # Core metrics
            'csi': smoothed_csi,  # FINAL smoothed CSI
            'raw_csi': base_csi,  # For debugging
            'danger_signals': danger_signals,
            'sustained_high': self.high_csi_frames >= self.critical_threshold_frames,
            'movement_stability': movement_stability,
            'density_score': density_score,
            'bottleneck_score': bottleneck_score,
            'behavior_score': behavior_score,
            'person_count': len(detections),
            'density': self.calculate_density(detections),
            'zone_densities': zone_densities,
            
            # Advanced metrics
            'avg_velocity': avg_velocity,
            'velocity_variance': velocity_variance,
            'directional_coherence': directional_coherence * 100,
            'pressure_index': min(100, pressure_index),
            'panic_probability': min(100, panic_probability),
            
            # Baseline info
            'baseline_csi': self.baseline_csi if self.baseline_calibrated else 0,
            'calibrated': self.baseline_calibrated,
            
            # Derived metrics
            'stopped_count': stopped_count,
            'moving_count': len(detections) - stopped_count,
        }
        
        return metrics
    
    def get_history(self) -> Dict:
        """
        Get historical data for visualization
        
        Returns:
            Dictionary with history arrays
        """
        return {
            'csi': list(self.csi_history),
            'density': list(self.density_history),
            'movement': list(self.movement_history)
        }
