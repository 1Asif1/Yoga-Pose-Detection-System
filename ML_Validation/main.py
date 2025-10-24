import cv2
import numpy as np
import mediapipe as mp
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import base64
import json
try:
    from .pose_evaluator import PoseEvaluator
except ImportError:
    from pose_evaluator import PoseEvaluator

app = FastAPI()

# Allow frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

mp_pose = mp.solutions.pose
pose = mp_pose.Pose()

evaluator = PoseEvaluator()

def calculate_pose_score(landmarks):
    # Example: compare left and right arm angles
    def angle(a, b, c):
        a, b, c = np.array(a), np.array(b), np.array(c)
        rad = np.arctan2(c[1]-b[1], c[0]-b[0]) - np.arctan2(a[1]-b[1], a[0]-b[0])
        ang = np.abs(rad*180.0/np.pi)
        return 360-ang if ang>180 else ang

    left_shoulder = [landmarks[11].x, landmarks[11].y]
    left_elbow = [landmarks[13].x, landmarks[13].y]
    left_wrist = [landmarks[15].x, landmarks[15].y]

    right_shoulder = [landmarks[12].x, landmarks[12].y]
    right_elbow = [landmarks[14].x, landmarks[14].y]
    right_wrist = [landmarks[16].x, landmarks[16].y]

    left_angle = angle(left_shoulder, left_elbow, left_wrist)
    right_angle = angle(right_shoulder, right_elbow, right_wrist)

    # reference: 45 degrees for both arms
    score = 100 - (abs(left_angle-45) + abs(right_angle-45))/2
    return max(0, min(100, int(score)))

@app.websocket("/ws/pose")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    target_pose = websocket.query_params.get("target") if hasattr(websocket, "query_params") else None
    while True:
        try:
            message = await websocket.receive()
            if "text" in message and message["text"] is not None:
                try:
                    payload = json.loads(message["text"])
                    if isinstance(payload, dict) and "target_pose" in payload:
                        target_pose = payload.get("target_pose")
                        await websocket.send_text(json.dumps({
                            "feedback": f"Target set to {target_pose}",
                            "landmarks": [],
                            "score": 0
                        }))
                    continue
                except Exception:
                    # Ignore malformed text messages
                    continue

            data = message.get("bytes") if isinstance(message, dict) else None
            if not data:
                continue

            npimg = np.frombuffer(data, np.uint8)
            frame = cv2.imdecode(npimg, cv2.IMREAD_COLOR)
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = pose.process(frame_rgb)

            if results.pose_landmarks:
                landmarks = [{"x": lm.x, "y": lm.y} for lm in results.pose_landmarks.landmark]
                if target_pose:
                    pose_name, score, fb_list = evaluator.evaluate_target(results.pose_landmarks.landmark, target_pose)
                else:
                    pose_name, score, fb_list = evaluator.evaluate(results.pose_landmarks.landmark)
                feedback = f"{pose_name}: " + "; ".join(fb_list)
            else:
                landmarks = []
                feedback = "Pose not detected"
                score = 0

            await websocket.send_text(json.dumps({
                "feedback": feedback,
                "landmarks": landmarks,
                "score": score
            }))
        except Exception as e:
            print("Error:", e)
            break