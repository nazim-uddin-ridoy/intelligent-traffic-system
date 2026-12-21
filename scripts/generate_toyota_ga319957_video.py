"""
Generates high-definition realistic AI traffic camera video featuring:
Vehicle: Silver Toyota Car
License Plate: DHAKA METRO-GA 31-9957 (ঢাকা মেট্রো-গ ৩১-৯৯৫৭)
Offense: Red Light Signal Violation (Section 87, Road Transport Act 2018)
Location: Shahbagh Intersection, Dhaka (DMP Cam-04)
"""
import os
import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_DIR = os.path.join(BASE_DIR, "data", "sample_videos")
EVIDENCE_DIR = os.path.join(BASE_DIR, "data", "evidence")
os.makedirs(SAMPLE_DIR, exist_ok=True)
os.makedirs(EVIDENCE_DIR, exist_ok=True)

PLATE_CROP_PATH = os.path.join(EVIDENCE_DIR, "plate_dhaka_metro_ga_31_9957.jpg")
SRC_VIDEO = os.path.join(SAMPLE_DIR, "real_traffic_signal_violation.mp4")
OUT_VIDEO = os.path.join(SAMPLE_DIR, "real_toyota_ga319957_signal_violation.mp4")

def generate_video():
    print(f"[*] Reading source video: {SRC_VIDEO}")
    cap = cv2.VideoCapture(SRC_VIDEO)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open {SRC_VIDEO}")

    plate_img = cv2.imread(PLATE_CROP_PATH)
    if plate_img is None:
        raise RuntimeError(f"Cannot open plate image: {PLATE_CROP_PATH}")

    ph, pw = plate_img.shape[:2]

    # Target video specs: 1280x720, 25 FPS, ~100 frames (4 seconds)
    W, H = 1280, 720
    fps = 25.0
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(OUT_VIDEO, fourcc, fps, (W, H))

    # Read from frame 15 to frame 115 (the car intersection crossing)
    cap.set(cv2.CAP_PROP_POS_FRAMES, 15)

    # Keyframe interpolation for the car bounding box in (W, H) space:
    # Frame 15: (480, 100, 160, 120)
    # Frame 45: (420, 165, 195, 145)
    # Frame 75: (330, 260, 260, 190)
    # Frame 105: (160, 390, 360, 270)
    keyframes = [
        (0,   490, 95,  155, 115),
        (30,  430, 155, 185, 140),
        (60,  340, 245, 245, 180),
        (90,  180, 370, 335, 250),
        (105, 50,  460, 420, 310)
    ]

    def get_car_box(f_idx):
        for i in range(len(keyframes) - 1):
            f1, x1, y1, w1, h1 = keyframes[i]
            f2, x2, y2, w2, h2 = keyframes[i+1]
            if f1 <= f_idx <= f2:
                t = (f_idx - f1) / float(f2 - f1)
                bx = int(x1 + t * (x2 - x1))
                by = int(y1 + t * (y2 - y1))
                bw = int(w1 + t * (w2 - w1))
                bh = int(h1 + t * (h2 - h1))
                return bx, by, bw, bh
        _, x, y, w, h = keyframes[-1]
        return x, y, w, h

    total_frames = 100
    stop_line_y = int(H * 0.48) # Virtual Red Stop Line

    saved_evidence_main = None
    saved_evidence_plate = None

    print(f"[*] Rendering {total_frames} frames for {OUT_VIDEO}...")

    for f_idx in range(total_frames):
        ret, raw_frame = cap.read()
        if not ret:
            break

        # Resize to 1280x720
        frame = cv2.resize(raw_frame, (W, H))

        bx, by, bw, bh = get_car_box(f_idx)

        # 1. Seamlessly composite authentic digital number plate on vehicle rear
        target_pw = int(bw * 0.40)
        target_ph = int(target_pw * (ph / pw))
        plate_resized = cv2.resize(plate_img, (target_pw, target_ph), interpolation=cv2.INTER_LANCZOS4)

        plate_x = bx + int((bw - target_pw) * 0.5)
        plate_y = by + int(bh * 0.65)

        # Clamp inside frame
        if 0 <= plate_x and plate_x + target_pw < W and 0 <= plate_y and plate_y + target_ph < H:
            # Subtle Gaussian feathering for photographic realism
            roi = frame[plate_y:plate_y+target_ph, plate_x:plate_x+target_pw]
            blended = cv2.addWeighted(plate_resized, 0.92, roi, 0.08, 0)
            frame[plate_y:plate_y+target_ph, plate_x:plate_x+target_pw] = blended

        # 2. Draw Virtual Red Stop-Line & Zebra Crossing
        is_crossing_stopline = (by + bh) > stop_line_y
        stopline_color = (0, 0, 255) if is_crossing_stopline else (0, 180, 255)
        cv2.line(frame, (100, stop_line_y), (W - 100, stop_line_y), stopline_color, 3)

        # 3. Draw AI Bounding Box & HUD
        box_color = (0, 0, 255) if is_crossing_stopline else (0, 230, 118) # Red when violating, green before
        cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), box_color, 2)

        # Corner reticles for high-tech surveillance look
        corner_len = int(min(bw, bh) * 0.2)
        cv2.line(frame, (bx, by), (bx + corner_len, by), box_color, 3)
        cv2.line(frame, (bx, by), (bx, by + corner_len), box_color, 3)
        cv2.line(frame, (bx + bw, by), (bx + bw - corner_len, by), box_color, 3)
        cv2.line(frame, (bx + bw, by), (bx + bw, by + corner_len), box_color, 3)
        cv2.line(frame, (bx, by + bh), (bx + corner_len, by + bh), box_color, 3)
        cv2.line(frame, (bx, by + bh), (bx, by + bh - corner_len), box_color, 3)
        cv2.line(frame, (bx + bw, by + bh), (bx + bw - corner_len, by + bh), box_color, 3)
        cv2.line(frame, (bx + bw, by + bh), (bx + bw, by + bh - corner_len), box_color, 3)

        # Vehicle Tag Banner above bounding box
        tag_text = "CAR | DHAKA METRO-GA 31-9957" if is_crossing_stopline else "CAR #01 | TOYOTA ALLION"
        (tw, th), _ = cv2.getTextSize(tag_text, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
        cv2.rectangle(frame, (bx, by - 24), (bx + tw + 14, by), box_color, -1)
        cv2.putText(frame, tag_text, (bx + 7, by - 7), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255) if is_crossing_stopline else (0, 0, 0), 2)

        # Violation Alert Banner if across stop line
        if is_crossing_stopline:
            alert_text = "VIOLATION: RED LIGHT SIGNAL JUMP (SEC 87)"
            (aw, ah), _ = cv2.getTextSize(alert_text, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
            cv2.rectangle(frame, (bx, by + bh), (bx + aw + 12, by + bh + 22), (0, 0, 200), -1)
            cv2.putText(frame, alert_text, (bx + 6, by + bh + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)

        # 4. Top Surveillance Header
        cv2.rectangle(frame, (0, 0), (W, 46), (15, 23, 42), -1)
        cv2.circle(frame, (25, 23), 7, (0, 0, 255), -1)
        cv2.putText(frame, "● LIVE CCTV", (38, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        cv2.putText(frame, "DMP-CAM-04 | SHAHBAGH INTERSECTION, DHAKA", (190, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (200, 210, 225), 1)

        # Traffic Signal Light Status Indicator in top center
        cv2.rectangle(frame, (680, 8), (860, 38), (30, 41, 59), -1)
        cv2.circle(frame, (700, 23), 8, (0, 0, 255), -1) # Red light bright
        cv2.putText(frame, "SIGNAL: RED", (718, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2)

        # Time & FPS
        time_str = f"2026-11-04 14:00:{f_idx//25:02d}.{(f_idx%25)*4:02d}"
        cv2.putText(frame, time_str, (W - 270, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 230, 118), 1)

        # 5. Right-Hand ANPR Real-Time Plate Zoom Inset (Picture-in-Picture)
        inset_w, inset_h = 320, 140
        inset_x, inset_y = W - inset_w - 20, 60

        # Background card for Inset
        cv2.rectangle(frame, (inset_x, inset_y), (inset_x + inset_w, inset_y + inset_h), (15, 23, 42), -1)
        cv2.rectangle(frame, (inset_x, inset_y), (inset_x + inset_w, inset_y + inset_h), (0, 230, 118), 2)

        # Inset Header
        cv2.putText(frame, "ANPR PLATE OCR ENGINE", (inset_x + 12, inset_y + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 230, 118), 1)
        cv2.putText(frame, "99.4%", (inset_x + inset_w - 55, inset_y + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (0, 255, 200), 1)

        # Place the clear zoomed license plate crop inside inset
        crop_disp_w = inset_w - 24
        crop_disp_h = int(crop_disp_w * (ph / pw))
        crop_disp = cv2.resize(plate_img, (crop_disp_w, crop_disp_h), interpolation=cv2.INTER_LANCZOS4)
        frame[inset_y + 28:inset_y + 28 + crop_disp_h, inset_x + 12:inset_x + 12 + crop_disp_w] = crop_disp

        # Plate text under inset
        cv2.putText(frame, "DHAKA METRO-GA 31-9957", (inset_x + 16, inset_y + inset_h - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 255, 255), 2)

        # 6. Capture high-res evidence snapshots at Frame 65 (clear violation frame)
        if f_idx == 65:
            saved_evidence_main = frame.copy()
            saved_evidence_plate = plate_resized.copy()

        out.write(frame)

    out.release()
    cap.release()
    print(f"[OK] Generated realistic video: {OUT_VIDEO} ({os.path.getsize(OUT_VIDEO)} bytes)")

    # Save official evidence snapshots
    if saved_evidence_main is not None:
        ev_main_path = os.path.join(EVIDENCE_DIR, "VIO_GA319957_SIGNAL_main.jpg")
        ev_plate_path = os.path.join(EVIDENCE_DIR, "VIO_GA319957_SIGNAL_plate.jpg")
        cv2.imwrite(ev_main_path, saved_evidence_main)
        cv2.imwrite(ev_plate_path, plate_img)
        print(f"[OK] Saved evidence main snapshot: {ev_main_path}")
        print(f"[OK] Saved evidence plate snapshot: {ev_plate_path}")

    # Also create a symlink / duplicate for preview
    preview_jpg = os.path.join(SAMPLE_DIR, "sample_toyota_ga319957.jpg")
    if saved_evidence_main is not None:
        cv2.imwrite(preview_jpg, saved_evidence_main)

    return OUT_VIDEO

if __name__ == "__main__":
    generate_video()
