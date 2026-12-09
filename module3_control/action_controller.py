import pyautogui
import time
import math
import os
import datetime
import screen_brightness_control as sbc

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

class ActionController:
    def __init__(self):
        self.prev_bright_y = 0
        self.prev_scroll_y = 0
        self.ppt_open = False
        self.ppt_locked = False 
        self.in_ppt_menu = False  # NEW: Tracks if we are in the PowerPoint "Recent Files" menu
        
        self.timers = {
            'swipe': 0, 'thumb': 0, 'ok': 0,
            'fist': 0, 'screen': 0, 'bright': 0, 'scroll': 0,
            'menu_nav': 0  # NEW: Timer for navigating the menu smoothly
        }

    def get_distance(self, p1, p2):
        return math.hypot(p2[1] - p1[1], p2[2] - p1[2])

    def execute_static(self, gesture):
        return None

    def execute_dynamic(self, gesture, lm_list):
        if len(lm_list) == 0:
            return None

        current_time = time.time()
        action = None

        # Reset trackers when gesture is lost
        if gesture != "Spider Gesture":
            self.ppt_locked = False
        if gesture != "V-Shape":
            self.prev_bright_y = 0
        if gesture != "Index Point":
            self.prev_scroll_y = 0
        
        # --- 1. DYNAMIC NAVIGATION (Menu vs Slides) ---
        if gesture == "Three Fingers":
            if self.in_ppt_menu:
                # Move DOWN the recent files list
                if current_time - self.timers['menu_nav'] > 0.8:
                    pyautogui.press('down')
                    action = "Menu: Move Down"
                    self.timers['menu_nav'] = current_time
            else:
                # Next Slide
                if current_time - self.timers['swipe'] > 1.5:
                    pyautogui.press('right')
                    action = "Next Slide -->"
                    self.timers['swipe'] = current_time
                
        elif gesture == "Four Fingers":
            if self.in_ppt_menu:
                # Move UP the recent files list
                if current_time - self.timers['menu_nav'] > 0.8:
                    pyautogui.press('up')
                    action = "Menu: Move Up"
                    self.timers['menu_nav'] = current_time
            else:
                # Previous Slide
                if current_time - self.timers['swipe'] > 1.5:
                    pyautogui.press('left')
                    action = "<-- Previous Slide"
                    self.timers['swipe'] = current_time

        elif gesture == "OK Sign":
            if self.in_ppt_menu:
                # Select the highlighted file and open it
                if current_time - self.timers['ok'] > 1.5:
                    pyautogui.press('enter')
                    self.in_ppt_menu = False  # Exit menu mode
                    action = "File Selected & Opened"
                    self.timers['ok'] = current_time
            else:
                # Normal Enter Key action
                if current_time - self.timers['ok'] > 2.0:
                    pyautogui.press('enter')
                    action = "Open Presentation (Enter)"
                    self.timers['ok'] = current_time

        # --- 2. SCROLLING (Index Point) ---
        elif gesture == "Index Point":
            y_pos = lm_list[8][2]
            if self.prev_scroll_y != 0:
                diff = self.prev_scroll_y - y_pos 
                # Move hand up/down by 10 pixels to trigger scroll
                if abs(diff) > 10 and (current_time - self.timers['scroll'] > 0.1):
                    if diff > 10:
                        pyautogui.scroll(150)
                        action = "Scroll Up"
                    elif diff < -10:
                        pyautogui.scroll(-150)
                        action = "Scroll Down"
                    self.timers['scroll'] = current_time
            self.prev_scroll_y = y_pos

        # --- 3. BRIGHTNESS (V-Shape) ---
        elif gesture == "V-Shape":
            y_pos = lm_list[8][2]
            if self.prev_bright_y != 0:
                diff = self.prev_bright_y - y_pos 
                if abs(diff) > 15 and (current_time - self.timers['bright'] > 0.1):
                    try:
                        current_b = sbc.get_brightness()[0]
                        if diff > 15:
                            sbc.set_brightness(min(100, current_b + 5))
                            action = "Brightness +++"
                        elif diff < -15:
                            sbc.set_brightness(max(0, current_b - 5))
                            action = "Brightness ---"
                        self.timers['bright'] = current_time
                    except Exception:
                        pass
            self.prev_bright_y = y_pos

        # --- 4. PRESENTATION HOTKEYS ---
        elif gesture == "Thumb Up":
            if current_time - self.timers['thumb'] > 1.5:
                pyautogui.press('f5')
                action = "Start Slide Show"
                self.timers['thumb'] = current_time
                
        elif gesture == "Thumb Down": 
            if current_time - self.timers['thumb'] > 1.5:
                pyautogui.press('esc')
                action = "End Slide Show"
                self.timers['thumb'] = current_time

        # --- 5. POWERPOINT TOGGLE & MENU TRIGGER ---
        elif gesture == "Spider Gesture":
            if not self.ppt_locked:
                if not self.ppt_open:
                    os.system("start POWERPNT.EXE")
                    time.sleep(3.0)  # Wait for PowerPoint to fully load
                    
                    # FIX: Press Tab 3 times to highlight the first file in the Recent list
                    pyautogui.press('tab', presses=3, interval=0.2)
                    
                    self.in_ppt_menu = True  # Tell the system we are in the menu
                    self.ppt_open = True
                    action = "Opened PPT & Recent Files"
                else:
                    os.system("taskkill /f /im POWERPNT.EXE")
                    self.ppt_open = False
                    self.in_ppt_menu = False  # Ensure menu mode turns off if closed
                    action = "Closed PowerPoint"
                self.ppt_locked = True

        # --- 6. MEDIA PLAY/PAUSE (Fixed Sensitivity) ---
        elif gesture == "Closed Fist":
            if current_time - self.timers['fist'] > 1.5:
                pyautogui.press('playpause')
                action = "Play / Pause"
                self.timers['fist'] = current_time

        # --- 7. SCREENSHOT ---
        elif gesture == "Little Finger Pinch":
            if current_time - self.timers['screen'] > 2.0:
                os.makedirs('screenshots', exist_ok=True)
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                filepath = f"screenshots/screenshot_{timestamp}.png"
                pyautogui.screenshot(filepath)
                action = f"Screenshot Saved!"
                self.timers['screen'] = current_time

        return action