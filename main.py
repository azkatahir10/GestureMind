import cv2
import time
import threading
import mediapipe as mp

from gesture_detector import GestureDetector
from popup import show_quote
from quote_generator import get_groq_quote

# --------------------------------------------------
# MediaPipe Setup
# --------------------------------------------------
mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

hands_detector = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

gesture_detector = GestureDetector()

# --------------------------------------------------
# Gesture → Emotion Mapping
# --------------------------------------------------
# Replace the old dictionary in your main.py with this one:
GESTURE_TO_EMOTION = {
    "THUMBS_UP": "Comfort",
    "HEART": "Unconditional Worth",
    "PEACE": "Stoic Acceptance",
    "FIST": "Sarcasm",
    "PRAYER": "Faith",
    "OPEN_HANDS": "Support",
    "WAVE": "Happiness",
    "LOVE_SIGN": "Support",
    "POINT_UP": "Focus",
    "BOTH_OPEN": "Reflection"
}

COOLDOWN_SECONDS = 8
last_trigger_time = 0
last_gesture = None

def show_quote_thread(emotion):
    quote = get_groq_quote(emotion)
    show_quote(emotion.upper(), quote)

# --------------------------------------------------
# Webcam Initialization
# --------------------------------------------------
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("Could not access webcam.")
    exit()

# --------------------------------------------------
# Main Loop
# --------------------------------------------------
while True:
    success, frame = cap.read()
    if not success:
        continue

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands_detector.process(rgb)

    hand_points = []
    handedness = []

    if results.multi_hand_landmarks:
        if results.multi_handedness:
            handedness = results.multi_handedness

        for hand_landmarks in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS
            )

            points = []
            h, w, _ = frame.shape
            for lm in hand_landmarks.landmark:
                points.append((int(lm.x * w), int(lm.y * h)))
            
            hand_points.append(points)

    # Detect Gesture
    gesture = gesture_detector.detect(hand_points, handedness)

    # Display Gesture & Trigger Popup
    if gesture:
        cv2.putText(
            frame,
            f"Gesture: {gesture}",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )

        current_time = time.time()

        if (gesture != last_gesture or current_time - last_trigger_time > COOLDOWN_SECONDS):
            emotion = GESTURE_TO_EMOTION.get(gesture, "Motivation")
            print(f"Detected: {gesture} -> {emotion}")

            threading.Thread(
                target=show_quote_thread,
                args=(emotion,),
                daemon=True
            ).start()

            last_trigger_time = current_time
            last_gesture = gesture

    cv2.imshow("Gesture Quote Assistant", frame)
    
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()