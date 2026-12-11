"""
This file performs the actual computer actions (moving the mouse cursor, clicking,
and changing the system volume) using PyAutoGUI. It includes cursor smoothing
so small hand tremors do not make the pointer jitter, and cooldown timers so
a single gesture does not trigger multiple clicks or volume jumps.
"""

import time
import numpy as np
import pyautogui
import config


# Enable PyAutoGUI's built-in fail-safe: moving the mouse to any screen corner stops the program
pyautogui.FAILSAFE = True

# Read the screen resolution once at startup
SCREEN_WIDTH, SCREEN_HEIGHT = pyautogui.size()

# Module-level state for smoothing and cooldowns
_prev_x = 0.0
_prev_y = 0.0
_last_click_time = 0.0
_last_volume_time = 0.0


def move_cursor(index_x, index_y, frame_width, frame_height):
    """
    Map the index fingertip's camera coordinates to screen coordinates
    and move the mouse smoothly.
    """
    global _prev_x, _prev_y

    # Map from the inner camera box (with FRAME_MARGIN) to the full screen
    target_x = np.interp(
        index_x,
        (config.FRAME_MARGIN, frame_width - config.FRAME_MARGIN),
        (0, SCREEN_WIDTH),
    )
    target_y = np.interp(
        index_y,
        (config.FRAME_MARGIN, frame_height - config.FRAME_MARGIN),
        (0, SCREEN_HEIGHT),
    )

    # Smooth the movement so the cursor does not shake
    smooth_x = _prev_x + (target_x - _prev_x) / config.SMOOTHING
    smooth_y = _prev_y + (target_y - _prev_y) / config.SMOOTHING

    # Keep coordinates inside screen bounds
    smooth_x = max(0, min(SCREEN_WIDTH - 1, smooth_x))
    smooth_y = max(0, min(SCREEN_HEIGHT - 1, smooth_y))

    pyautogui.moveTo(smooth_x, smooth_y)
    _prev_x, _prev_y = smooth_x, smooth_y


def left_click():
    """Perform a left mouse click if the click cooldown has passed."""
    global _last_click_time
    now = time.time()
    if now - _last_click_time >= config.CLICK_COOLDOWN:
        pyautogui.click(button="left")
        _last_click_time = now


def right_click():
    """Perform a right mouse click if the click cooldown has passed."""
    global _last_click_time
    now = time.time()
    if now - _last_click_time >= config.CLICK_COOLDOWN:
        pyautogui.click(button="right")
        _last_click_time = now


def change_volume(direction):
    """
    Raise or lower system volume using PyAutoGUI media keys.
    direction should be "UP" or "DOWN".
    """
    global _last_volume_time
    now = time.time()
    if now - _last_volume_time >= config.VOLUME_COOLDOWN:
        if direction == "UP":
            pyautogui.press("volumeup")
        elif direction == "DOWN":
            pyautogui.press("volumedown")
        _last_volume_time = now
