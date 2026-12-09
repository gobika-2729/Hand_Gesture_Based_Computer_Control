import math

class GestureDetector:
    def __init__(self):
        self.tip_ids = [4, 8, 12, 16, 20]

    def get_distance(self, p1, p2):
        return math.hypot(p2[1] - p1[1], p2[2] - p1[2])

    def basic_gesture(self, lm_list):
        if len(lm_list) == 0:
            return "No Hand"

        fingers_up = []

        thumb_tip_x = lm_list[self.tip_ids[0]][1]
        thumb_knuckle_x = lm_list[self.tip_ids[0] - 1][1]
        pinky_base_x = lm_list[17][1]

        if abs(thumb_tip_x - pinky_base_x) > abs(thumb_knuckle_x - pinky_base_x):
            fingers_up.append(1)
        else:
            fingers_up.append(0)

        for id in range(1, 5):
            if lm_list[self.tip_ids[id]][2] < lm_list[self.tip_ids[id] - 2][2]:
                fingers_up.append(1)
            else:
                fingers_up.append(0)

        total_fingers = fingers_up.count(1)
        thumb_tip = lm_list[4]
        pinch_threshold = 40

        # 1. OK Sign
        if self.get_distance(thumb_tip, lm_list[8]) < pinch_threshold and fingers_up[2:] == [1, 1, 1]:
            return "OK Sign"
            
        # 2. Little Finger Pinch 
        if self.get_distance(thumb_tip, lm_list[20]) < pinch_threshold and fingers_up[1:4] == [0, 0, 0]:
            return "Little Finger Pinch"

        # 3. Thumb Up & Thumb Down & Closed Fist (Expanded Fist zone for reliability)
        if fingers_up[1:] == [0, 0, 0, 0]:
            # Requires a deliberate upward point now
            if lm_list[4][2] < lm_list[2][2] - 25:  
                return "Thumb Up"
            # Requires a deliberate downward point now
            elif lm_list[4][2] > lm_list[2][2] + 15:
                return "Thumb Down"
            else:
                return "Closed Fist" 
                
        # --- SLIDE NAVIGATION GESTURES ---
        if fingers_up == [0, 1, 1, 1, 0]:
            return "Three Fingers"
            
        if fingers_up == [0, 1, 1, 1, 1]:
            return "Four Fingers"

        # 4. PowerPoint Toggle
        if fingers_up[1] == 1 and fingers_up[2] == 0 and fingers_up[3] == 0 and fingers_up[4] == 1:
            return "Spider Gesture"

        # 5. Dynamic Trackers
        if fingers_up[1:] == [1, 0, 0, 0]: 
            return "Index Point"
        elif fingers_up[1:] == [1, 1, 0, 0]: 
            return "V-Shape"
        elif fingers_up[0:2] == [1, 1] and sum(fingers_up[2:]) == 0: 
            return "L-Shape"

        if total_fingers == 5:
            return "Open Palm"

        return "Unknown"