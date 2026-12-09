import numpy as np
import os
import face_recognition
import cv2

class UserVerifier:
    def __init__(self, tolerance=0.5):
        # Tolerance determines strictness. 0.5 is a good balance for face_recognition.
        self.tolerance = tolerance
        self.is_enrolled = False
        self.baseline_face = None

        # Locate and load the saved face profile
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        profile_path = os.path.join(base_dir, 'data', 'registered_face.npy')
        
        if os.path.exists(profile_path):
            self.baseline_face = np.load(profile_path)
            self.is_enrolled = True
            print("Authorized face profile loaded successfully.")
        else:
            print("Warning: No face profile found. Please run face_enrollment.py first.")

    def verify(self, frame):
        if not self.is_enrolled:
            return False, "No Profile"

        # Convert BGR (OpenCV) to RGB using our safe numpy slicing method
        rgb_frame = frame[:, :, ::-1].copy()
        
        # Find faces in the current frame
        face_locations = face_recognition.face_locations(rgb_frame)
        
        if len(face_locations) == 0:
            return False, "No Face Detected"
        elif len(face_locations) > 1:
            return False, "Multiple Faces - Paused"
        
        # Extract the encoding for the single detected face
        live_face_encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]
        
        # Compare the live face to the saved face
        matches = face_recognition.compare_faces([self.baseline_face], live_face_encoding, tolerance=self.tolerance)
        
        # matches is a list, we take the first item
        if matches[0]:
            return True, "Authorized"
        else:
            return False, "Unauthorized"

# --- Standalone Test Code ---
if __name__ == "__main__":
    print("Starting face verification test... Press 'q' to quit.")
    cap = cv2.VideoCapture(0)
    verifier = UserVerifier(tolerance=0.5)
    
    while True:
        success, frame = cap.read()
        if not success:
            break
            
        frame = cv2.flip(frame, 1)
        
        # Run the verification on the current frame
        is_auth, status_msg = verifier.verify(frame)
        
        # Change text color based on authorization status
        color = (0, 255, 0) if is_auth else (0, 0, 255)
        
        cv2.putText(frame, f"Security: {status_msg}", (20, 40), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)
                    
        cv2.imshow("Face Verification Test", frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()