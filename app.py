from flask import Flask, render_template, request, redirect, url_for, Response
import cv2
import os

# --- IMPORT YOUR PROJECT MODULES ---
from module1_vision.hand_tracker import HandTracker
from module1_vision.gesture_detector import GestureDetector
from module2_security.user_verifier import UserVerifier
from module3_control.action_controller import ActionController

app = Flask(__name__)
app.secret_key = "secure_project_key"

# Initialize AI Modules
tracker = HandTracker()
detector = GestureDetector()
verifier = UserVerifier(tolerance=0.6)
action_ctrl = ActionController()

camera = cv2.VideoCapture(0)

# Global variables to share data between the video stream and the web pages
global_clean_frame = None
system_mode = "login"  # Can be 'login', 'enroll', or 'home'
frame_count = 0
is_auth = False
auth_status = "Waiting..."
current_gesture = "None"
current_action = "Waiting..."

def generate_frames():
    global global_clean_frame, frame_count, is_auth, auth_status, current_gesture, current_action
    
    while True:
        success, frame = camera.read()
        if not success:
            break
            
        frame = cv2.flip(frame, 1)
        # Save a clean copy of the frame (without drawings) in case the user clicks "Capture Face"
        global_clean_frame = frame.copy() 
        
        # --- ONLY RUN AI IF WE ARE ON THE HOME DASHBOARD ---
        if system_mode == "home":
            frame_count += 1
            
            # 1. Face Verification (Every 10 frames to save CPU)
            if frame_count % 10 == 0:
                is_auth, auth_status = verifier.verify(frame)
            
            # 2. Hand Tracking & Gestures
            frame = tracker.find_hands(frame)
            
            if tracker.results and tracker.results.multi_hand_landmarks:
                if len(tracker.results.multi_hand_landmarks) > 1:
                    current_gesture = "MULTIPLE HANDS"
                    current_action = "PAUSED (Safety Rule)"
                else:
                    lm_list = tracker.get_position(frame, hand_no=0)
                    if len(lm_list) > 0:
                        if is_auth:
                            # 3. Process Gestures & Control OS
                            current_gesture = detector.basic_gesture(lm_list)
                            action_str = action_ctrl.execute_dynamic(current_gesture, lm_list)
                            
                            if action_str:
                                current_action = action_str
                        else:
                            current_gesture = "ACCESS DENIED"
                            current_action = "BLOCKED"
            else:
                current_gesture = "None"

            # Draw system status on the video feed
            color = (0, 255, 0) if is_auth else (0, 0, 255)
            cv2.putText(frame, f"Auth: {auth_status}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            cv2.putText(frame, f"Gesture: {current_gesture}", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(frame, f"Command: {current_action}", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 255), 2)

        # Compress frame for the web
        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# --- WEB ROUTES ---

@app.route('/')
def index():
    global system_mode
    system_mode = "login"
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    global system_mode
    system_mode = "login"
    if request.method == 'POST':
        return redirect(url_for('enroll'))
    return render_template('login.html')

@app.route('/enroll')
def enroll():
    global system_mode
    system_mode = "enroll"
    return render_template('enroll.html')

@app.route('/capture_face', methods=['POST'])
def capture_face():
    global global_clean_frame
    if global_clean_frame is not None:
        # Save the face to the database folder
        filepath = os.path.join("database", "enrolled_user.jpg")
        cv2.imwrite(filepath, global_clean_frame)
        print("Face successfully captured and saved!")
        
        # (Optional) If your verifier needs to reload the image immediately, you can call it here.
        # verifier.load_reference(filepath)
        
    return redirect(url_for('home'))

@app.route('/home')
def home():
    global system_mode
    system_mode = "home"
    return render_template('home.html')

@app.route('/about')
def about():
    global system_mode
    system_mode = "about"
    return render_template('about.html')

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    os.makedirs("database", exist_ok=True)
    app.run(debug=True, port=5000, threaded=True)