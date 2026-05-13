"""
CSMS Utility Functions
Helper functions used across modules
"""

import numpy as np
import cv2
from typing import List, Tuple, Dict
import config


def get_risk_color(csi_score: float) -> Tuple[int, int, int]:
    """
    Returns RGB color based on CSI score
    
    Args:
        csi_score: Crowd Stability Index (0-100)
    
    Returns:
        RGB tuple for visualization
    """
    if csi_score < config.CSI_LOW:
        return config.COLOR_STABLE
    elif csi_score < config.CSI_MEDIUM:
        return config.COLOR_UNSTABLE
    else:
        return config.COLOR_CRITICAL


def get_risk_level(csi_score: float) -> str:
    """
    Returns risk level text
    
    Args:
        csi_score: Crowd Stability Index (0-100)
    
    Returns:
        "Stable", "Unstable", or "Critical"
    """
    if csi_score < config.CSI_LOW:
        return "Stable"
    elif csi_score < config.CSI_MEDIUM:
        return "Unstable"
    else:
        return "Critical"


def calculate_distance(point1: Tuple[float, float], 
                       point2: Tuple[float, float]) -> float:
    """
    Calculate Euclidean distance between two points
    
    Args:
        point1: (x, y) coordinates
        point2: (x, y) coordinates
    
    Returns:
        Distance in pixels
    """
    return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)


def get_zone_boundaries(frame_width: int, 
                        frame_height: int) -> List[Dict]:
    """
    Divide frame into 3x3 grid (9 zones)
    Better spatial analysis than 3 vertical zones
    
    Args:
        frame_width: Width of video frame
        frame_height: Height of video frame
    
    Returns:
        List of 9 zone dictionaries with boundaries
    """
    zone_width = frame_width // 3
    zone_height = frame_height // 3
    
    zones = []
    zone_num = 1
    
    # Create 3x3 grid
    for row in range(3):
        for col in range(3):
            zone = {
                'label': f'Zone {zone_num}',
                'x_start': col * zone_width,
                'x_end': (col + 1) * zone_width if col < 2 else frame_width,
                'y_start': row * zone_height,
                'y_end': (row + 1) * zone_height if row < 2 else frame_height,
                'row': row,
                'col': col
            }
            zones.append(zone)
            zone_num += 1
    
    return zones


def point_in_zone(point: Tuple[float, float], zone: Dict) -> bool:
    """
    Check if a point is inside a zone
    
    Args:
        point: (x, y) coordinates
        zone: Zone dictionary with boundaries
    
    Returns:
        True if point is in zone
    """
    x, y = point
    return (zone['x_start'] <= x < zone['x_end'] and 
            zone['y_start'] <= y < zone['y_end'])


def draw_zones(frame: np.ndarray, zones: List[Dict]) -> np.ndarray:
    """
    Draw 3x3 zone grid on frame
    
    Args:
        frame: Video frame
        zones: List of zone dictionaries
    
    Returns:
        Frame with zone grid drawn
    """
    frame_copy = frame.copy()
    
    # Draw vertical lines (2 lines)
    for col in [1, 2]:
        x = zones[col]['x_start']
        cv2.line(frame_copy, 
                (x, 0), 
                (x, frame.shape[0]), 
                (100, 100, 100), 
                1)
    
    # Draw horizontal lines (2 lines)
    for row in [1, 2]:
        y = zones[row * 3]['y_start']
        cv2.line(frame_copy, 
                (0, y), 
                (frame.shape[1], y), 
                (100, 100, 100), 
                1)
    
    return frame_copy


def highlight_risk_zone(frame: np.ndarray, 
                        zone: Dict, 
                        risk_level: str) -> np.ndarray:
    """
    Highlight a zone with colored overlay
    
    Args:
        frame: Video frame
        zone: Zone to highlight
        risk_level: "Stable", "Unstable", or "Critical"
    
    Returns:
        Frame with highlighted zone
    """
    overlay = frame.copy()
    
    if risk_level == "Stable":
        color = config.COLOR_STABLE
    elif risk_level == "Unstable":
        color = config.COLOR_UNSTABLE
    else:
        color = config.COLOR_CRITICAL
    
    # Draw semi-transparent rectangle
    cv2.rectangle(overlay,
                 (zone['x_start'], zone['y_start']),
                 (zone['x_end'], zone['y_end']),
                 color,
                 -1)  # Filled
    
    # Blend with original
    alpha = 0.3
    frame_highlighted = cv2.addWeighted(overlay, alpha, frame, 1 - alpha, 0)
    
    return frame_highlighted


def format_metric(value: float, precision: int = 2) -> str:
    """
    Format metric for display
    
    Args:
        value: Numeric value
        precision: Decimal places
    
    Returns:
        Formatted string
    """
    return f"{value:.{precision}f}"


def moving_average(data: List[float], window: int = 5) -> float:
    """
    Calculate moving average
    
    Args:
        data: List of values
        window: Window size
    
    Returns:
        Average of last 'window' values
    """
    if len(data) < window:
        return np.mean(data) if data else 0.0
    return np.mean(data[-window:])


def detect_trend(data: List[float], threshold: float = 5.0) -> str:
    """
    Detect if metric is rising, falling, or stable
    
    Args:
        data: List of values over time
        threshold: Minimum change to consider as trend
    
    Returns:
        "Rising", "Falling", or "Stable"
    """
    if len(data) < 2:
        return "Stable"
    
    recent = data[-5:] if len(data) >= 5 else data
    change = recent[-1] - recent[0]
    
    if abs(change) < threshold:
        return "Stable"
    elif change > 0:
        return "Rising"
    else:
        return "Falling"