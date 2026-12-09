import cv2
import numpy as np
import os
import sys

# This line ensures Python can find our module1_vision folder 
# even though this script is inside module2_security
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from module1_vision.hand_tracker import HandTracker
from module2_security.feature_extractor import FeatureExtractor

def enroll_user():
    # Define the path to our data folder
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data')
    
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    cap = cv2.VideoCapture(0)
    tracker = HandTracker()
    extractor = FeatureExtractor()

    print("--- Authorized User Enrollment ---")
    print("Hold your hand open and flat facing the camera.")
    print("Press 's' on your keyboard to start capturing...")

    is_capturing = False
    captured_features = []
    required_samples = 100  # We will capture 100 frames to get a highly stable average

    while True:
        success, frame = cap.read()
        if not success:
            break
        
        frame = cv2.flip(frame, 1)
        frame = tracker.find_hands(frame)
        lm_list = tracker.get_position(frame)
        
        # If a hand is detected, process it
        if len(lm_list) > 0:
            features = extractor.extract_features(lm_list)
            
            if is_capturing and features is not None:
                captured_features.append(features)
                cv2.putText(frame, f'Capturing: {len(captured_features)}/{required_samples}', (20, 50), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                
                # Once we hit 100 samples, calculate the average and save
                if len(captured_features) >= required_samples:
                    print("Capture complete! Processing...")
                    
                    # Convert the list to a NumPy matrix and find the average of each column
                    profile_array = np.array(captured_features)
                    mean_profile = np.mean(profile_array, axis=0)
                    
                    # Save the mathematical profile to a file
                    save_path = os.path.join(data_dir, 'user_profile.npy')
                    np.save(save_path, mean_profile)
                    
                    print(f"Authorized user profile successfully saved to {save_path}!")
                    break
            elif not is_capturing:
                cv2.putText(frame, "Press 's' to start enrollment", (20, 50), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        else:
            cv2.putText(frame, "No hand detected. Bring hand into frame.", (20, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        cv2.imshow('User Enrollment', frame)

        key = cv2.waitKey(1) & 0xFF
        # Press 's' to start the capture process
        if key == ord('s') and not is_capturing:
            is_capturing = True
            print("Capturing started! Keep your hand steady...")
        # Press 'q' to cancel and quit early
        elif key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    enroll_user()