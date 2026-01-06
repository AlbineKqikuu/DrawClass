import cv2
import mediapipe as mp
import numpy as np
import math
import time
import traceback

# Importojmë modulin e defuzzification për të kontrolluar "intensitetin e vizatimit"
from defuzzification import Defuzzification

# Përdorim CAP_DSHOW për Windows që të jetë më i qëndrueshëm
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
if not cap.isOpened():
    print("Error: Could not open camera.")
    print("Please check if the camera is connected and not used by another application.")
    print("Press Enter to exit...")
    input()
    exit()

mpHands = mp.solutions.hands  # type: ignore[attr-defined]
hands = mpHands.Hands(max_num_hands=1)  # type: ignore[attr-defined]
mpDraw = mp.solutions.drawing_utils  # type: ignore[attr-defined]

# Krijojmë një objekt për Defuzzification – do ta përdorim për trashësinë e vizatimit
defuzz = Defuzzification()

# Metoda e defuzzification që përdorim fillimisht (mund të ndryshohet me tastierë)
current_method = "mom"  # mund të jetë: "centroid", "mom", "lom"

canvas = None
draw_point = None
eraser_size = 50

# -------------------------
# SETUP FOR COLORS & GESTURE
# -------------------------
# 8 Colors (BGR Format)
colors = [
    (255, 0, 0),    # Blue
    (0, 255, 0),    # Green
    (0, 0, 255),    # Red
    (0, 255, 255),  # Yellow
    (255, 0, 255),  # Magenta
    (255, 255, 0),  # Cyan
    (0, 165, 255),  # Orange
    (0, 0, 0)       # Black
]

color_index = 0
current_color = colors[color_index]

# Variables for Speed Calculation
prev_time = 0
prev_hand_pos = None # (x, y) of wrist or center

# Variables for Gesture Detection (Pinky Shake)
prev_pinky_x = 0
gesture_cooldown = 0 # Frames to wait after a change
feedback_timer = 0 # Timer for showing UI messages

draw_point = None
eraser_size = 50


def fingers_up(hand_landmarks):
    tipIds = [4, 8, 12, 16, 20]
    fingers = []

    # Thumb
    if hand_landmarks.landmark[tipIds[0]].x < hand_landmarks.landmark[tipIds[0]-1].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # Other 4 fingers
    for i in range(1, 5):
        if hand_landmarks.landmark[tipIds[i]].y < hand_landmarks.landmark[tipIds[i]-2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers


def distance(p1, p2):
    return math.dist(p1, p2)


print("Starting camera loop... Press 'q' to quit.")

try:
    while True:
        success, img = cap.read()
        if not success:
            print("Warning: Failed to read frame from camera (success=False). Exiting loop.")
            break

        img = cv2.flip(img, 1)

        # CREATE CANVAS SAME SIZE AS CAMERA
        if canvas is None:
            h, w, c = img.shape
            canvas = np.ones((h, w, 3), np.uint8) * 255

        imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        results = hands.process(imgRGB)

        if results.multi_hand_landmarks:
            handLms = results.multi_hand_landmarks[0]

            h, w, c = img.shape
            lmList = []
            for lm in handLms.landmark:
                lmList.append([int(lm.x * w), int(lm.y * h)])

            fingers = fingers_up(handLms)

            index_up = fingers[1] == 1
            middle_up = fingers[2] == 1
            thumb_up = fingers[0] == 1
            all_up = fingers == [1, 1, 1, 1, 1]

            index_pos = lmList[8]
            middle_pos = lmList[12]
            thumb_pos = lmList[4]

            # -------------------------
            # 1. CALCULATE HAND SPEED
            # -------------------------
            # Përdorim kyçin e dorës (landmark 0) si referencë për shpejtësinë e dorës
            wrist = lmList[0]
            curr_time = time.time()
            
            hand_speed = 0
            if prev_hand_pos is not None:
                 # Distanca e lëvizjes në pixels
                dist = math.dist(prev_hand_pos, wrist)
                # Koha e kaluar
                dt = curr_time - prev_time
                if dt > 0:
                    # Speed në pixels/second, pastaj e normalizojmë për fuzzy (0-100)
                    # Supozojmë max speed rreth 1000 px/s për normalizim
                    px_per_sec = dist / dt
                    hand_speed = min(100, (px_per_sec / 1500) * 100) 
            
            prev_hand_pos = wrist
            prev_time = curr_time

            # -------------------------
            # 2. GESTURE: PINKY UP + SHAKE LEFT -> CHANGE COLOR
            # -------------------------
            # Logic: Only Pinky is UP, others DOWN.
            pinky_up = fingers[4] == 1
            others_down = (fingers[0] == 0 and fingers[1] == 0 and fingers[2] == 0 and fingers[3] == 0)
            
            if pinky_up and others_down:
                pinky_tip = lmList[20]
                # Check for sudden movement to the LEFT (Current X < Prev X - threshold)
                # Coordinates: 0 is left, W is right. Moving left means X decreases.
                if prev_pinky_x > 0:
                    diff_x = prev_pinky_x - pinky_tip[0]
                    # Lower threshold for faster/easier detection (was 30)
                    if diff_x > 15 and gesture_cooldown == 0:
                        # SHAKE DETECTED!
                        color_index = (color_index + 1) % len(colors)
                        current_color = colors[color_index]
                        gesture_cooldown = 12 # Reduced cooldown (was 20)
                        feedback_timer = 30 # Show message for 30 frames
                        
                prev_pinky_x = pinky_tip[0]
            else:
                prev_pinky_x = 0 # Reset if gesture broken
            
            if gesture_cooldown > 0:
                gesture_cooldown -= 1
                
            if feedback_timer > 0:
                cv2.putText(img, "COLOR CHANGED!", (200, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, current_color, 3)
                feedback_timer -= 1


            # -------------------------
            # 3. DEFUZZIFICATION PËR TRASHËSINË E VIJËS
            # -------------------------
            # Tani përdorim "madhësinë" e dorës në imazh (sa më afër kamerës, aq më e madhe dora)
            ys = [p[1] for p in lmList]
            hand_height = max(ys) - min(ys)  # diferenca mes y max dhe y min
            size_ratio = hand_height / h     # 0–1 (pjesë e lartësisë së ekranit)
            size_percent = max(0, min(100, size_ratio * 100))  # 0–100

            # Gjejmë vlerat e membership duke përdorur inference engine të ri (2 INPUTE)
            inputs = {
                'HandSize': size_percent,
                'HandSpeed': hand_speed
            }
            
            # Call the new inference method from defuzzification.py
            # This returns a list of fired rules with their outputs
            fuzzy_results = defuzz.inference(inputs)


            # Nëse nuk ka asnjë membership (nuk duhet të ndodhë), vendosim një default
            if not fuzzy_results:
                fuzzy_results = [{'set_name': 'Mesatar', 'membership_value': 1.0}]

            # Shndërrojmë rezultatin fuzzy në një vlerë të vetme (crisp)
            # Metoda zgjidhet nga variabla globale current_method (centroid, mom, lom)
            if current_method == "centroid":
                draw_intensity = defuzz.centroid(fuzzy_results)
                # CENTROID: diapazon i butë, vija më e hollë, ngjyrë jeshile
                min_thickness, max_thickness = 4, 16
                line_color = (0, 200, 0) # Debug color for Centroid
            elif current_method == "lom":
                draw_intensity = defuzz.lom(fuzzy_results)
                # LOM: diapazon shumë i trashë, ngjyrë blu
                min_thickness, max_thickness = 16, 64
                line_color = (255, 0, 0) # Debug color for LOM
            else:
                # default: MOM (Mean Of Maximum), që lidhet me grafikun Defuzzification_MOM.png
                draw_intensity = defuzz.mom(fuzzy_results)   # 0–100
                # MOM: mes Centroid dhe LOM, ngjyrë portokalli
                min_thickness, max_thickness = 5, 25 # Adjusted for better feel
                # line_color = (0, 165, 255) # Use current_color instead

            # Mappojmë intensitetin 0–100 në trashësinë e vijës sipas rangut të metodës
            line_thickness = int(min_thickness + (draw_intensity / 100) * (max_thickness - min_thickness))

            # Vizatojmë një vijë DEMO në cepin e majtë sipër për të treguar trashësinë aktuale e ngjyrën
            cv2.line(canvas, (20, 40), (200, 40), current_color, line_thickness)
            # Shkruajmë edhe tekstin e intensitetit në imazh, bashkë me metodën aktuale
            cv2.putText(img, f"Size: {size_percent:.0f}% Spd: {hand_speed:.0f} {current_color}",
                        (20, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.6, current_color, 2)

            close = distance(index_pos, middle_pos) < 40

            # DRAW WITH INDEX FINGER
            if index_up and not middle_up and fingers[3] == 0 and fingers[4] == 0:
                if not close:
                    x, y = index_pos
                    if draw_point is None:
                        draw_point = (x, y)
                    else:
                        # Përdorim trashësinë dhe ngjyrën e vijës nga defuzzification
                        cv2.line(canvas, draw_point, (x, y), current_color, line_thickness)
                        draw_point = (x, y)
            else:
                draw_point = None

            # ERASE WITH THUMB
            if thumb_up and not index_up and not middle_up:
                cv2.circle(canvas, (thumb_pos[0], thumb_pos[1]), eraser_size, (255, 255, 255), -1)
                cv2.circle(img, (thumb_pos[0], thumb_pos[1]), eraser_size, (0, 0, 255), 2)

            # FULL ERASE
            if all_up:
                canvas[:] = 255

            mpDraw.draw_landmarks(img, handLms, mpHands.HAND_CONNECTIONS)

        # MERGE CAMERA + CANVAS SAFELY
        mask = canvas < 255
        img[mask] = canvas[mask]

        cv2.imshow("Hand Drawing App", img)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        # Ndryshim metode defuzzification me tastierë për demonstrim
        elif key == ord('c'):
            current_method = "centroid"
        elif key == ord('m'):
            current_method = "mom"
        elif key == ord('l'):
            current_method = "lom"

except Exception as e:
    print(f"An error occurred: {e}")
    traceback.print_exc()
    print("Press Enter to close...")
    input()
finally:
    cap.release()
    cv2.destroyAllWindows()
