import cv2
import mediapipe as mp

class HandTracker:
    def __init__(self, mode=False, max_hands=2, detection_con=0.5, tracking_con=0.5):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=mode,
            max_num_hands=max_hands,
            min_detection_confidence=detection_con,
            min_tracking_confidence=tracking_con
        )
        self.mp_draw = mp.solutions.drawing_utils

    def find_hands(self, frame, draw=True):
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        self.results = self.hands.process(img_rgb)

        if self.results.multi_hand_landmarks:
            for hand_landmarks in self.results.multi_hand_landmarks:
                if draw:
                    self.mp_draw.draw_landmarks(
                        frame, 
                        hand_landmarks, 
                        self.mp_hands.HAND_CONNECTIONS
                    )
        return frame

    def get_position(self, frame, hand_no=0):
        lm_list = []
        # Check if any hands were detected
        if self.results.multi_hand_landmarks:
            # Get the landmarks for the specific hand (default is the first hand detected)
            my_hand = self.results.multi_hand_landmarks[hand_no]
            
            # Loop through all 21 landmarks
            for id, lm in enumerate(my_hand.landmark):
                # lm.x and lm.y are decimal percentages (e.g., 0.5 means center of screen)
                # We multiply them by the image width and height to get exact pixel coordinates
                h, w, c = frame.shape
                cx, cy = int(lm.x * w), int(lm.y * h)
                lm_list.append([id, cx, cy])
                
        return lm_list