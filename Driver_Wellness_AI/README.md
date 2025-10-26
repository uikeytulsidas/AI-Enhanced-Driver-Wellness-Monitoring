# 🧠 AI-Enhanced Driver Wellness Monitoring

A real-time AI-driven system that monitors driver wellness through fatigue, stress, and focus detection using computer vision and physiological analysis.  
This project combines **FastAPI**, **OpenCV**, and **Machine Learning** to enhance road safety and driver health.

---

## 🚀 Features

- 👀 **Live Camera Feed** — Monitor driver face and eye activity in real-time.  
- 😴 **Fatigue Detection** — Detect drowsiness using facial landmarks and blink rate.  
- 🧘 **Stress Estimation** — Estimate driver stress using facial expressions or heart rate data.  
- 🔊 **Alert System** — Provide instant warnings for fatigue or distraction.   
- 🌐 **CORS Enabled API** — Seamless frontend-backend integration via FastAPI.

---

## 🏗️ Project Structure





---

## ⚙️ Installation & Setup

### 1️⃣ Clone the repository
```bash
git clone https://github.com/uikeytulsidas/Driver_Wellness_AI.git
cd Driver_Wellness_AI


2️⃣ Create and activate a virtual environment

python -m venv venv
venv\Scripts\activate    # For Windows

3️⃣ Install dependencies

pip install -r requirements.txt


4️⃣ Run the FastAPI server
 From the project root directory:
 uvicorn app.main:app --reload

Server will start at:
👉 http://127.0.0.1:8000


for Frontend :-
streamlit run ui/streamlit_app.py


🤝 Contributing

Pull requests are welcome!
For major changes, please open an issue first to discuss what you’d like to change.
