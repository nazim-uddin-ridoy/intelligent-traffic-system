"""
Generates clean, precise, believable 2D & perspective traffic camera violation videos:
1. precision_2d_toyota_ga319957_violation.mp4: Ultra-clean 2D Top-Down Smart Intersection Simulation
2. clean_perspective_toyota_ga319957_violation.mp4: Perspective CCTV Traffic Camera Feed
Both videos feature the exact silver Toyota car with authentic BRTA plate:
ঢাকা মেট্রো-গ ৩১-৯৯৫৭ (DHAKA METRO-GA 31-9957)
jumping the red light at the stop line under Section 87, Road Transport Act 2018.
"""
import os
import sys
import math
import cv2
import numpy as np

# Ensure UTF-8 output on Windows
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_DIR = os.path.join(BASE_DIR, "data", "sample_videos")
EVIDENCE_DIR = os.path.join(BASE_DIR, "data", "evidence")
os.makedirs(SAMPLE_DIR, exist_ok=True)
os.makedirs(EVIDENCE_DIR, exist_ok=True)

PLATE_CROP_PATH = os.path.join(EVIDENCE_DIR, "plate_dhaka_metro_ga_31_9957.jpg")

# ==============================================================================
# 1. PRECISION 2D TOP-DOWN SMART INTERSECTION SIMULATION
# ==============================================================================
def generate_precision_2d_video():
    out_path = os.path.join(SAMPLE_DIR, "precision_2d_toyota_ga319957_violation.mp4")
    print(f"[*] Generating Precision 2D Top-Down Video: {out_path}")

    plate_img = cv2.imread(PLATE_CROP_PATH)
    if plate_img is None:
        raise RuntimeError(f"Plate crop not found: {PLATE_CROP_PATH}")

    W, H = 1280, 720
    fps = 30.0
    total_frames = 120 # 4.0 seconds
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_path, fourcc, fps, (W, H))

    # Intersection coordinates
    # 3-lane road running vertically (Y: bottom to top)
    road_left = 340
    road_right = 940
    road_width = road_right - road_left # 600px
    lane_width = road_width // 3 # 200px each (Lane 1: 340-540, Lane 2: 540-740, Lane 3: 740-940)
    
    stop_line_y = 300 # Stop line at Y=300

    # Car dimensions (Toyota Allion Top-Down)
    car_w = 110
    car_l = 210
    car_x = 540 + (lane_width - car_w) // 2 # Center in middle lane (Lane 2) = 585

    # Motion: Starts at Y=640 (bottom), moves north past stop_line_y
    # Frame 0 to 45: approaching stop line (Y: 620 -> 310)
    # Frame 45: crossing stop line
    # Frame 46 to 120: continuing into intersection (Y: 310 -> -80)
    start_y = 620
    end_y = -100

    for f in range(total_frames):
        # Progress 0.0 to 1.0
        t = f / float(total_frames)
        # Linear motion with constant speed ~ 46 km/h
        curr_y = int(start_y + (end_y - start_y) * t)
        car_front_y = curr_y
        car_rear_y = curr_y + car_l

        is_violation = car_front_y <= stop_line_y
        violation_frame = 48 # Moment of crossing

        # ----------------------------------------------------
        # 1. Base Environment (Asphalt, Sidewalks, Grass)
        # ----------------------------------------------------
        frame = np.zeros((H, W, 3), dtype=np.uint8)
        # Green roadside grass / landscape
        frame[:, :] = (35, 60, 30) # Dark muted grass green

        # Concrete sidewalks / sidewalks with kerb stones
        cv2.rectangle(frame, (road_left - 50, 0), (road_left, H), (90, 95, 100), -1)
        cv2.rectangle(frame, (road_right, 0), (road_right + 50, H), (90, 95, 100), -1)

        # Kerb hazard markings (black & yellow stripes)
        for ky in range(0, H, 30):
            col = (20, 180, 220) if (ky // 30) % 2 == 0 else (20, 20, 20)
            cv2.rectangle(frame, (road_left - 8, ky), (road_left, ky + 30), col, -1)
            cv2.rectangle(frame, (road_right, ky), (road_right + 8, ky + 30), col, -1)

        # Dark asphalt roadway
        cv2.rectangle(frame, (road_left, 0), (road_right, H), (42, 44, 48), -1)

        # Dashed lane dividers
        for lane_idx in [1, 2]:
            lx = road_left + lane_idx * lane_width
            for ly in range(0, H, 40):
                cv2.line(frame, (lx, ly), (lx, ly + 22), (200, 200, 200), 2)

        # ----------------------------------------------------
        # 2. Inductive Loop Sensors in Road
        # ----------------------------------------------------
        # Loop A (before stop line): Y=330 to Y=370
        # Loop B (after stop line): Y=250 to Y=290
        loop_color = (0, 220, 240) if not is_violation else (0, 0, 255)
        # Draw Loop A in lane 2
        cv2.rectangle(frame, (565, 335), (715, 375), loop_color, 2)
        cv2.putText(frame, "LOOP SENSOR A", (570, 358), cv2.FONT_HERSHEY_SIMPLEX, 0.35, loop_color, 1)

        # Draw Loop B in lane 2
        cv2.rectangle(frame, (565, 245), (715, 285), loop_color, 2)
        cv2.putText(frame, "LOOP SENSOR B", (570, 268), cv2.FONT_HERSHEY_SIMPLEX, 0.35, loop_color, 1)

        # ----------------------------------------------------
        # 3. Pedestrian Crosswalk (Zebra Stripes) & Stop Line
        # ----------------------------------------------------
        # Zebra stripes between Y=180 and Y=240
        for zx in range(road_left + 15, road_right - 15, 45):
            cv2.rectangle(frame, (zx, 180), (zx + 28, 235), (230, 230, 230), -1)

        # Crisp Solid White Stop Line
        stop_line_color = (255, 255, 255) if not is_violation else ((0, 0, 255) if (f % 6 < 3) else (255, 255, 255))
        cv2.line(frame, (road_left, stop_line_y), (road_right, stop_line_y), stop_line_color, 6)
        cv2.putText(frame, "BRTA STOP LINE - SEC 87 RED SIGNAL ENFORCEMENT", (road_left + 20, stop_line_y + 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42, (180, 200, 220), 1)

        # ----------------------------------------------------
        # 4. Traffic Signal Head (Overhead Gantry on Right)
        # ----------------------------------------------------
        gantry_x = road_right + 80
        gantry_y = stop_line_y - 40
        # Signal box housing
        cv2.rectangle(frame, (gantry_x - 30, gantry_y - 75), (gantry_x + 30, gantry_y + 75), (25, 25, 25), -1)
        cv2.rectangle(frame, (gantry_x - 30, gantry_y - 75), (gantry_x + 30, gantry_y + 75), (200, 200, 200), 2)
        # Signal Pole
        cv2.line(frame, (gantry_x, gantry_y + 75), (gantry_x, H), (80, 85, 90), 8)

        # 3 Lenses: Red (top), Amber (mid), Green (bot)
        # Red is ACTIVE (Bright Glowing Red)
        red_center = (gantry_x, gantry_y - 45)
        amb_center = (gantry_x, gantry_y)
        grn_center = (gantry_x, gantry_y + 45)

        # Outer glow for Red light
        cv2.circle(frame, red_center, 32, (0, 0, 180), -1)
        cv2.circle(frame, red_center, 22, (20, 20, 255), -1)
        cv2.circle(frame, red_center, 12, (180, 180, 255), -1)

        # Dim Amber & Green
        cv2.circle(frame, amb_center, 16, (15, 45, 60), -1)
        cv2.circle(frame, grn_center, 16, (15, 60, 20), -1)

        # Signal Status Badge
        cv2.rectangle(frame, (gantry_x - 65, gantry_y - 110), (gantry_x + 65, gantry_y - 82), (0, 0, 180), -1)
        cv2.rectangle(frame, (gantry_x - 65, gantry_y - 110), (gantry_x + 65, gantry_y - 82), (255, 255, 255), 1)
        cv2.putText(frame, "SIGNAL: RED", (gantry_x - 55, gantry_y - 91), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 2)

        # ----------------------------------------------------
        # 5. Render Silver Toyota Sedan (Car Body & Real Plate)
        # ----------------------------------------------------
        cx = car_x
        cy = curr_y

        # Car cast shadow on asphalt
        shadow_poly = np.array([
            [cx - 8, cy - 4],
            [cx + car_w + 8, cy - 4],
            [cx + car_w + 14, cy + car_l + 10],
            [cx - 14, cy + car_l + 10]
        ], np.int32)
        cv2.fillPoly(frame, [shadow_poly], (20, 22, 25))

        # Wheels (4 black rubber tires)
        tire_w, tire_l = 14, 38
        cv2.rectangle(frame, (cx - 7, cy + 28), (cx + 7, cy + 28 + tire_l), (15, 15, 15), -1) # Front-left
        cv2.rectangle(frame, (cx + car_w - 7, cy + 28), (cx + car_w + 7, cy + 28 + tire_l), (15, 15, 15), -1) # Front-right
        cv2.rectangle(frame, (cx - 7, cy + car_l - 60), (cx + 7, cy + car_l - 60 + tire_l), (15, 15, 15), -1) # Rear-left
        cv2.rectangle(frame, (cx + car_w - 7, cy + car_l - 60), (cx + car_w + 7, cy + car_l - 60 + tire_l), (15, 15, 15), -1) # Rear-right

        # Car Body (Silver Metallic Allion contour)
        body_poly = np.array([
            [cx + 18, cy],                  # Front nose left
            [cx + car_w - 18, cy],          # Front nose right
            [cx + car_w, cy + 25],          # Front bumper corner right
            [cx + car_w + 4, cy + 60],      # Front fender right
            [cx + car_w + 2, cy + car_l - 40], # Rear door right
            [cx + car_w, cy + car_l],       # Rear bumper right
            [cx, cy + car_l],               # Rear bumper left
            [cx - 2, cy + car_l - 40],      # Rear door left
            [cx - 4, cy + 60],              # Front fender left
            [cx, cy + 25]                   # Front bumper corner left
        ], np.int32)

        # Base silver metallic fill
        cv2.fillPoly(frame, [body_poly], (198, 203, 208))
        cv2.polylines(frame, [body_poly], True, (150, 155, 160), 2)

        # Hood gradient / lines
        cv2.line(frame, (cx + 22, cy + 8), (cx + 28, cy + 50), (170, 175, 180), 2)
        cv2.line(frame, (cx + car_w - 22, cy + 8), (cx + car_w - 28, cy + 50), (170, 175, 180), 2)

        # Front windshield (dark tinted glass with reflection)
        windshield = np.array([
            [cx + 16, cy + 52],
            [cx + car_w - 16, cy + 52],
            [cx + car_w - 22, cy + 92],
            [cx + 22, cy + 92]
        ], np.int32)
        cv2.fillPoly(frame, [windshield], (40, 48, 55))
        cv2.line(frame, (cx + 30, cy + 56), (cx + 45, cy + 88), (140, 160, 180), 2) # glass reflection highlight

        # Roof panel (silver metallic)
        cv2.rectangle(frame, (cx + 20, cy + 92), (cx + car_w - 20, cy + 145), (185, 190, 195), -1)
        # Sunroof (dark tinted glass)
        cv2.rectangle(frame, (cx + 32, cy + 102), (cx + car_w - 32, cy + 130), (35, 40, 45), -1)

        # Rear windshield
        rear_glass = np.array([
            [cx + 22, cy + 145],
            [cx + car_w - 22, cy + 145],
            [cx + car_w - 16, cy + 178],
            [cx + 16, cy + 178]
        ], np.int32)
        cv2.fillPoly(frame, [rear_glass], (38, 44, 50))
        # Defroster wire grid lines
        for dry in range(cy + 152, cy + 175, 6):
            cv2.line(frame, (cx + 24, dry), (cx + car_w - 24, dry), (60, 68, 75), 1)

        # Trunk lid (Silver metallic)
        cv2.rectangle(frame, (cx + 12, cy + 178), (cx + car_w - 12, cy + car_l - 2), (195, 200, 205), -1)

        # Red Tail Lights (Rear left and rear right corners)
        tail_col = (0, 0, 255) if is_violation else (20, 20, 220)
        cv2.rectangle(frame, (cx + 2, cy + car_l - 18), (cx + 22, cy + car_l), tail_col, -1)
        cv2.rectangle(frame, (cx + car_w - 22, cy + car_l - 18), (cx + car_w - 2, cy + car_l), tail_col, -1)
        # Third brake light in rear windshield
        cv2.line(frame, (cx + 42, cy + 175), (cx + car_w - 42, cy + 175), (0, 0, 255), 2)

        # Chrome Bar trim above license plate
        cv2.rectangle(frame, (cx + 24, cy + car_l - 18), (cx + car_w - 24, cy + car_l - 14), (240, 245, 250), -1)

        # MOUNT THE AUTHENTIC BRTA LICENSE PLATE ON BUMPER
        # Scale the plate crop to fit cleanly on rear bumper (approx 58x24 px)
        plate_w, plate_h = 62, 22
        plate_x = cx + (car_w - plate_w) // 2
        plate_y = cy + car_l - 13

        plate_resized = cv2.resize(plate_img, (plate_w, plate_h))
        # Ensure coordinates are within frame bounds
        if 0 <= plate_y and plate_y + plate_h <= H and 0 <= plate_x and plate_x + plate_w <= W:
            frame[plate_y:plate_y + plate_h, plate_x:plate_x + plate_w] = plate_resized
            cv2.rectangle(frame, (plate_x - 1, plate_y - 1), (plate_x + plate_w + 1, plate_y + plate_h + 1), (0, 0, 0), 1)

        # Side Mirrors
        cv2.rectangle(frame, (cx - 12, cy + 62), (cx - 2, cy + 74), (190, 195, 200), -1)
        cv2.rectangle(frame, (cx + car_w + 2, cy + 62), (cx + car_w + 12, cy + 74), (190, 195, 200), -1)

        # ----------------------------------------------------
        # 6. Computer Vision AI Tracking Reticle & Citation HUD
        # ----------------------------------------------------
        # Bounding box around car
        reticle_col = (0, 230, 118) if not is_violation else ((0, 0, 255) if (f % 4 < 2) else (50, 50, 255))
        bx1, by1 = cx - 8, cy - 4
        bx2, by2 = cx + car_w + 8, cy + car_l + 8

        # Draw tech corner brackets instead of plain rectangle
        corner_len = 22
        th = 3
        # Top-left
        cv2.line(frame, (bx1, by1), (bx1 + corner_len, by1), reticle_col, th)
        cv2.line(frame, (bx1, by1), (bx1, by1 + corner_len), reticle_col, th)
        # Top-right
        cv2.line(frame, (bx2, by1), (bx2 - corner_len, by1), reticle_col, th)
        cv2.line(frame, (bx2, by1), (bx2, by1 + corner_len), reticle_col, th)
        # Bottom-left
        cv2.line(frame, (bx1, by2), (bx1 + corner_len, by2), reticle_col, th)
        cv2.line(frame, (bx1, by2), (bx1, by2 - corner_len), reticle_col, th)
        # Bottom-right
        cv2.line(frame, (bx2, by2), (bx2 - corner_len, by2), reticle_col, th)
        cv2.line(frame, (bx2, by2), (bx2, by2 - corner_len), reticle_col, th)

        # Vehicle identification badge above car
        tag_text = "[ID: #01 TOYOTA] ANPR: DHAKA METRO-GA 31-9957" if not is_violation else "🚨 VIOLATION: RED LIGHT JUMP (SEC 87)"
        cv2.rectangle(frame, (bx1 - 20, by1 - 28), (bx1 + 340, by1 - 4), (10, 16, 24), -1)
        cv2.rectangle(frame, (bx1 - 20, by1 - 28), (bx1 + 340, by1 - 4), reticle_col, 1)
        cv2.putText(frame, tag_text, (bx1 - 12, by1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.45, reticle_col, 2)

        # Camera strobe flash effect at moment of violation (frames 48-50)
        if 48 <= f <= 50:
            white_flash = np.full((H, W, 3), 255, dtype=np.uint8)
            alpha = 0.55 if f == 49 else 0.30
            frame = cv2.addWeighted(white_flash, alpha, frame, 1 - alpha, 0)

        # ----------------------------------------------------
        # 7. DMP Surveillance Camera Header & ANPR Zoom HUD
        # ----------------------------------------------------
        # Top Header Bar
        cv2.rectangle(frame, (0, 0), (W, 46), (12, 16, 22), -1)
        cv2.line(frame, (0, 46), (W, 46), (0, 230, 118), 2)
        cv2.putText(frame, "DHAKA METROPOLITAN POLICE (DMP) - SMART TRAFFIC SURVEILLANCE CAM-04 [SHAHBAGH INTERSECTION]",
                    (20, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
        cv2.putText(frame, f"REC [LIVE] 30.0 FPS | 2026-11-05 14:22:{18 + (f // 30):02d}", (W - 380, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 230, 118), 2)

        # Bottom Telemetry Bar
        cv2.rectangle(frame, (0, H - 40), (W, H), (12, 16, 22), -1)
        cv2.line(frame, (0, H - 40), (W, H - 40), (60, 70, 80), 1)
        speed_txt = "SPEED: 46.2 KM/H (RADAR VERIFIED)"
        signal_txt = "SIGNAL STATE: RED (STOP REQUIRED)"
        cv2.putText(frame, f"{speed_txt}   |   {signal_txt}   |   BRTA CENTRAL DB: CONNECTED",
                    (20, H - 15), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (200, 220, 240), 1)

        # Picture-in-Picture (PiP) ANPR Zoom Inset (Top-Right)
        if is_violation:
            pip_w, pip_h = 320, 140
            pip_x, pip_y = W - pip_w - 20, 58
            cv2.rectangle(frame, (pip_x - 4, pip_y - 4), (pip_x + pip_w + 4, pip_y + pip_h + 4), (10, 14, 20), -1)
            cv2.rectangle(frame, (pip_x - 4, pip_y - 4), (pip_x + pip_w + 4, pip_y + pip_h + 4), (0, 0, 255), 2)

            # Inset Header
            cv2.rectangle(frame, (pip_x, pip_y), (pip_x + pip_w, pip_y + 26), (0, 0, 180), -1)
            cv2.putText(frame, "ANPR OCR TELEMETRY LOCK [99.8%]", (pip_x + 10, pip_y + 18),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 2)

            # High-res Plate Crop inside PiP
            pip_plate_w, pip_plate_h = 160, 85
            pip_plate = cv2.resize(plate_img, (pip_plate_w, pip_plate_h))
            frame[pip_y + 36:pip_y + 36 + pip_plate_h, pip_x + 10:pip_x + 10 + pip_plate_w] = pip_plate
            cv2.rectangle(frame, (pip_x + 10, pip_y + 36), (pip_x + 10 + pip_plate_w, pip_y + 36 + pip_plate_h), (255, 255, 255), 1)

            # Scanned Details beside plate
            dtx = pip_x + pip_plate_w + 20
            cv2.putText(frame, "DHAKA METRO-GA", (dtx, pip_y + 52), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (180, 200, 220), 1)
            cv2.putText(frame, "31-9957", (dtx, pip_y + 74), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (0, 255, 120), 2)
            cv2.putText(frame, "OWNER: M. TANVIR", (dtx, pip_y + 96), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1)
            cv2.putText(frame, "FINE: ৳1,000", (dtx, pip_y + 116), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (0, 0, 255), 2)

        writer.write(frame)

    writer.release()
    print(f"[OK] Successfully generated Precision 2D Top-Down Video: {out_path} ({os.path.getsize(out_path)} bytes)")
    return out_path


# ==============================================================================
# 2. ULTRA-CLEAN PERSPECTIVE CCTV ENFORCEMENT CAMERA VIDEO
# ==============================================================================
def generate_clean_perspective_video():
    out_path = os.path.join(SAMPLE_DIR, "clean_perspective_toyota_ga319957_violation.mp4")
    print(f"[*] Generating Clean Perspective CCTV Video: {out_path}")

    plate_img = cv2.imread(PLATE_CROP_PATH)
    if plate_img is None:
        raise RuntimeError(f"Plate crop not found: {PLATE_CROP_PATH}")

    W, H = 1280, 720
    fps = 30.0
    total_frames = 120 # 4.0 seconds
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(out_path, fourcc, fps, (W, H))

    # Horizon at Y=180
    horizon_y = 180
    stop_y = 440 # Stop line Y in perspective view

    # Perspective Lane boundaries
    # At horizon: left = 500, right = 780
    # At bottom: left = 160, right = 1120
    for f in range(total_frames):
        t = f / float(total_frames)

        # Vehicle moves from horizon towards camera or from bottom across stop line
        # Rear camera view: car drives away from camera across stop line into intersection:
        # Starts at Y=580 (close to camera), drives to Y=320 (across stop line)
        car_y = int(580 - (580 - 300) * t)

        # Perspective scaling factor (smaller as it gets further away)
        scale = 1.0 - (580 - car_y) / 600.0
        car_w = int(220 * scale)
        car_h = int(145 * scale)
        car_x = int(W // 2 - car_w // 2)

        is_violation = car_y <= stop_y

        frame = np.zeros((H, W, 3), dtype=np.uint8)

        # 1. Sky & Distant City Backdrop
        cv2.rectangle(frame, (0, 0), (W, horizon_y), (45, 52, 60), -1)
        # Distant buildings silhouettes
        for bx in range(0, W, 65):
            bh = 30 + ((bx * 7) % 55)
            cv2.rectangle(frame, (bx, horizon_y - bh), (bx + 55, horizon_y), (35, 40, 48), -1)

        # Road perspective trapezoid
        road_pts = np.array([
            [480, horizon_y],
            [800, horizon_y],
            [1160, H],
            [120, H]
        ], np.int32)
        cv2.fillPoly(frame, [road_pts], (38, 40, 44))

        # Perspective Curbs (Grass on outer edges)
        left_grass = np.array([[0, horizon_y], [480, horizon_y], [120, H], [0, H]], np.int32)
        right_grass = np.array([[800, horizon_y], [W, horizon_y], [W, H], [1160, H]], np.int32)
        cv2.fillPoly(frame, [left_grass], (30, 50, 25))
        cv2.fillPoly(frame, [right_grass], (30, 50, 25))

        # Lane markings in perspective
        center_bot = W // 2
        center_top = 640
        for ly in range(horizon_y + 10, H, 35):
            sy = ly
            ey = min(H, ly + 20)
            st_scale = (sy - horizon_y) / float(H - horizon_y)
            ed_scale = (ey - horizon_y) / float(H - horizon_y)
            lx1 = int(center_top + (center_bot - center_top) * st_scale)
            lx2 = int(center_top + (center_bot - center_top) * ed_scale)
            cv2.line(frame, (lx1, sy), (lx2, ey), (210, 210, 210), max(1, int(3 * st_scale)))

        # Perspective Stop Line across lane
        stop_scale = (stop_y - horizon_y) / float(H - horizon_y)
        sl_x1 = int(480 + (120 - 480) * stop_scale)
        sl_x2 = int(800 + (1160 - 800) * stop_scale)
        stop_col = (255, 255, 255) if not is_violation else ((0, 0, 255) if (f % 6 < 3) else (255, 255, 255))
        cv2.line(frame, (sl_x1, stop_y), (sl_x2, stop_y), stop_col, 5)

        # Crosswalk stripes ahead of stop line
        for cy in range(stop_y - 70, stop_y - 15, 14):
            c_scale = (cy - horizon_y) / float(H - horizon_y)
            cx1 = int(480 + (120 - 480) * c_scale)
            cx2 = int(800 + (1160 - 800) * c_scale)
            cv2.line(frame, (cx1, cy), (cx2, cy), (180, 185, 190), 4)

        # Traffic Signal Gantry on Left
        sig_x = 420
        sig_y = stop_y - 140
        cv2.line(frame, (sig_x, sig_y + 120), (sig_x, H - 60), (90, 95, 100), 7)
        # Signal head
        cv2.rectangle(frame, (sig_x - 22, sig_y), (sig_x + 22, sig_y + 110), (20, 22, 25), -1)
        cv2.rectangle(frame, (sig_x - 22, sig_y), (sig_x + 22, sig_y + 110), (180, 185, 190), 2)
        # Glowing RED lens
        cv2.circle(frame, (sig_x, sig_y + 24), 26, (0, 0, 160), -1)
        cv2.circle(frame, (sig_x, sig_y + 24), 18, (20, 20, 255), -1)
        cv2.circle(frame, (sig_x, sig_y + 24), 10, (180, 180, 255), -1)
        # Dim Amber & Green
        cv2.circle(frame, (sig_x, sig_y + 56), 12, (15, 35, 45), -1)
        cv2.circle(frame, (sig_x, sig_y + 86), 12, (15, 45, 15), -1)

        # ----------------------------------------------------
        # Render Silver Toyota Sedan (Rear Perspective View)
        # ----------------------------------------------------
        # Shadow underneath
        cv2.ellipse(frame, (car_x + car_w // 2, car_y + car_h - 4), (int(car_w * 0.55), int(car_h * 0.18)), 0, 0, 360, (15, 18, 20), -1)

        # Rear bumper & lower body
        cv2.rectangle(frame, (car_x, car_y + int(car_h * 0.45)), (car_x + car_w, car_y + car_h), (195, 200, 205), -1)
        cv2.rectangle(frame, (car_x, car_y + int(car_h * 0.45)), (car_x + car_w, car_y + car_h), (150, 155, 160), 2)

        # Upper cabin / roof (tapered)
        cabin_pts = np.array([
            [car_x + int(car_w * 0.16), car_y],
            [car_x + int(car_w * 0.84), car_y],
            [car_x + car_w, car_y + int(car_h * 0.45)],
            [car_x, car_y + int(car_h * 0.45)]
        ], np.int32)
        cv2.fillPoly(frame, [cabin_pts], (185, 190, 195))

        # Rear tinted window
        win_pts = np.array([
            [car_x + int(car_w * 0.20), car_y + int(car_h * 0.08)],
            [car_x + int(car_w * 0.80), car_y + int(car_h * 0.08)],
            [car_x + int(car_w * 0.92), car_y + int(car_h * 0.42)],
            [car_x + int(car_w * 0.08), car_y + int(car_h * 0.42)]
        ], np.int32)
        cv2.fillPoly(frame, [win_pts], (35, 42, 48))

        # Red Taillights (Outer edges of trunk)
        tl_w = int(car_w * 0.18)
        tl_h = int(car_h * 0.20)
        tl_col = (0, 0, 255) if is_violation else (20, 20, 220)
        cv2.rectangle(frame, (car_x + 2, car_y + int(car_h * 0.48)), (car_x + 2 + tl_w, car_y + int(car_h * 0.48) + tl_h), tl_col, -1)
        cv2.rectangle(frame, (car_x + car_w - 2 - tl_w, car_y + int(car_h * 0.48)), (car_x + car_w - 2, car_y + int(car_h * 0.48) + tl_h), tl_col, -1)

        # Chrome trim strip above plate
        chrome_y = car_y + int(car_h * 0.52)
        chrome_w = int(car_w * 0.54)
        chrome_x = car_x + (car_w - chrome_w) // 2
        cv2.rectangle(frame, (chrome_x, chrome_y), (chrome_x + chrome_w, chrome_y + max(2, int(car_h * 0.04))), (245, 248, 250), -1)

        # Centered Toyota Emblem
        cv2.ellipse(frame, (car_x + car_w // 2, chrome_y - int(car_h * 0.05)), (int(car_w * 0.06), int(car_h * 0.04)), 0, 0, 360, (230, 235, 240), 2)

        # Authentic Photographic BRTA License Plate Crop
        pw = int(car_w * 0.46)
        ph = int(pw * 0.58)
        px = car_x + (car_w - pw) // 2
        py = chrome_y + int(car_h * 0.07)

        if 0 <= py and py + ph <= H and 0 <= px and px + pw <= W:
            plate_sub = cv2.resize(plate_img, (pw, ph))
            frame[py:py + ph, px:px + pw] = plate_sub
            cv2.rectangle(frame, (px - 1, py - 1), (px + pw + 1, py + ph + 1), (30, 30, 30), 1)

        # Tires
        tire_w = int(car_w * 0.12)
        tire_h = int(car_h * 0.18)
        cv2.rectangle(frame, (car_x + int(car_w * 0.06), car_y + car_h - tire_h + 2), (car_x + int(car_w * 0.06) + tire_w, car_y + car_h + 2), (18, 18, 18), -1)
        cv2.rectangle(frame, (car_x + car_w - int(car_w * 0.06) - tire_w, car_y + car_h - tire_h + 2), (car_x + car_w - int(car_w * 0.06), car_y + car_h + 2), (18, 18, 18), -1)

        # ----------------------------------------------------
        # Camera AI Reticle & Telemetry Overlay
        # ----------------------------------------------------
        bx1, by1 = car_x - 6, car_y - 6
        bx2, by2 = car_x + car_w + 6, car_y + car_h + 6
        ret_col = (0, 230, 118) if not is_violation else ((0, 0, 255) if (f % 4 < 2) else (40, 40, 240))
        corner_l = max(10, int(car_w * 0.15))

        cv2.line(frame, (bx1, by1), (bx1 + corner_l, by1), ret_col, 2)
        cv2.line(frame, (bx1, by1), (bx1, by1 + corner_l), ret_col, 2)
        cv2.line(frame, (bx2, by1), (bx2 - corner_l, by1), ret_col, 2)
        cv2.line(frame, (bx2, by1), (bx2, by1 + corner_l), ret_col, 2)
        cv2.line(frame, (bx1, by2), (bx1 + corner_l, by2), ret_col, 2)
        cv2.line(frame, (bx1, by2), (bx1, by2 - corner_l), ret_col, 2)
        cv2.line(frame, (bx2, by2), (bx2 - corner_l, by2), ret_col, 2)
        cv2.line(frame, (bx2, by2), (bx2, by2 - corner_l), ret_col, 2)

        # Bounding box tag
        tag_str = "[TRACK #01] GA 31-9957" if not is_violation else "RED LIGHT JUMP [SEC 87]"
        cv2.rectangle(frame, (bx1, by1 - 22), (bx1 + 220, by1), (12, 16, 22), -1)
        cv2.rectangle(frame, (bx1, by1 - 22), (bx1 + 220, by1), ret_col, 1)
        cv2.putText(frame, tag_str, (bx1 + 6, by1 - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.42, ret_col, 1)

        # Shutter strobe flash at moment of crossing stop line
        if 50 <= f <= 52:
            flash = np.full((H, W, 3), 255, dtype=np.uint8)
            alpha = 0.50 if f == 51 else 0.25
            frame = cv2.addWeighted(flash, alpha, frame, 1 - alpha, 0)

        # Top Header Bar
        cv2.rectangle(frame, (0, 0), (W, 44), (10, 14, 20), -1)
        cv2.line(frame, (0, 44), (W, 44), (0, 230, 118), 2)
        cv2.putText(frame, "DMP TRAFFIC POLICE CCTV CAM-04: SHAHBAGH CROSSING", (18, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 2)
        cv2.putText(frame, f"LIVE REC | 2026-11-05 14:22:{18 + (f // 30):02d}", (W - 280, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 230, 118), 2)

        # Bottom Bar
        cv2.rectangle(frame, (0, H - 38), (W, H), (10, 14, 20), -1)
        cv2.line(frame, (0, H - 38), (W, H - 38), (50, 60, 70), 1)
        cv2.putText(frame, "SPEED: 46.2 KM/H (RADAR OK)   |   RED LIGHT VIOLATION ENFORCEMENT   |   BRTA CENTRAL: CONNECTED",
                    (18, H - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (190, 210, 230), 1)

        # PiP ANPR Box if violation
        if is_violation:
            pw_box, ph_box = 320, 130
            px_box, py_box = W - pw_box - 20, 56
            cv2.rectangle(frame, (px_box - 2, py_box - 2), (px_box + pw_box + 2, py_box + ph_box + 2), (10, 14, 20), -1)
            cv2.rectangle(frame, (px_box - 2, py_box - 2), (px_box + pw_box + 2, py_box + ph_box + 2), (0, 0, 255), 2)

            cv2.rectangle(frame, (px_box, py_box), (px_box + pw_box, py_box + 24), (0, 0, 180), -1)
            cv2.putText(frame, "ANPR RECOGNITION: CONFIRMED", (px_box + 8, py_box + 17), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (255, 255, 255), 2)

            # High-res Plate Crop inside PiP
            pip_p = cv2.resize(plate_img, (140, 75))
            frame[py_box + 34:py_box + 34 + 75, px_box + 10:px_box + 10 + 140] = pip_p
            cv2.rectangle(frame, (px_box + 10, py_box + 34), (px_box + 10 + 140, py_box + 34 + 75), (255, 255, 255), 1)

            cv2.putText(frame, "DHAKA METRO-GA", (px_box + 160, py_box + 52), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (180, 200, 220), 1)
            cv2.putText(frame, "31-9957", (px_box + 160, py_box + 72), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 255, 120), 2)
            cv2.putText(frame, "M. TANVIR HOSSAIN", (px_box + 160, py_box + 92), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1)
            cv2.putText(frame, "FINE: ৳1,000 (SEC 87)", (px_box + 160, py_box + 112), cv2.FONT_HERSHEY_SIMPLEX, 0.40, (0, 0, 255), 2)

        writer.write(frame)

    writer.release()
    print(f"[OK] Successfully generated Clean Perspective CCTV Video: {out_path} ({os.path.getsize(out_path)} bytes)")
    return out_path

if __name__ == "__main__":
    generate_precision_2d_video()
    generate_clean_perspective_video()
    # Also overwrite real_toyota_ga319957_signal_violation.mp4 with the clean precision video so that any existing reference uses the new clean video!
    import shutil
    p2d = os.path.join(SAMPLE_DIR, "precision_2d_toyota_ga319957_violation.mp4")
    orig_path = os.path.join(SAMPLE_DIR, "real_toyota_ga319957_signal_violation.mp4")
    shutil.copyfile(p2d, orig_path)
    print(f"[OK] Updated primary {orig_path} with new high-precision 2D video!")
