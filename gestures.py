"""
This file translates raw hand landmark positions into named gestures.
It checks which fingers are extended, measures distances between fingertips
(such as thumb-to-index or thumb-to-middle for pinches), and detects thumb
orientation or an open palm. It also manages the 2-second hold timer for
pausing and resuming the system.
"""

import math
import time
import config


# MediaPipe landmark IDs for fingertips and their lower joints
THUMB_TIP = 4
THUMB_IP = 3
INDEX_TIP = 8
INDEX_PIP = 6
MIDDLE_TIP = 12
MIDDLE_PIP = 10
RING_TIP = 16
RING_PIP = 14
PINKY_TIP = 20
PINKY_PIP = 18
WRIST = 0


def _distance(point_a, point_b):
    """Calculate the Euclidean distance in pixels between two (id, x, y) landmarks."""
    return math.hypot(point_a[1] - point_b[1], point_a[2] - point_b[2])


def _get_fingers_up(landmarks):
    """
    Return a list of 4 booleans [index, middle, ring, pinky] indicating
    whether each finger is extended upward.
    """
    tips = [INDEX_TIP, MIDDLE_TIP, RING_TIP, PINKY_TIP]
    pips = [INDEX_PIP, MIDDLE_PIP, RING_PIP, PINKY_PIP]

    fingers_up = []
    for tip_id, pip_id in zip(tips, pips):
        # In image coordinates, smaller y means higher up on the screen
        is_up = landmarks[tip_id][2] < landmarks[pip_id][2]
        fingers_up.append(is_up)
    return fingers_up


def detect_gesture(landmarks):
    """
    Determine the current hand gesture from the 21 landmarks.

    Returns:
        A string naming the gesture:
        "OPEN_PALM", "LEFT_CLICK", "RIGHT_CLICK", "VOLUME_UP",
        "VOLUME_DOWN", "MOVE", or "NONE".
    """
    if len(landmarks) < 21:
        return "NONE"

    fingers_up = _get_fingers_up(landmarks)
    index_up, middle_up, ring_up, pinky_up = fingers_up

    thumb_tip = landmarks[THUMB_TIP]
    thumb_ip = landmarks[THUMB_IP]
    index_tip = landmarks[INDEX_TIP]
    middle_tip = landmarks[MIDDLE_TIP]

    # 1. Open palm: all four main fingers are up
    if index_up and middle_up and ring_up and pinky_up:
        return "OPEN_PALM"

    # 2. Thumb + index pinch -> Left click
    if _distance(thumb_tip, index_tip) < config.PINCH_DISTANCE_THRESHOLD:
        return "LEFT_CLICK"

    # 3. Thumb + middle pinch -> Right click
    if _distance(thumb_tip, middle_tip) < config.PINCH_DISTANCE_THRESHOLD:
        return "RIGHT_CLICK"

    # 4. Index finger up alone -> Move mouse cursor
    if index_up and not middle_up and not ring_up and not pinky_up:
        return "MOVE"

    # 5. Thumb up or down (other fingers curled) -> Volume control
    if not index_up and not middle_up and not ring_up and not pinky_up:
        vertical_diff = thumb_ip[2] - thumb_tip[2]
        if vertical_diff > config.THUMB_VERTICAL_THRESHOLD:
            return "VOLUME_UP"
        if vertical_diff < -config.THUMB_VERTICAL_THRESHOLD:
            return "VOLUME_DOWN"

    return "NONE"


def update_pause_timer(gesture, palm_start_time, is_paused):
    """
    Track how long an OPEN_PALM is held to toggle pause/resume.

    Returns:
        (new_palm_start_time, new_is_paused, toggled)
    """
    if gesture == "OPEN_PALM":
        if palm_start_time is None:
            return time.time(), is_paused, False

        held_seconds = time.time() - palm_start_time
        if held_seconds >= config.PAUSE_HOLD_SECONDS:
            # Toggle pause state and reset the timer so it doesn't flip repeatedly
            return None, not is_paused, True
        return palm_start_time, is_paused, False

    # Reset timer if the user stops showing an open palm
    return None, is_paused, False
