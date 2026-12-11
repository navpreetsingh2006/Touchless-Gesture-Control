"""
This file handles webcam capture and hand landmark detection using OpenCV and MediaPipe.
It initializes the MediaPipe Hands model, processes each video frame to find 21 hand
landmarks, draws those landmarks onto the image for visual feedback, and returns
the landmark coordinates in pixel space so the gesture detector can use them.
"""

import cv2
import mediapipe as mp
import config


# Initialize MediaPipe Hands once so it can be reused every frame
mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils


def create_hand_detector():
    """Create and return a configured MediaPipe Hands detector."""
    return mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=config.MAX_NUM_HANDS,
        min_detection_confidence=config.DETECTION_CONFIDENCE,
        min_tracking_confidence=config.TRACKING_CONFIDENCE,
    )


def find_hand_landmarks(frame, detector, draw=True):
    """
    Detect hand landmarks in a BGR video frame.

    Returns:
        landmarks: A list of (id, x, y) tuples in pixel coordinates, or [] if no hand is found.
    """
    # MediaPipe expects RGB images, while OpenCV uses BGR
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = detector.process(rgb_frame)

    landmarks = []
    if results.multi_hand_landmarks:
        # Use the first detected hand
        hand_landmarks = results.multi_hand_landmarks[0]
        frame_height, frame_width, _ = frame.shape

        for landmark_id, lm in enumerate(hand_landmarks.landmark):
            # Convert normalized coordinates (0.0 to 1.0) into pixel coordinates
            pixel_x = int(lm.x * frame_width)
            pixel_y = int(lm.y * frame_height)
            landmarks.append((landmark_id, pixel_x, pixel_y))

        if draw:
            mp_drawing.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS,
            )

    return landmarks
