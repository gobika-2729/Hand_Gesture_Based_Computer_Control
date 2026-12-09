import tkinter as tk
from tkinter import font
import cv2
from PIL import Image, ImageTk

# Import your existing modules exactly as they are
from module1_vision.hand_tracker import HandTracker
from module1_vision.gesture_detector import GestureDetector
from module2_security.feature_extractor import FeatureExtractor
from module2_security.user_verifier import UserVerifier
from module2_security.temporal_filter import TemporalFilter
from module2_security.password_manager import PasswordManager
from module3_control.action_controller import ActionController

class GestureAppUI:
    def __init__(self, window, window_title):
        self.window = window
        self.window.title(window_title)
        self.window.geometry("900x600")
        self.window.configure(bg="#1E1E1E") # Dark mode background

        # --- LOAD PROJECT MODULES ---
        self.tracker = HandTracker()
        self.detector = GestureDetector()
        self.extractor = FeatureExtractor()
        self.verifier = UserVerifier(threshold=0.25)
        self.filter = TemporalFilter(buffer_size=5)
        self.pwd_manager = PasswordManager()
        self.action_ctrl = ActionController()

        self.vid = None
        self.is_running = False

        # --- UI LAYOUT: LEFT PANEL (Video) & RIGHT PANEL (Dashboard) ---
        self.left_frame = tk.Frame(self.window, bg="#1E1E1E", width=640, height=480)
        self.left_frame.pack(side=tk.LEFT, padx=10, pady=10)

        self.right_frame = tk.Frame(self.window, bg="#2D2D2D", width=240, bd=2, relief=tk.FLAT)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)

        # Video Canvas
        self.canvas = tk.Canvas(self.left_frame, width=640, height=480, bg="black", highlightthickness=0)
        self.canvas.pack()

        # Custom Fonts
        title_font = font.Font(family="Helvetica", size=16, weight="bold")
        status_font = font.Font(family="Helvetica", size=12)
        cmd_font = font.Font(family="Helvetica", size=14, weight="bold")

        # --- RIGHT PANEL DASHBOARD CONTENT ---
        tk.Label(self.right_frame, text="SYSTEM STATUS", font=title_font, bg="#2D2D2D", fg="#FFFFFF").pack(pady=20)

        # Security Status Label
        self.lbl_security = tk.Label(self.right_frame, text="Camera Offline", font=status_font, bg="#2D2D2D", fg="#AAAAAA")
        self.lbl_security.pack(pady=10)

        # Current Gesture Label
        tk.Label(self.right_frame, text="Recognized Gesture:", font=status_font, bg="#2D2D2D", fg="#888888").pack(pady=(20, 0))
        self.lbl_gesture = tk.Label(self.right_frame, text="None", font=cmd_font, bg="#2D2D2D", fg="#00FFFF")
        self.lbl_gesture.pack(pady=5)

        # OS Command Label
        tk.Label(self.right_frame, text="Last Command:", font=status_font, bg="#2D2D2D", fg="#888888").pack(pady=(20, 0))
        self.lbl_command = tk.Label(self.right_frame, text="Waiting...", font=cmd_font, bg="#2D2D2D", fg="#FFD700")
        self.lbl_command.pack(pady=5)

        # Buttons
        self.btn_start = tk.Button(self.right_frame, text="Start Camera", command=self.start_system, width=20, bg="#4CAF50", fg="white", font=status_font)
        self.btn_start.pack(pady=(40, 10))

        self.btn_stop = tk.Button(self.right_frame, text="Stop Camera", command=self.stop_system, width=20, bg="#F44336", fg="white", font=status_font, state=tk.DISABLED)
        self.btn_stop.pack(pady=10)

        # Quit protocol
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)

    def start_system(self):
        if not self.is_running:
            self.vid = cv2.VideoCapture(0)
            self.is_running = True
            self.btn_start.config(state=tk.DISABLED, bg="#555555")
            self.btn_stop.config(state=tk.NORMAL, bg="#F44336")
            self.lbl_security.config(text="Initializing...", fg="#FFFFFF")
            self.update_frame()

    def stop_system(self):
        if self.is_running:
            self.is_running = False
            self.vid.release()
            self.canvas.delete("all")
            self.btn_start.config(state=tk.NORMAL, bg="#4CAF50")
            self.btn_stop.config(state=tk.DISABLED, bg="#555555")
            
            # Reset UI Labels
            self.lbl_security.config(text="Camera Offline", fg="#AAAAAA")
            self.lbl_gesture.config(text="None", fg="#00FFFF")
            self.lbl_command.config(text="Waiting...", fg="#FFD700")

    def update_frame(self):
        if self.is_running:
            success, frame = self.vid.read()
            if success:
                frame = cv2.flip(frame, 1)
                
                # Run the Vision Pipeline
                frame = self.tracker.find_hands(frame)
                
                status_text = "No Hand Detected"
                sec_color = "#FF3333" # Red
                raw_gesture = "None"
                display_command = "Waiting..."

                if self.tracker.results and self.tracker.results.multi_hand_landmarks:
                    if len(self.tracker.results.multi_hand_landmarks) > 1:
                        status_text = "MULTIPLE HANDS"
                        sec_color = "#FFA500" # Orange
                        self.filter.gesture_buffer.clear()
                    else:
                        lm_list = self.tracker.get_position(frame, hand_no=0)
                        
                        if len(lm_list) > 0:
                            features = self.extractor.extract_features(lm_list)
                            if features is not None:
                                is_auth, distance = self.verifier.verify(features)
                                
                                if is_auth:
                                    raw_gesture = self.detector.basic_gesture(lm_list)
                                    stable_gesture = self.filter.update(raw_gesture)
                                    is_unlocked = self.pwd_manager.update(stable_gesture)
                                    
                                    if is_unlocked:
                                        status_text = "SYSTEM UNLOCKED"
                                        sec_color = "#33FF33" # Green
                                        
                                        # Execute OS actions
                                        action_static = self.action_ctrl.execute_static(stable_gesture)
                                        action_dynamic = self.action_ctrl.execute_dynamic(stable_gesture, lm_list)
                                        
                                        if action_static: display_command = action_static
                                        elif action_dynamic: display_command = action_dynamic
                                        else: display_command = "Active"
                                            
                                    else:
                                        status_text = f"LOCKED (Seq: {len(self.pwd_manager.current_sequence)}/3)"
                                        sec_color = "#FFFF33" # Yellow
                                        display_command = "Enter Password"
                                else:
                                    status_text = "UNKNOWN USER"
                                    sec_color = "#FF3333"
                                    raw_gesture = "ACCESS DENIED"
                                    display_command = "BLOCKED"

                # Update the right-side dashboard labels dynamically
                self.lbl_security.config(text=status_text, fg=sec_color)
                self.lbl_gesture.config(text=raw_gesture)
                if display_command not in ["Active", "Waiting...", "Enter Password", "BLOCKED"]:
                    self.lbl_command.config(text=display_command)

                # Convert OpenCV BGR image to Tkinter RGB image
                cv2image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(cv2image)
                imgtk = ImageTk.PhotoImage(image=img)
                
                # Push image to canvas
                self.canvas.imgtk = imgtk
                self.canvas.create_image(0, 0, anchor=tk.NW, image=imgtk)

            # Loop this function every 15 milliseconds
            self.window.after(15, self.update_frame)

    def on_closing(self):
        self.is_running = False
        if self.vid and self.vid.isOpened():
            self.vid.release()
        self.window.destroy()

if __name__ == "__main__":
    # Create the root window and pass it to our App class
    root = tk.Tk()
    app = GestureAppUI(root, "Biometric Hand Gesture Control Panel")
    root.mainloop()