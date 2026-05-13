"""
CSMS Alert System - ENHANCED VERSION
Features:
- Sustained alert tracking (must persist for multiple frames)
- Sound alert integration via HTML audio
- Alert escalation levels
- Historical alert logging
"""

import streamlit as st
from datetime import datetime
import time
from typing import Dict, List


class AlertSystem:
    """
    Intelligent alert system with SUSTAINED danger detection
    """
    
    def __init__(self):
        self.alert_history = []
        self.last_alert_time = 0
        self.alert_cooldown = 3  # seconds between alerts (reduced from 5)
        
        # NEW: Sustained alert tracking
        self.sustained_critical_frames = {}  # camera_id -> frame count
        self.sustained_threshold = 5  # Must be critical for 5 frames
        
        # NEW: Alert escalation
        self.alert_level = {}  # camera_id -> current alert level
        
    def analyze_risk_trend(self, csi_history: list, danger_signals: int, 
                          sustained_high: bool = False) -> dict:
        """
        Analyze if situation is escalating toward disaster
        IMPROVED: Requires sustained danger, not single spike
        
        Args:
            csi_history: Recent CSI values
            danger_signals: Number of concurrent danger signals
            sustained_high: Whether CSI has been high for multiple frames
        
        Returns:
            Dictionary with prediction and urgency
        """
        if len(csi_history) < 15:  # Increased from 10
            return {
                'prediction': 'monitoring',
                'urgency': 0,
                'message': 'Collecting baseline data...',
                'should_alert': False
            }
        
        recent = csi_history[-10:]
        older = csi_history[-20:-10] if len(csi_history) >= 20 else csi_history[:-10]
        
        recent_avg = sum(recent) / len(recent)
        older_avg = sum(older) / len(older)
        
        rate_of_change = recent_avg - older_avg
        current_csi = recent[-1]
        
        # NEW: Check for sustained elevation
        high_count = sum(1 for csi in recent if csi > 70)
        sustained_elevation = high_count >= 7  # 7 out of 10 frames
        
        # Escalation detection - STRICTER
        is_escalating = rate_of_change > 8  # Was 5
        is_high_csi = current_csi > 70  # Was 60
        is_multiple_signals = danger_signals >= 4  # Was 3
        
        # ==================================================================
        # CRITICAL: Require SUSTAINED danger before alerting
        # ==================================================================
        
        # Predict disaster likelihood
        if sustained_high and is_escalating and is_high_csi and is_multiple_signals:
            return {
                'prediction': 'disaster_imminent',
                'urgency': 10,
                'message': '🚨 DISASTER IMMINENT - Sustained critical conditions with rapid escalation!',
                'should_alert': True,
                'alert_sound': 'critical',
                'estimated_time': '1-2 minutes'
            }
        
        elif sustained_elevation and is_escalating and (is_high_csi or is_multiple_signals):
            return {
                'prediction': 'high_risk',
                'urgency': 8,
                'message': '⚠️  HIGH RISK - Sustained dangerous conditions, intervention needed!',
                'should_alert': True,
                'alert_sound': 'warning',
                'estimated_time': '3-5 minutes'
            }
        
        elif sustained_elevation or (is_escalating and danger_signals >= 3):
            return {
                'prediction': 'elevated_risk',
                'urgency': 6,
                'message': '⚠️  ELEVATED RISK - Conditions deteriorating, monitor closely',
                'should_alert': True,
                'alert_sound': 'caution',
            }
        
        elif current_csi > 75:  # Was 70
            return {
                'prediction': 'critical_stable',
                'urgency': 7,
                'message': '⚠️  Critical level detected - verify conditions',
                'should_alert': False  # Don't alert if not sustained
            }
        
        elif is_escalating or danger_signals >= 2:
            return {
                'prediction': 'watch',
                'urgency': 4,
                'message': '👁️  Watch - Elevated metrics detected',
                'should_alert': False
            }
        
        else:
            return {
                'prediction': 'normal',
                'urgency': current_csi / 100 * 3,
                'message': '✅ Normal conditions',
                'should_alert': False
            }
    
    def trigger_alert(self, prediction: dict, camera_id: int, metrics: dict):
        """
        Trigger alert ONLY if sustained (with cooldown and sound)
        
        Args:
            prediction: Prediction dictionary
            camera_id: Camera that triggered alert
            metrics: Current metrics including sustained_high flag
        """
        current_time = time.time()
        
        # NEW: Track sustained critical conditions
        if metrics.get('csi', 0) > 70 and metrics.get('danger_signals', 0) >= 3:
            if camera_id not in self.sustained_critical_frames:
                self.sustained_critical_frames[camera_id] = 0
            self.sustained_critical_frames[camera_id] += 1
        else:
            self.sustained_critical_frames[camera_id] = 0
        
        # NEW: Only alert if SUSTAINED
        frames_critical = self.sustained_critical_frames.get(camera_id, 0)
        
        if not prediction.get('should_alert', False):
            return
        
        if frames_critical < self.sustained_threshold:
            # Not sustained enough yet
            st.info(f"ℹ️ Camera {camera_id}: Elevated conditions detected "
                   f"({frames_critical}/{self.sustained_threshold} frames)")
            return
        
        # Check cooldown
        if current_time - self.last_alert_time < self.alert_cooldown:
            return
        
        # SUSTAINED ALERT CONFIRMED
        alert_record = {
            'time': datetime.now().isoformat(),
            'camera_id': camera_id,
            'prediction': prediction['prediction'],
            'urgency': prediction['urgency'],
            'message': prediction['message'],
            'frames_sustained': frames_critical,
            'csi': metrics.get('csi', 0),
            'danger_signals': metrics.get('danger_signals', 0)
        }
        
        self.alert_history.append(alert_record)
        self.last_alert_time = current_time
        
        # Update alert level
        self.alert_level[camera_id] = prediction['urgency']
        
        # ==================================================================
        # TRIGGER ALERT WITH SOUND
        # ==================================================================
        
        alert_sound = prediction.get('alert_sound', 'warning')
        
        if prediction['urgency'] >= 9:
            # CRITICAL ALERT
            st.error(f"🚨 CAMERA {camera_id} - {prediction['message']}")
            st.toast(f"🚨 CRITICAL ALERT - Camera {camera_id}", icon="🚨")
            
            # Trigger sound
            self._play_alert_sound('critical')
            
            # Show prominent banner
            st.markdown(f"""
            <div style='background-color: #ff0000; padding: 20px; border-radius: 10px; 
                        margin: 10px 0; animation: pulse 1s infinite;'>
                <h2 style='color: white; margin: 0;'>
                    🚨 DISASTER IMMINENT - CAMERA {camera_id}
                </h2>
                <p style='color: white; margin: 10px 0 0 0; font-size: 18px;'>
                    {prediction['message']}<br>
                    Sustained for {frames_critical} frames | CSI: {metrics.get('csi', 0):.0f}
                </p>
            </div>
            """, unsafe_allow_html=True)
            
        elif prediction['urgency'] >= 7:
            # HIGH RISK ALERT
            st.warning(f"⚠️  CAMERA {camera_id} - {prediction['message']}")
            st.toast(f"⚠️  High Risk Alert - Camera {camera_id}", icon="⚠️")
            
            # Trigger sound
            self._play_alert_sound('warning')
            
            # Show warning banner
            st.markdown(f"""
            <div style='background-color: #ff9900; padding: 15px; border-radius: 8px; margin: 10px 0;'>
                <h3 style='color: white; margin: 0;'>
                    ⚠️  HIGH RISK - CAMERA {camera_id}
                </h3>
                <p style='color: white; margin: 5px 0 0 0;'>
                    {prediction['message']}<br>
                    Sustained for {frames_critical} frames
                </p>
            </div>
            """, unsafe_allow_html=True)
        
        else:
            # ELEVATED RISK
            st.info(f"⚠️  CAMERA {camera_id} - {prediction['message']}")
            self._play_alert_sound('caution')
    
    def _play_alert_sound(self, alert_type: str):
        """
        Play alert sound using HTML5 audio
        
        Args:
            alert_type: 'critical', 'warning', or 'caution'
        """
        # Create audio element using data URI for beep sounds
        # These are simple sine wave beeps generated programmatically
        
        if alert_type == 'critical':
            # High-pitched urgent beeping
            st.markdown("""
            <audio autoplay>
                <source src="data:audio/wav;base64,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"/>
            </audio>
            """, unsafe_allow_html=True)
            
        elif alert_type == 'warning':
            # Medium-pitched warning beep
            st.markdown("""
            <audio autoplay>
                <source src="data:audio/wav;base64,UklGRnoGAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQoGAACBhYqFbF1fdJivrJBhNjVgodDbq2EcBj+a2/LDciUFLIHO8tiJNwgZaLvt559NEAxQp+PwtmMcBjiR1/LMeSwFJHfH8N2QQAoUXrTp66hVFApGn+DyvmwhBSuBzvLZiTUHHmm98OScSwgUYLHm77FhGw=="/>
            </audio>
            """, unsafe_allow_html=True)
            
        else:  # caution
            # Lower-pitched attention beep
            st.markdown("""
            <audio autoplay>
                <source src="data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAgD4AAIA+AAABAAgAZGF0YQAAAAB+fn5+fn5+fn5+fn5+fn5+fn5+fn5+fn5+fn4="/>
            </audio>
            """, unsafe_allow_html=True)
    
    def get_system_wide_risk(self, all_predictions: list) -> dict:
        """
        Aggregate risk across all cameras
        IMPROVED: Considers sustained alerts
        
        Args:
            all_predictions: List of predictions from all cameras
        
        Returns:
            System-wide risk assessment
        """
        if not all_predictions:
            return {
                'level': 'normal',
                'max_urgency': 0,
                'cameras_at_risk': 0,
                'cameras_sustained': 0
            }
        
        max_urgency = max(p['urgency'] for p in all_predictions)
        high_risk_cameras = sum(1 for p in all_predictions if p['urgency'] >= 7)
        
        # NEW: Count cameras with sustained critical
        sustained_cameras = sum(1 for cam_id, frames in self.sustained_critical_frames.items() 
                              if frames >= self.sustained_threshold)
        
        # STRICTER system-wide levels
        if max_urgency >= 9 and sustained_cameras >= 1:
            level = 'disaster_imminent'
        elif max_urgency >= 8 or (sustained_cameras >= 2):
            level = 'high_risk'
        elif max_urgency >= 6 or high_risk_cameras >= 1:
            level = 'elevated'
        else:
            level = 'normal'
        
        return {
            'level': level,
            'max_urgency': max_urgency,
            'cameras_at_risk': high_risk_cameras,
            'cameras_sustained': sustained_cameras,
            'total_cameras': len(all_predictions)
        }
    
    def get_alert_summary(self, minutes: int = 10) -> Dict:
        """
        Get summary of recent alerts
        
        Args:
            minutes: Time window
        
        Returns:
            Alert summary
        """
        cutoff_time = time.time() - (minutes * 60)
        recent_alerts = [a for a in self.alert_history 
                        if datetime.fromisoformat(a['time']).timestamp() > cutoff_time]
        
        if not recent_alerts:
            return {
                'has_alerts': False,
                'count': 0
            }
        
        return {
            'has_alerts': True,
            'count': len(recent_alerts),
            'critical_count': sum(1 for a in recent_alerts if a['urgency'] >= 9),
            'warning_count': sum(1 for a in recent_alerts if 7 <= a['urgency'] < 9),
            'caution_count': sum(1 for a in recent_alerts if a['urgency'] < 7),
            'cameras_affected': len(set(a['camera_id'] for a in recent_alerts)),
            'latest': recent_alerts[-1] if recent_alerts else None
        }


def get_alert_system():
    """Get singleton alert system"""
    if 'alert_system' not in st.session_state:
        st.session_state.alert_system = AlertSystem()
    return st.session_state.alert_system
