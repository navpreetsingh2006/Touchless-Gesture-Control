"""
This is the main entry point for the Touchless Gesture Control System.
It opens the webcam, reads frames in a loop, calls the hand tracker and gesture
detector, triggers the matching mouse or volume action when active, and draws
a live preview window showing the hand landmarks, current gesture, and status.
"""

import cv2
import pyautogui
import config
import hand_tracker
import gestures
import actions


def draw_status_overlay(frame, gesture, is_paused):
    """Draw the Active/Paused badge and current gesture name on the video frame."""
    status_text = "PAUSED" if is_paused else "ACTIVE"
    status_color = config.COLOR_PAUSED if is_paused else config.COLOR_ACTIVE

    # Status label
    cv2.putText(
        frame,
        f"Status: {status_text}",
        (15, 35),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.9,
        status_color,
        2,
    )

    # Current gesture label
    cv2.putText(
        frame,
        f"Gesture: {gesture}",
        (15, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        config.COLOR_TEXT,
        2,
    )

    # Quit instruction
    cv2.putText(
        frame,
        "Press Q to quit",
        (15, frame.shape[0] - 15),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        config.COLOR_TEXT,
        1,
    )


def main():
    """Run the webcam loop for touchless gesture control."""
    cap = cv2.VideoCapture(config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.FRAME_HEIGHT)

    if not cap.isOpened():
        print(f"Error: Could not open camera at index {config.CAMERA_INDEX}.")
        print("Try changing CAMERA_INDEX in config.py or check your webcam permissions.")
        return

    detector = hand_tracker.create_hand_detector()
    is_paused = False
    palm_start_time = None

    print("Touchless Gesture Control started. Press 'Q' in the video window to quit.")

    try:
        while True:
            success, frame = cap.read()
            if not success:
                print("Warning: Failed to read frame from camera. Exiting.")
                break

            # Flip horizontally so the video acts like a mirror
            frame = cv2.flip(frame, 1)
            frame_height, frame_width, _ = frame.shape

            landmarks = hand_tracker.find_hand_landmarks(frame, detector, draw=True)

            if landmarks:
                gesture = gestures.detect_gesture(landmarks)
                palm_start_time, is_paused, _ = gestures.update_pause_timer(
                    gesture, palm_start_time, is_paused
                )

                # Only perform computer actions when not paused
                if not is_paused:
                    if gesture == "MOVE":
                        index_x, index_y = landmarks[gestures.INDEX_TIP][1], landmarks[gestures.INDEX_TIP][2]
                        actions.move_cursor(index_x, index_y, frame_width, frame_height)
                    elif gesture == "LEFT_CLICK":
                        actions.left_click()
                    elif gesture == "RIGHT_CLICK":
                        actions.right_click()
                    elif gesture == "VOLUME_UP":
                        actions.change_volume("UP")
                    elif gesture == "VOLUME_DOWN":
                        actions.change_volume("DOWN")
            else:
                # No hand visible or hand left the frame
                gesture = "NO_HAND"
                palm_start_time = None

            draw_status_overlay(frame, gesture, is_paused)
            cv2.imshow("Touchless Gesture Control", frame)

            # Exit when 'q' or 'Q' is pressed
            if cv2.waitKey(1) & 0xFF in (ord("q"), ord("Q")):
                break

    except pyautogui.FailSafeException:
        print("Fail-safe triggered: mouse moved to a screen corner. Exiting safely.")
    finally:
        cap.release()
        detector.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
