from flask import Flask, request, jsonify
import cv2
import mediapipe as mp
import numpy as np
from flask_cors import CORS
import base64
import io
from PIL import Image

app = Flask(__name__)
CORS(app)

mp_hands = mp.solutions.hands

# --------------------------
# CLASSIFY GESTURE
# --------------------------
def classify_sign(landmarks):

    index_tip = landmarks[8]
    index_pip = landmarks[6]

    middle_tip = landmarks[12]
    middle_pip = landmarks[10]

    ring_tip  = landmarks[16]
    ring_pip  = landmarks[14]

    pinky_tip = landmarks[20]
    pinky_pip = landmarks[18]

    thumb_tip = landmarks[4]
    thumb_ip  = landmarks[3]

    index_ext = index_tip.y < index_pip.y
    middle_ext = middle_tip.y < middle_pip.y
    ring_ext = ring_tip.y < ring_pip.y
    pinky_ext = pinky_tip.y < pinky_pip.y
    thumb_ext = thumb_tip.y < thumb_ip.y

    # BASIC RULES
    if all([index_ext, middle_ext, ring_ext, pinky_ext, thumb_ext]):
        return "hello"

    if not any([index_ext, middle_ext, ring_ext, pinky_ext]):
        return "thumbsup"
    
    if not any([index_ext, middle_ext, ring_ext, pinky_ext,thumb_ext]):
        return "yes"

    if index_ext and not middle_ext and not ring_ext:
        return "no"

    if index_ext and pinky_ext and thumb_ext:
        return "iloveyou"

    return "unknown"


# --------------------------------
@app.route("/")
def home():
    return "Backend Running"


# --------------------------------
@app.route("/detect", methods=["POST"])
def detect():
    data = request.get_json()

    if "image" not in data:
        return jsonify({"gesture": "none"})

    img_data = data["image"].split(",")[1]
    img_bytes = base64.b64decode(img_data)

    img = Image.open(io.BytesIO(img_bytes))
    img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

    with mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=0.5,
        min_tracking_confidence=0.5
    ) as hands:

        result = hands.process(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))

        if not result.multi_hand_landmarks:
            return jsonify({"gesture": "none"})

        for hand in result.multi_hand_landmarks:
            gesture = classify_sign(hand.landmark)
            return jsonify({"gesture": gesture})

    return jsonify({"gesture": "none"})


# -------------------------------
# FIXED — SIMPLE SENTENCE MAPPER
# -------------------------------
@app.route("/generate_sentence", methods=["POST"])
def generate_sentence():
    data = request.get_json()
    gestures = data.get("gestures", [])

    # PRE-MAPPED SENTENCES (simple & presentation-ready)
    rules = {
        ("hello",): "Hello, nice to meet you.",
        ("no",): "No, that is not correct.",
        ("thumbsup",): "Everything looks good.",
        ("iloveyou",): "I appreciate you.",

        ("hello", "thumbsup"): "Hello, everything is good.",
        ("no", "thumbsup"): "You can't do that.",
        ("no", "iloveyou"): "She doesn’t love me.",
        ("hello", "no", "thumbsup"): "That is not good.",
        ("hello", "thankyou", "thumbsup"):"Hello, thank you, that’s great.",
        ("hello", "no"): "Hello, but I don’t agree.",
        ("yes", "thumbsup"): "Yes, that is good.",
        ("thumbsup", "iloveyou"): "That’s good, I love you."
    }

    key = tuple(gestures)

    sentence = rules.get(key, "I cannot form a sentence for this gesture combination.")

    return jsonify({"sentence": sentence})


if __name__ == "__main__":
    app.run(debug=True)
