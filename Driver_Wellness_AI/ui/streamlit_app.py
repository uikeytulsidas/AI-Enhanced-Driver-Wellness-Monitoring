# import streamlit as st
# import requests
# import cv2
# import tempfile
# import numpy as np

# # -------------------------------------
# # CONFIGURATION
# # -------------------------------------
# BACKEND_URL = "http://127.0.0.1:8000"  # FastAPI server

# st.set_page_config(
#     page_title="AI Driver Wellness Monitor",
#     page_icon="🚗",
#     layout="wide"
# )

# st.title("🚘 AI-Enhanced Driver Wellness Monitoring")
# st.markdown("This dashboard analyzes driver fatigue, emotion, and wellness in real-time.")

# # -------------------------------------
# # Sidebar controls
# # -------------------------------------
# st.sidebar.header("Upload / Stream Options")
# mode = st.sidebar.radio("Select Mode", ["📁 Upload Video", "📷 Capture via Webcam"])

# # -------------------------------------
# # Upload or Capture
# # -------------------------------------
# if mode == "📁 Upload Video":
#     uploaded_file = st.file_uploader("Upload a driving video (MP4/AVI)", type=["mp4", "avi", "mov"])
#     if uploaded_file is not None:
#         # Save to a temporary file
#         temp_video = tempfile.NamedTemporaryFile(delete=False)
#         temp_video.write(uploaded_file.read())

#         st.video(uploaded_file)

#         if st.button("Analyze Video"):
#             with st.spinner("Analyzing driver wellness... ⏳"):
#                 files = {"file": open(temp_video.name, "rb")}
#                 response = requests.post(f"{BACKEND_URL}/analyze_video/", files=files)

#             if response.status_code == 200:
#                 result = response.json()
#                 st.success("✅ Analysis Complete!")
#                 st.json(result)
#             else:
#                 st.error("❌ Failed to analyze video. Check backend logs.")

# elif mode == "📷 Capture via Webcam":
#     st.warning("Webcam analysis requires OpenCV (local only, not Streamlit Cloud).")

#     if st.button("Start Camera"):
#         cap = cv2.VideoCapture(0)
#         stframe = st.empty()

#         while True:
#             ret, frame = cap.read()
#             if not ret:
#                 break

#             # Convert frame to bytes
#             _, buffer = cv2.imencode(".jpg", frame)
#             frame_bytes = buffer.tobytes()

#             # Send to backend
#             response = requests.post(f"{BACKEND_URL}/analyze_frame/", files={"file": ("frame.jpg", frame_bytes, "image/jpeg")})
#             if response.status_code == 200:
#                 data = response.json()
#                 cv2.putText(frame, f"Emotion: {data.get('emotion', 'Unknown')}", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
#                 cv2.putText(frame, f"Fatigue: {data.get('fatigue_level', 'Unknown')}", (30, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 2)

#             stframe.image(frame, channels="BGR")
#         cap.release()



import streamlit as st
import requests
import cv2
import tempfile
import numpy as np

BACKEND_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Driver Wellness Monitor", page_icon="🚗", layout="wide")

st.title("🚘 AI-Enhanced Driver Wellness Monitoring")
st.markdown("Detects **fatigue**, **stress**, and **emotion** in real-time using AI.")

st.sidebar.header("Input Options")
mode = st.sidebar.radio("Select Mode", ["📁 Upload Video", "📷 Webcam Mode"])

if mode == "📁 Upload Video":
    video_file = st.file_uploader("Upload a driving video (MP4/AVI)", type=["mp4", "avi"])
    if video_file:
        temp_video = tempfile.NamedTemporaryFile(delete=False)
        temp_video.write(video_file.read())
        st.video(video_file)

        if st.button("Analyze Video"):
            with st.spinner("Analyzing video..."):
                files = {"file": open(temp_video.name, "rb")}
                res = requests.post(f"{BACKEND_URL}/analyze_video/", files=files)
                if res.status_code == 200:
                    st.success("✅ Analysis Complete")
                    st.json(res.json())
                else:
                    st.error("❌ Error connecting to backend")

elif mode == "📷 Webcam Mode":
    stframe = st.empty()
    if st.button("Start Monitoring"):
        cap = cv2.VideoCapture(0)
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            _, buffer = cv2.imencode(".jpg", frame)
            res = requests.post(f"{BACKEND_URL}/analyze_frame/", files={"file": ("frame.jpg", buffer.tobytes(), "image/jpeg")})
            if res.status_code == 200:
                data = res.json()
                cv2.putText(frame, f"Status: {data['status']}", (30, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 2)
                cv2.putText(frame, f"Emotion: {data['emotion']}", (30, 90), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,255,0), 2)
            stframe.image(frame, channels="BGR")
        cap.release()

