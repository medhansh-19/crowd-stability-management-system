"""
CSMS Configuration - IMPROVED VERSION
More conservative thresholds to prevent false alerts
"""

# Detection settings
CONFIDENCE_THRESHOLD = 0.5  # YOLOv8 confidence (0-1)
MODEL_PATH = "yolov8n.pt"  # Lightweight model

# Frame processing
FRAME_SKIP = 2  # Process every Nth frame (higher = faster but less accurate)
FRAME_WIDTH = 640  # Resize width for processing

# Display settings
SHOW_BOUNDING_BOXES = True  # Draw detection boxes
SHOW_ZONES = True  # Draw zone grid

# Movement thresholds - STRICTER
MOVEMENT_THRESHOLD = 3  # Minimum movement to count as "moving" (increased from 2)
STABILITY_GOOD = 0.4  # 40% moving = good flow (was 0.3)
STABILITY_POOR = 0.15  # <15% moving = concerning (was 0.2)

# Density thresholds - STRICTER  
DENSITY_LOW = 0.15  # Low density threshold (was 0.1)
DENSITY_MEDIUM = 0.30  # Medium density (was 0.25)
DENSITY_HIGH = 0.55  # High density (was 0.5)

# CSI thresholds (adjusted per context in context_modes.py)
CSI_LOW = 35  # Below = Stable (was 30)
CSI_MEDIUM = 65  # Above = Critical (was 60)

# Color codes (RGB for OpenCV - BGR format)
COLOR_STABLE = (0, 255, 0)  # Green
COLOR_UNSTABLE = (0, 255, 255)  # Yellow
COLOR_CRITICAL = (0, 0, 255)  # Red

# Risk analysis - STRICTER
BOTTLENECK_RATIO = 0.25  # Imbalance threshold (was 0.3)
BEHAVIOR_THRESHOLD = 0.5  # Change detection (increased from 0.3)
BEHAVIOR_WINDOW = 10  # Frames to analyze (increased from 5)

# History tracking - EXTENDED
HISTORY_LENGTH = 30  # Keep last N values (increased from 10)

# Alert settings - NEW
ALERT_SUSTAINED_FRAMES = 5  # Must be critical for 5 consecutive frames
ALERT_COOLDOWN_SECONDS = 3  # Minimum time between alerts
ALERT_SOUND_ENABLED = True  # Enable audio alerts

# Database settings
DB_SAVE_INTERVAL = 1.0  # Save metrics every N seconds
DB_CLEANUP_DAYS = 7  # Keep data for N days

# Multi-frame validation - NEW
VALIDATION_BUFFER_SIZE = 5  # Number of frames to validate
MIN_DANGER_SIGNALS = 3  # Minimum concurrent signals for alert (was 2)
SUSTAINED_DANGER_THRESHOLD = 2.5  # Average danger signals over buffer

# Baseline calibration - NEW
BASELINE_CALIBRATION_ENABLED = True  # Use historical data for baseline
BASELINE_LOOKBACK_MINUTES = 60  # Use last hour for baseline
BASELINE_MIN_SAMPLES = 30  # Minimum samples needed for calibration

# Performance
MAX_CAMERAS = 4  # Maximum simultaneous cameras
TARGET_FPS = 20  # Target processing FPS
