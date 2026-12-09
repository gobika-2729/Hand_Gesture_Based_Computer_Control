# 🖐️ Vision-Based Hand Gesture Computer Control & Biometric Security

A real-time, touchless Human-Computer Interaction (HCI) system that enables seamless Windows PC, media, and PowerPoint presentation control using hand gestures—protected by a 128D facial recognition security gateway. Using just an ordinary built-in or USB webcam, the system eliminates the need for physical peripherals or expensive depth sensors.

Powered by **Google MediaPipe Hands**, **OpenCV**, **dlib (FaceNet)**, and **Flask**, this framework translates 21-point 3D hand landmarks into jitter-free operating system commands, served through a clean localhost web dashboard.

---

## ⚡ Key Features

- 🔐 **128D Biometric Security Firewall:** Authenticates the authorized user via deep metric facial embeddings (`face_recognition` / dlib) with a strict Euclidean distance threshold ($D < 0.60$). Optimized to run every 10 frames so the system maintains a smooth **28–30 FPS on a standard CPU**.
- ✋ **21-Point 3D Hand Landmark Tracking:** Uses Google MediaPipe Hands to extract real-time spatial coordinates from a mirrored 640×480 webcam feed for natural, intuitive control.
- 🎯 **Spatial Deadband Filtering (Anti-Jitter):** Eliminates involuntary hand tremors during continuous controls by enforcing an anchor-based movement threshold (10 px for scrolling, 15 px for brightness).
- ⏱️ **Temporal Debounce Rate Limiting:** Prevents high-FPS cameras from firing repeated commands by applying calibrated cooldown timers (1.5s for slides, 2.0s for screenshots, 5.0s for app toggles).
- 🛡️ **Logical Cardinality Safety Interlock:** Continuously monitors hand count ($N_{\text{hands}}$). If more than one hand enters the frame ($N_{\text{hands}} > 1$), the system displays `MULTIPLE HANDS - PAUSED` and blocks all OS inputs to prevent accidental interference.
- 🌐 **Localhost Web Dashboard:** Hosted via Flask (`http://localhost:5000`) featuring live MJPEG video streaming, biometric enrollment, login gateway, and real-time status overlays.
- ⚡ **1-Click Windows Launcher:** Includes a custom `start_system.bat` script that activates the virtual environment, starts the Flask server, and opens the dashboard automatically.

---

## 🎮 Gesture Controls Reference

| Gesture | Action | Description |
| :--- | :--- | :--- |
| 👍 **Thumb Up** | Start Slideshow | Simulates `F5` key to launch PowerPoint presentation mode (1.5s cooldown) |
| 👎 **Thumb Down** | Exit Slideshow | Simulates `ESC` key to exit presentation mode (1.5s cooldown) |
| ✊ **Closed Fist** | Play / Pause | Toggles media playback (`playpause` media key) |
| 👈 / 👉 **Hand Swipe** | Previous / Next Slide | Navigates slides using Left / Right arrow keys (1.5s cooldown) |
| 🤏 **Little Finger Pinch** | Capture Screenshot | Captures and saves a timestamped full-screen PNG when distance < 40 px (2.0s cooldown) |
| 👌 **OK Sign (Pinch)** | Confirm / Select | Triggers `Enter` keystroke when thumb and index distance < 40 px |
| ✌️ **V-Shape + Move** | Adjust Brightness | Modulates screen brightness up/down past a 15 px vertical deadband |
| ☝️ **Vertical Hand Move** | Scroll Up / Down | Smoothly scrolls documents/webpages past a 10 px vertical deadband |
| 🤟 **Spider Gesture** | Open PowerPoint | Launches Microsoft PowerPoint directly from Windows (5.0s cooldown) |
| 🙌 **Two Hands in Frame** | Safety Pause | Immediately locks all OS controls until only one hand remains |

---

## 🚀 Quick Start Guide

### Prerequisites
- **OS:** Windows 10 or Windows 11
- **Python:** Python 3.9, 3.10, 3.11, or 3.12
- **Hardware:** Standard built-in laptop webcam or external USB camera

### 1. Clone the Repository
```bash
git clone [https://github.com/gobika-2729/Hand_Gesture_Based_Computer_Control.git](https://github.com/gobika-2729/Hand_Gesture_Based_Computer_Control.git)
cd Hand_Gesture_Based_Computer_Control
```

### 2. Create Virtual Environment & Install Dependencies
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run the Application
You can launch the system in either of two ways:

- **Option A: 1-Click Launcher (Windows)**  
  Double-click `start_system.bat` (automatically activates `venv`, launches the Flask server, and opens `http://localhost:5000` in your browser).

- **Option B: Terminal / Command Prompt**
  ```bash
  python app.py
  ```
  Then open `http://localhost:5000` in your web browser, enroll your face, and start controlling your PC touch-free.

---

## 🛠️ Architecture & Project Structure

```text
Hand_Gesture_Based_Computer_Control/
├── module1_vision/
│   ├── hand_tracker.py          # MediaPipe 21-point 3D hand landmark extraction
│   └── gesture_detector.py      # 2D Euclidean pinch math & kinematic Y-axis classification
├── module2_security/
│   ├── face_enrollment.py       # Clean frame capture & biometric profile registration
│   ├── feature_extractor.py     # 128D facial embedding extraction
│   ├── user_verifier.py         # 128D Euclidean distance matching (D < 0.60)
│   ├── temporal_filter.py       # Stabilization & filtering utilities
│   └── password_manager.py      # Local credential management
├── module3_control/
│   └── action_controller.py     # PyAutoGUI OS commands, spatial deadbands & cooldown timers
├── templates/
│   ├── login.html               # Biometric authentication gateway UI
│   ├── enroll.html              # Live webcam enrollment interface
│   └── home.html                # Main live video dashboard & status HUD
├── app.py                       # Main Flask web server & MJPEG video streaming loop
├── start_system.bat             # Windows 1-click automated launcher
├── requirements.txt             # Project library dependencies
└── README.md                    # Project documentation
```

---

## 📦 Required Libraries

- **OpenCV (`opencv-python`):** Live webcam capture, BGR-to-RGB conversion, mirroring, and HUD overlay rendering.
- **MediaPipe (`mediapipe`):** Google's real-time 21-point 3D hand landmark detection framework.
- **Face Recognition (`face_recognition` / `dlib`):** 128-dimensional deep metric facial embedding and authentication engine.
- **Flask (`flask`):** Lightweight Python web server for hosting the localhost dashboard and video stream.
- **PyAutoGUI (`pyautogui`):** Cross-application synthetic keyboard, media, and scroll automation.
- **Screen Brightness Control (`screen-brightness-control`):** Direct hardware display brightness modulation.
- **NumPy (`numpy`):** High-speed vector math and coordinate matrix operations.

---

## 📄 License

This project is licensed under the MIT License - see the `LICENSE` file for details.
