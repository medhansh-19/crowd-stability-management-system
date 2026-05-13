"""
CSMS Person Detection Module
YOLOv8-based person detection and tracking
"""

import cv2
import numpy as np
from ultralytics import YOLO
import config
from typing import List, Dict, Tuple


class PersonDetector:
    """
    Detects and tracks people using YOLOv8
    """
    
    def __init__(self):
        """Initialize YOLOv8 model"""
        self.model = YOLO(config.MODEL_PATH)
        self.previous_detections = []
        self.track_id = 0
        
    def detect_people(self, frame: np.ndarray) -> List[Dict]:
        """
        Detect people in frame
        
        Args:
            frame: Video frame (BGR)
        
        Returns:
            List of detection dictionaries
        """
        results = self.model(frame, conf=config.CONFIDENCE_THRESHOLD, classes=[0], verbose=False)
        
        detections = []
        
        for r in results:
            boxes = r.boxes
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = box.conf[0].cpu().numpy()
                
                center_x = (x1 + x2) / 2
                center_y = (y1 + y2) / 2
                
                detection = {
                    'bbox': (int(x1), int(y1), int(x2), int(y2)),
                    'center': (center_x, center_y),
                    'confidence': float(conf),
                    'movement': 0,
                    'direction': (0, 0),
                    'track_id': None
                }
                
                detections.append(detection)
        
        return detections
    
    def track_movement(self, detections: List[Dict]) -> List[Dict]:
        """
        Track movement between frames
        
        Args:
            detections: Current frame detections
        
        Returns:
            Detections with movement data
        """
        if not self.previous_detections:
            self.previous_detections = detections
            return detections
        
        for det in detections:
            min_dist = float('inf')
            matched_prev = None
            
            for prev_det in self.previous_detections:
                dist = np.sqrt(
                    (det['center'][0] - prev_det['center'][0])**2 +
                    (det['center'][1] - prev_det['center'][1])**2
                )
                
                if dist < min_dist and dist < 100:
                    min_dist = dist
                    matched_prev = prev_det
            
            if matched_prev:
                det['movement'] = min_dist
                det['direction'] = (
                    det['center'][0] - matched_prev['center'][0],
                    det['center'][1] - matched_prev['center'][1]
                )
                det['track_id'] = matched_prev.get('track_id', self.track_id)
            else:
                det['track_id'] = self.track_id
                self.track_id += 1
        
        self.previous_detections = detections
        return detections
    
    def track_entry_exit(self, detections: List[Dict], frame_height: int) -> Dict:
        """
        Track people entering/exiting frame
        
        Args:
            detections: Current detections
            frame_height: Height of frame
        
        Returns:
            Entry/exit metrics
        """
        entry_zone = frame_height * 0.2
        exit_zone = frame_height * 0.8
        
        entry_count = sum(1 for det in detections if det['center'][1] < entry_zone)
        exit_count = sum(1 for det in detections if det['center'][1] > exit_zone)
        
        entry_rate = entry_count / 5.0
        exit_rate = exit_count / 5.0
        net_flow = entry_rate - exit_rate
        
        return {
            'entry_rate': entry_rate,
            'exit_rate': exit_rate,
            'net_flow': net_flow
        }
    
    def draw_detections(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """
        Draw bounding boxes on frame
        
        Args:
            frame: Video frame
            detections: List of detections
        
        Returns:
            Frame with drawn boxes
        """
        frame_copy = frame.copy()
        
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            movement = det['movement']
            
            if movement > 10:
                color = (0, 255, 255)
            elif movement > 5:
                color = (0, 255, 0)
            else:
                color = (255, 0, 0)
            
            cv2.rectangle(frame_copy, (x1, y1), (x2, y2), color, 2)
            
            cv2.putText(frame_copy, f"M:{movement:.0f}", (x1, y1-5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        return frame_copy
