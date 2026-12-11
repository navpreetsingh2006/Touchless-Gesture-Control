"""
This file holds all the tunable settings for the Touchless Gesture Control System.
By keeping camera options, smoothing, distance thresholds, and cooldown timers
in one place, beginners can easily adjust how sensitive or fast the controls feel
without needing to dig through the rest of the code.
"""

# Camera settings
CAMERA_INDEX = 0          # 0 is usually the built-in webcam; try 1 if using an external camera
FRAME_WIDTH = 640           # Width of the webcam feed in pixels
FRAME_HEIGHT = 480          # Height of the webcam feed in pixels

# Hand tracking settings
MAX_NUM_HANDS = 1           # Track only one hand at a time to keep controls predictable
DETECTION_CONFIDENCE = 0.7  # Minimum confidence (0.0 to 1.0) to detect a hand
TRACKING_CONFIDENCE = 0.7   # Minimum confidence (0.0 to 1.0) to keep tracking a hand

# Cursor movement settings
FRAME_MARGIN = 100          # Margin (in pixels) from the camera edges to map to the full screen
SMOOTHING = 5               # Higher = smoother cursor, lower = faster response (try 3 to 8)

# Gesture detection thresholds (in normalized or pixel units)
PINCH_DISTANCE_THRESHOLD = 35   # Max pixel distance between thumb and finger tip to count as a pinch
THUMB_VERTICAL_THRESHOLD = 40   # Min vertical pixel difference for thumb up/down

# Cooldowns and hold timers (in seconds)
CLICK_COOLDOWN = 0.6        # Wait time after a left or right click before another can trigger
VOLUME_COOLDOWN = 0.35      # Wait time between volume up/down steps
PAUSE_HOLD_SECONDS = 2.0    # How long to hold an open palm to pause or resume control

# Colors for the on-screen display (BGR format for OpenCV)
COLOR_ACTIVE = (0, 200, 0)      # Green when active
COLOR_PAUSED = (0, 0, 220)      # Red when paused
COLOR_TEXT = (255, 255, 255)    # White text
