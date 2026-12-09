from collections import Counter

class TemporalFilter:
    def __init__(self, buffer_size=5):
        # We will store the last 5 frames of gestures. 
        self.buffer_size = buffer_size
        self.gesture_buffer = []

    def update(self, gesture):
        # Add the new gesture to the end of our list
        self.gesture_buffer.append(gesture)
        
        # If the list gets too long, remove the oldest gesture from the beginning
        if len(self.gesture_buffer) > self.buffer_size:
            self.gesture_buffer.pop(0)

        # Don't make a decision until the buffer is completely full
        if len(self.gesture_buffer) < self.buffer_size:
            return "Stabilizing..."

        # Find the most frequent gesture in our recent memory
        counter = Counter(self.gesture_buffer)
        most_common_gesture, count = counter.most_common(1)[0]

        # Require a strict consensus: the same gesture must appear in at least 4 out of 5 frames (80%)
        if count >= (self.buffer_size * 0.8):
            return most_common_gesture
        else:
            return "Unstable"