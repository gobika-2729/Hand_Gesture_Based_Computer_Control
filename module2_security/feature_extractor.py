import math

class FeatureExtractor:
    def __init__(self):
        pass

    def get_distance(self, p1, p2):
        return math.hypot(p2[1] - p1[1], p2[2] - p1[2])

    def extract_features(self, lm_list):
        if len(lm_list) == 0:
            return None

        # 1. Reference Distance: Wrist (0) to Middle Knuckle (9)
        ref_length = self.get_distance(lm_list[0], lm_list[9])
        if ref_length == 0:
            ref_length = 1

        # 2. Extract RIGID distances (Palm and Knuckles ONLY, NO fingertips)
        # Because we only measure the base of the fingers, making a fist won't break the profile.
        palm_width = self.get_distance(lm_list[5], lm_list[17])
        wrist_to_index = self.get_distance(lm_list[0], lm_list[5])
        wrist_to_pinky = self.get_distance(lm_list[0], lm_list[17])
        index_to_mid = self.get_distance(lm_list[5], lm_list[9])
        mid_to_ring = self.get_distance(lm_list[9], lm_list[13])
        ring_to_pinky = self.get_distance(lm_list[13], lm_list[17])

        # 3. Normalize to make it scale-invariant
        features = [
            palm_width / ref_length,
            wrist_to_index / ref_length,
            wrist_to_pinky / ref_length,
            index_to_mid / ref_length,
            mid_to_ring / ref_length,
            ring_to_pinky / ref_length
        ]

        return features