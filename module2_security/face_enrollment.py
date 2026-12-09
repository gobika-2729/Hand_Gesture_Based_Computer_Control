import cv2
import face_recognition
import numpy as np
import os

def enroll_face():
    # Set up the path to save the face data
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data_dir = os.path.join(base_dir, 'data')
    
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    cap = cv2.VideoCapture(0)
    print("--- Face Registration ---")
    print("Look directly at the camera.")
    print("Press 's' on your keyboard to capture and save your face.")

    while True:
        success, frame = cap.read()
        if not success:
            break
        
        # Flip the frame so it acts like a mirror
        frame = cv2.flip(frame, 1)
        
        # Convert the image from BGR color (which OpenCV uses) to RGB color (which face_recognition uses)
        
        
        # Find all faces in the current frame
        face_locations = face_recognition.face_locations(rgb_frame)
        
        # Draw a green box around the face if exactly one is found
        if len(face_locations) == 1:
            top, right, bottom, left = face_locations[0]
            cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            cv2.putText(frame, "Face Detected - Press 's' to save", (20, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        elif len(face_locations) > 1:
            cv2.putText(frame, "Multiple faces detected! Please stand alone.", (20, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        else:
            cv2.putText(frame, "No face detected. Look at the camera.", (20, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

        cv2.imshow('Face Registration', frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('s') and len(face_locations) == 1:
            print("Processing face data...")
            # Extract the 128 mathematical measurements that make up your specific face
            face_encoding = face_recognition.face_encodings(rgb_frame, face_locations)[0]
            
            # Save these measurements to a file
            save_path = os.path.join(data_dir, 'registered_face.npy')
            np.save(save_path, face_encoding)
            
            print(f"Success! Face profile saved to {save_path}")
            break
        elif key == ord('q'):
            print("Registration cancelled.")
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    enroll_face()