import cv2
import customtkinter as ctk
from PIL import Image, ImageTk
from module1_vision.hand_tracker import HandTracker
from module1_vision.gesture_detector import GestureDetector
from module2_security.user_verifier import UserVerifier
from module3_control.action_controller import ActionController

# --- UI Setup ---
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class GestureControlApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("Touchless PC Controller - Security Hub")
        self.geometry("1000x650")
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Modules
        self.cap = cv2.VideoCapture(0)
        self.tracker = HandTracker()
        self.detector = GestureDetector()
        self.verifier = UserVerifier(tolerance=0.6)
        self.action_ctrl = ActionController()
        
        self.frame_count = 0
        self.is_auth = False
        self.auth_status = "Scanning Face..."
        
        self.setup_ui()
        self.update_video() # Start the loop

    def setup_ui(self):
        # 1. Main Grid Layout (Video on left, Dashboard on right)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(0, weight=1)

        # 2. Left Panel (Video Feed)
        self.video_frame = ctk.CTkFrame(self, corner_radius=10)
        self.video_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.video_label = ctk.CTkLabel(self.video_frame, text="Initializing Camera...")
        self.video_label.pack(expand=True, fill="both", padx=10, pady=10)

        # 3. Right Panel (Dashboard)
        self.dash_frame = ctk.CTkFrame(self, width=350, corner_radius=10)
        self.dash_frame.grid(row=0, column=1, padx=(0, 20), pady=20, sticky="nsew")
        
        # Dashboard Title
        title = ctk.CTkLabel(self.dash_frame, text="SYSTEM STATUS", font=ctk.CTkFont(size=20, weight="bold"))
        title.pack(pady=(20, 10))

        # Auth Status
        self.auth_label = ctk.CTkLabel(self.dash_frame, text="UNAUTHORIZED", text_color="#FF4C4C", font=ctk.CTkFont(size=18, weight="bold"))
        self.auth_label.pack(pady=10)

        # Current Gesture Display
        ctk.CTkLabel(self.dash_frame, text="Current Gesture:", font=ctk.CTkFont(size=14)).pack(pady=(20, 0))
        self.gesture_label = ctk.CTkLabel(self.dash_frame, text="None", font=ctk.CTkFont(size=22, weight="bold"), text_color="#00D2FF")
        self.gesture_label.pack(pady=5)

        # Current Action Display
        ctk.CTkLabel(self.dash_frame, text="Executing Command:", font=ctk.CTkFont(size=14)).pack(pady=(20, 0))
        self.action_label = ctk.CTkLabel(self.dash_frame, text="Waiting...", font=ctk.CTkFont(size=18, weight="bold"), text_color="#39FF14")
        self.action_label.pack(pady=5)

        # Cheat Sheet
        cheat_sheet = ctk.CTkFrame(self.dash_frame, corner_radius=10, fg_color="gray15")
        cheat_sheet.pack(padx=20, pady=30, fill="x")
        
        ctk.CTkLabel(cheat_sheet, text="Command Guide", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(10, 5))
        guide_text = (
            "Spider = Open/Close PPT\n"
            "OK Sign = Open Presentation\n"
            "Thumb Up = Start Slide Show\n"
            "Thumb Down = End Slide Show\n"
            "3 Fingers = Next Slide\n"
            "4 Fingers = Previous Slide\n"
            "Index Point = Scroll Up/Down\n"
            "V-Shape = Brightness Up/Down\n"
            "Pinky Pinch = Screenshot\n"
            "Closed Fist = Play/Pause"
        )
        ctk.CTkLabel(cheat_sheet, text=guide_text, font=ctk.CTkFont(size=12), justify="left").pack(pady=(0, 10), padx=10)

        # Quit Button
        self.quit_btn = ctk.CTkButton(self.dash_frame, text="SHUTDOWN SYSTEM", fg_color="#FF4C4C", hover_color="#B22222", command=self.on_closing)
        self.quit_btn.pack(side="bottom", pady=20)

    def update_video(self):
        success, frame = self.cap.read()
        if success:
            frame = cv2.flip(frame, 1)
            self.frame_count += 1
            
            # 1. Face Verification (Every 10 frames)
            if self.frame_count % 10 == 0:
                self.is_auth, self.auth_status = self.verifier.verify(frame)
                if self.is_auth:
                    self.auth_label.configure(text=f"UNLOCKED ({self.auth_status})", text_color="#39FF14")
                else:
                    self.auth_label.configure(text=f"LOCKED ({self.auth_status})", text_color="#FF4C4C")
            
            # 2. Hand Tracking
            frame = self.tracker.find_hands(frame)
            
            display_gesture = "None"
            display_action = "Waiting..."

            if self.tracker.results and self.tracker.results.multi_hand_landmarks:
                if len(self.tracker.results.multi_hand_landmarks) > 1:
                    display_gesture = "MULTIPLE HANDS"
                    display_action = "PAUSED (Safety Rule)"
                else:
                    lm_list = self.tracker.get_position(frame, hand_no=0)
                    if len(lm_list) > 0:
                        if self.is_auth:
                            # 3. Process Gestures & Actions
                            display_gesture = self.detector.basic_gesture(lm_list)
                            action_str = self.action_ctrl.execute_dynamic(display_gesture, lm_list)
                            
                            if action_str:
                                display_action = action_str
                            else:
                                display_action = "Active..."
                        else:
                            display_gesture = "ACCESS DENIED"
                            display_action = "BLOCKED"

            # Update Text Labels
            self.gesture_label.configure(text=display_gesture)
            self.action_label.configure(text=display_action)

            # 4. Convert OpenCV image to PIL Image for UI
            # Convert BGR to RGB so colors look correct
            cv_img = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv_img)
            
            # Resize image to fit the UI panel
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.configure(image=imgtk)
            self.video_label.image = imgtk

        # Schedule the next frame update in 10 milliseconds
        self.after(10, self.update_video)

    def on_closing(self):
        self.cap.release()
        self.destroy()

if __name__ == "__main__":
    app = GestureControlApp()
    app.mainloop()