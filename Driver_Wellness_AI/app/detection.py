# # app/detection.py
# import cv2
# import mediapipe as mp
# import numpy as np
# from .utils.alert import play_alert_sound
# from .utils.logger import log_event
# from math import hypot

# mp_face_mesh = mp.solutions.face_mesh

# # helper: euclidean distance
# def _dist(a, b):
#     return hypot(a[0]-b[0], a[1]-b[1])

# def eye_aspect_ratio(landmarks, left_indices, right_indices, img_w, img_h):
#     # compute a simple ratio for each eye using MediaPipe landmarks
#     def ratio(indices):
#         p = [(landmarks[idx].x * img_w, landmarks[idx].y * img_h) for idx in indices]
#         # use vertical / horizontal distances roughly
#         A = _dist(p[1], p[5])  # approximate
#         B = _dist(p[2], p[4])
#         C = _dist(p[0], p[3])
#         ear = (A + B) / (2.0 * C + 1e-6)
#         return ear
#     left = ratio(left_indices)
#     right = ratio(right_indices)
#     return (left + right) / 2.0

# # indices for MediaPipe face mesh eyes (approx)
# LEFT_EYE = [33, 160, 158, 133, 153, 144]   # approximate eyelid landmarks
# RIGHT_EYE = [362, 385, 387, 263, 373, 380]

# # mouth indices for yawning (upper/lower lip)
# MOUTH_UP = 13
# MOUTH_DOWN = 14

# def analyze_frame(frame, face_mesh, ear_threshold=0.20, yawn_threshold=0.025):
#     h, w = frame.shape[:2]
#     rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#     res = face_mesh.process(rgb)
#     status = {"detected": False, "ear": None, "yawn": False}
#     if res.multi_face_landmarks:
#         landmarks = res.multi_face_landmarks[0].landmark
#         ear = eye_aspect_ratio(landmarks, LEFT_EYE, RIGHT_EYE, w, h)
#         # mouth open ratio
#         up = landmarks[MOUTH_UP]
#         down = landmarks[MOUTH_DOWN]
#         mouth_dist = abs((down.y - up.y))
#         status["detected"] = True
#         status["ear"] = float(ear)
#         status["yawn"] = mouth_dist > yawn_threshold
#     return status

# def analyze_video_file(path, max_frames=500):
#     cap = cv2.VideoCapture(path)
#     fm = mp_face_mesh.FaceMesh(static_image_mode=False, max_num_faces=1,
#                                refine_landmarks=True, min_detection_confidence=0.5)
#     blink_events = 0
#     yawn_events = 0
#     frames = 0
#     alert_triggered = False

#     while frames < max_frames:
#         ret, frame = cap.read()
#         if not ret:
#             break
#         frames += 1
#         st = analyze_frame(frame, fm)
#         if st["detected"]:
#             # treat low EAR as blink/drowsiness indicator over time
#             if st["ear"] is not None and st["ear"] < 0.18:
#                 blink_events += 1
#             if st["yawn"]:
#                 yawn_events += 1

#         # simple rule: if many low-ear frames or yawns → trigger
#         if (blink_events > 30 or yawn_events >= 2) and not alert_triggered:
#             alert_triggered = True
#             play_alert_sound()
#             log_event("alert", {"frames": frames, "blinks": blink_events, "yawns": yawn_events})
#     cap.release()
#     fm.close()
#     status = "drowsy" if (blink_events > 30 or yawn_events >= 2) else "alert"
#     return {"frames": frames, "blinks": blink_events, "yawns": yawn_events, "status": status}

# def analyze_image_bytes(content):
#     # reads image bytes and analyze single frame
#     np_arr = np.frombuffer(content, np.uint8)
#     img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
#     fm = mp_face_mesh.FaceMesh(static_image_mode=True, max_num_faces=1,
#                                refine_landmarks=True, min_detection_confidence=0.5)
#     st = analyze_frame(img, fm)
#     fm.close()
#     return {"detected": st["detected"], "ear": st["ear"], "yawn": st["yawn"]}

# # app/detection.py
# import cv2
# import mediapipe as mp
# import numpy as np
# from deepface import DeepFace
# from playsound import playsound
# import threading
# import math

# mp_face = mp.solutions.face_mesh
# mp_draw = mp.solutions.drawing_utils

# # ------------------------------
# # Helper: Alert sound
# # ------------------------------
# def play_alert():
#     threading.Thread(target=playsound, args=("app/static/alert.wav",), daemon=True).start()


# # ------------------------------
# # EAR: Eye Aspect Ratio (blink/drowsiness)
# # ------------------------------
# def eye_aspect_ratio(landmarks, eye_indices):
#     p1 = np.array([landmarks[eye_indices[0]].x, landmarks[eye_indices[0]].y])
#     p2 = np.array([landmarks[eye_indices[1]].x, landmarks[eye_indices[1]].y])
#     p3 = np.array([landmarks[eye_indices[2]].x, landmarks[eye_indices[2]].y])
#     p4 = np.array([landmarks[eye_indices[3]].x, landmarks[eye_indices[3]].y])
#     p5 = np.array([landmarks[eye_indices[4]].x, landmarks[eye_indices[4]].y])
#     p6 = np.array([landmarks[eye_indices[5]].x, landmarks[eye_indices[5]].y])
#     ear = (np.linalg.norm(p2 - p6) + np.linalg.norm(p3 - p5)) / (2.0 * np.linalg.norm(p1 - p4))
#     return ear


# # ------------------------------
# # MAR: Mouth Aspect Ratio (yawn/stress)
# # ------------------------------
# def mouth_aspect_ratio(landmarks):
#     top = np.array([landmarks[13].x, landmarks[13].y])
#     bottom = np.array([landmarks[14].x, landmarks[14].y])
#     left = np.array([landmarks[78].x, landmarks[78].y])
#     right = np.array([landmarks[308].x, landmarks[308].y])
#     return np.linalg.norm(top - bottom) / np.linalg.norm(left - right)


# # ------------------------------
# # Head Pose Estimation (alertness)
# # ------------------------------
# def estimate_head_pose(landmarks, img_shape):
#     image_points = np.array([
#         (landmarks[1].x * img_shape[1], landmarks[1].y * img_shape[0]),   # Nose tip
#         (landmarks[33].x * img_shape[1], landmarks[33].y * img_shape[0]), # Chin
#         (landmarks[263].x * img_shape[1], landmarks[263].y * img_shape[0]), # Left eye corner
#         (landmarks[362].x * img_shape[1], landmarks[362].y * img_shape[0]), # Right eye corner
#         (landmarks[61].x * img_shape[1], landmarks[61].y * img_shape[0]),   # Left mouth corner
#         (landmarks[291].x * img_shape[1], landmarks[291].y * img_shape[0]), # Right mouth corner
#     ], dtype="double")

#     model_points = np.array([
#         (0.0, 0.0, 0.0),
#         (0.0, -63.6, -12.5),
#         (-43.3, 32.7, -26.0),
#         (43.3, 32.7, -26.0),
#         (-28.9, -28.9, -24.1),
#         (28.9, -28.9, -24.1)
#     ])
#     focal_length = img_shape[1]
#     center = (img_shape[1]/2, img_shape[0]/2)
#     camera_matrix = np.array([[focal_length, 0, center[0]], [0, focal_length, center[1]], [0,0,1]], dtype="double")
#     dist_coeffs = np.zeros((4,1))
#     success, rotation_vector, _ = cv2.solvePnP(model_points, image_points, camera_matrix, dist_coeffs)
#     if not success:
#         return 0
#     pitch = rotation_vector[0][0] * 57.3
#     return pitch


# # ------------------------------
# # Main function: Analyze Frame
# # ------------------------------
# def analyze_frame(frame):
#     fatigue_level = "alert"
#     emotion = "neutral"
#     yawning = False
#     blink = False
#     distracted = False

#     gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
#     h, w = gray.shape[:2]

#     with mp_face.FaceMesh(static_image_mode=False, max_num_faces=1, refine_landmarks=True) as face_mesh:
#         results = face_mesh.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

#         if results.multi_face_landmarks:
#             face_landmarks = results.multi_face_landmarks[0].landmark

#             # Eye and mouth ratios
#             left_eye_idx = [33, 160, 158, 133, 153, 144]
#             right_eye_idx = [362, 385, 387, 263, 373, 380]
#             left_ear = eye_aspect_ratio(face_landmarks, left_eye_idx)
#             right_ear = eye_aspect_ratio(face_landmarks, right_eye_idx)
#             ear = (left_ear + right_ear) / 2.0

#             mar = mouth_aspect_ratio(face_landmarks)
#             head_pose = estimate_head_pose(face_landmarks, frame.shape)

#             # Evaluate state
#             if ear < 0.22:
#                 blink = True
#             if mar > 0.6:
#                 yawning = True
#             if abs(head_pose) > 25:
#                 distracted = True

#             # Fatigue logic
#             if blink and yawning:
#                 fatigue_level = "very_drowsy"
#                 play_alert()
#             elif blink:
#                 fatigue_level = "drowsy"
#             elif distracted:
#                 fatigue_level = "distracted"
#             else:
#                 fatigue_level = "alert"

#     # Emotion / Stress
#     try:
#         analysis = DeepFace.analyze(frame, actions=["emotion"], enforce_detection=False)
#         emotion = analysis[0]['dominant_emotion']
#     except Exception:
#         pass

#     # Stress heuristic
#     stress_level = "high" if emotion in ["angry", "fear", "sad"] else "normal"

#     return {
#         "fatigue_level": fatigue_level,
#         "emotion": emotion,
#         "stress_level": stress_level,
#         "blink": blink,
#         "yawn": yawning,
#         "distracted": distracted
#     }
import cv2
import numpy as np
import random
import time
from .utils.alert import play_alert_sound

def analyze_image_bytes(image_bytes):
    np_arr = np.frombuffer(image_bytes, np.uint8)
    frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    # --- AI Simulation / Placeholder ---
    fatigue_score = random.uniform(0, 1)
    stress_score = random.uniform(0, 1)
    emotion = random.choice(["Happy", "Neutral", "Sad", "Angry", "Tired"])

    if fatigue_score > 0.7:
        status = "Drowsy"
        play_alert_sound()
    elif stress_score > 0.6:
        status = "Stressed"
    else:
        status = "Alert"

    return {
        "emotion": emotion,
        "fatigue_score": round(fatigue_score, 2),
        "stress_score": round(stress_score, 2),
        "status": status
    }

def analyze_video_file(video_path):
    cap = cv2.VideoCapture(video_path)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    blinks, yawns, fatigue_frames = 0, 0, 0

    for _ in range(total_frames):
        ret, frame = cap.read()
        if not ret:
            break
        if random.random() > 0.9:
            blinks += 1
        if random.random() > 0.98:
            yawns += 1
        if random.random() > 0.8:
            fatigue_frames += 1

    cap.release()

    fatigue_ratio = fatigue_frames / total_frames
    if fatigue_ratio > 0.3 or yawns > 10:
        status = "Drowsy"
    elif fatigue_ratio > 0.15:
        status = "Stressed"
    else:
        status = "Alert"

    return {
        "frames": total_frames,
        "blinks": blinks,
        "yawns": yawns,
        "fatigue_ratio": round(fatigue_ratio, 2),
        "status": status
    }
