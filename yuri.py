import cv2
import mediapipe as mp
import serial
import time

# -------------------------------
# Initialize Arduino Serial
# -------------------------------
arduino = serial.Serial(port='COM3', baudrate=9600, timeout=1)
time.sleep(2)  # wait for connection

# -------------------------------
# Initialize Mediapipe Hands
# -------------------------------
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2)
mp_drawing = mp.solutions.drawing_utils

# -------------------------------
# Detect fingers
# -------------------------------
def detect_fingers(hand_landmarks, hand_type):
    finger_tips = [8, 12, 16, 20]  # Index, Middle, Ring, Pinky
    thumb_tip = 4
    finger_states = [0, 0, 0, 0, 0]

    # Thumb detection based on hand type
    if hand_type == 'Right':
        if hand_landmarks.landmark[thumb_tip].x < hand_landmarks.landmark[thumb_tip - 1].x:
            finger_states[0] = 1
    else:  # Left hand
        if hand_landmarks.landmark[thumb_tip].x > hand_landmarks.landmark[thumb_tip - 1].x:
            finger_states[0] = 1

    # Other fingers
    for idx, tip in enumerate(finger_tips):
        if hand_landmarks.landmark[tip].y < hand_landmarks.landmark[tip - 2].y:
            finger_states[idx + 1] = 1

    return finger_states

# -------------------------------
# Start camera
# -------------------------------
cap = cv2.VideoCapture(0)
if not cap.isOpened():
    print("Error: Cannot open camera")
    exit()

while True:
    success, image = cap.read()
    if not success:
        print("Error: Cannot read frame")
        break

    image = cv2.flip(image, 1)
    image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    results = hands.process(image_rgb)

    num_hands = 0
    if results.multi_hand_landmarks:
        num_hands = len(results.multi_hand_landmarks)
        for i, hand_landmarks in enumerate(results.multi_hand_landmarks):
            hand_type = results.multi_handedness[i].classification[0].label
            fingers_state = detect_fingers(hand_landmarks, hand_type)
            arduino.write(bytearray(fingers_state))
            print(f"{hand_type} hand Fingers: {fingers_state}")

            # Draw hand landmarks
            mp_drawing.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

            # -------------------------------
            # Overlay finger states on the hand
            # -------------------------------
            # Use the wrist landmark as reference
            wrist = hand_landmarks.landmark[0]
            h, w, _ = image.shape
            cx, cy = int(wrist.x * w), int(wrist.y * h)

            finger_text = f"T:{fingers_state[0]} I:{fingers_state[1]} M:{fingers_state[2]} R:{fingers_state[3]} P:{fingers_state[4]}"
            cv2.putText(
                image,
                finger_text,
                (cx, cy - 20),  # slightly above wrist
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 0, 255),  # red text
                2,
                cv2.LINE_AA
            )

    # Display number of hands on top-left
    cv2.putText(
        image,
        f"Hands detected: {num_hands}",
        (10, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2,
        cv2.LINE_AA
    )


    cv2.imshow("Hand Tracking", image)

    if cv2.waitKey(5) & 0xFF == 27:  # ESC to exit
        break

cap.release()
cv2.destroyAllWindows()
arduino.close()