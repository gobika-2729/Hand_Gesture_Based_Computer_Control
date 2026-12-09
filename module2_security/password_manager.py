import time

class PasswordManager:
    def __init__(self):
        self.is_unlocked = False
        # Define your secret 3-gesture password here
        self.password = ["Closed Fist", "Victory / V", "Open Palm"]
        self.current_sequence = []
        self.last_gesture = None
        self.last_time = time.time()

    def update(self, stable_gesture):
        # If already unlocked, stay unlocked
        if self.is_unlocked:
            return True

        # Ignore transition noise and empty hands
        if stable_gesture in ["No Hand", "Unstable", "None", "Unknown", "ACCESS DENIED"]:
            return False

        # Reset the attempt if you take longer than 5 seconds between gestures
        if time.time() - self.last_time > 5.0:
            self.current_sequence.clear()
            self.last_gesture = None

        # If a NEW valid gesture is detected, add it to our sequence
        if stable_gesture != self.last_gesture:
            self.current_sequence.append(stable_gesture)
            self.last_gesture = stable_gesture
            self.last_time = time.time()

            # Keep the sequence list at a maximum of 3 items
            if len(self.current_sequence) > len(self.password):
                self.current_sequence.pop(0)

            # Check if the sequence matches the secret password
            if self.current_sequence == self.password:
                self.is_unlocked = True

        return self.is_unlocked