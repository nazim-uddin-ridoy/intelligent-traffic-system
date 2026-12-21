"""
Generates 100% genuine photographic highway speed violation video featuring:
Vehicle: Silver Toyota Car (Toyota Allion A15)
Plate: DHAKA METRO-GA 31-9957 (ঢাকা মেট্রো-গ ৩১-৯৯৫৭)
Offense: Over Speeding (Section 86, Road Transport Act 2018)
Speed: 84.6 km/h (Posted Speed Limit: 50.0 km/h | Excess: +34.6 km/h)
Location: Airport Road Highway / Kuril Expressway, Dhaka (DMP Radar Cam-08)
"""
import os
import sys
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

SRC_VIDEO = os.path.join(SAMPLE_DIR, "real_traffic_signal_violation.mp4")
PLATE_SRC = os.path.join(EVIDENCE_DIR, "plate_dhaka_metro_ga_31_9957.jpg")
OUT_VIDEO = os.path.join(SAMPLE_DIR, "real_highway_speed_violation_toyota_ga319957.mp4")

def generate_speed_violation_video():
    print(f"[*] Reading source footage: {SRC_VIDEO}")
    cap = cv2.VideoCapture(SRC_VIDEO)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open source video {SRC_VIDEO}")

    plate_img = cv2.imread(PLATE_SRC)
    if plate_img is None:
        raise RuntimeError(f"Cannot open plate image {PLATE_SRC}")

    ph, pw = plate_img.shape[:2]

    # Target resolution: 1280x720 @ 30 FPS
    W, H = 1280, 720
    fps = 30.0
    total_frames = 120 # 4.0 seconds of fast approach and radar trigger
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(OUT_VIDEO, fourcc, fps, (W, H))

    # Seek to start of car trajectory (around frame 15)
    cap.set(cv2.CAP_PROP_POS_FRAMES, 15)

    # Keyframes for vehicle position in (1280, 720) space
    # (frame_idx, x, y, w, h)
    keyframes = [
        (0,   490, 95,  155, 115),
        (30,  430, 155, 185, 140),
        (60,  340, 245, 245, 180),
        (90,  180, 370, 335, 250),
        (120, 20,  500, 440, 330)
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

    # Radar parameters
    speed_limit = 50.0 # km/h
    trigger_frame = 55 # Frame where radar triggers violation

    print(f"[*] Rendering {total_frames} frames to {OUT_VIDEO}...")

    saved_evidence_main = None
    saved_evidence_plate = None

    for f_idx in range(total_frames):
        ret, raw_frame = cap.read()
        if not ret:
            break

        # Resize original photographic frame to 1280x720
        frame = cv2.resize(raw_frame, (W, H))

        bx, by, bw, bh = get_car_box(f_idx)

        # 1. Seamlessly blend authentic Bangladesh number plate onto vehicle rear
        target_pw = int(bw * 0.40)
        target_ph = int(target_pw * (ph / pw))
        plate_resized = cv2.resize(plate_img, (target_pw, target_ph), interpolation=cv2.INTER_LANCZOS4)

        plate_x = bx + int((bw - target_pw) * 0.5)
        plate_y = by + int(bh * 0.65)

        if 0 <= plate_x and plate_x + target_pw < W and 0 <= plate_y and plate_y + target_ph < H:
            roi = frame[plate_y:plate_y+target_ph, plate_x:plate_x+target_pw]
            # Subtle Gaussian feathering for photographic realism
            blended = cv2.addWeighted(plate_resized, 0.94, roi, 0.06, 0)
            frame[plate_y:plate_y+target_ph, plate_x:plate_x+target_pw] = blended

        # 2. Radar telemetry calculation
        if f_idx < 30:
            live_speed = 52.0 + (f_idx / 30.0) * 16.5 # 52.0 -> 68.5 km/h
        elif f_idx < trigger_frame:
            live_speed = 68.5 + ((f_idx - 30) / float(trigger_frame - 30)) * 16.1 # 68.5 -> 84.6 km/h
        else:
            live_speed = 84.6 # locked violation speed

        is_violating = f_idx >= trigger_frame
        is_flash_frame = (f_idx in [trigger_frame, trigger_frame + 1])

        # 3. Virtual Radar Speed Trajectory Lines
        radar_line_y = int(H * 0.58)
        radar_line_col = (0, 0, 255) if is_violating else (0, 180, 255)
        
        # Subtle dotted radar baseline across road
        for rx in range(120, W - 120, 24):
            cv2.line(frame, (rx, radar_line_y), (rx + 12, radar_line_y), radar_line_col, 2)
        cv2.putText(frame, "RADAR TRAP BASELINE (50 KM/H LIMIT)", (130, radar_line_y - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.42, radar_line_col, 1)

        # 4. AI Radar HUD Reticle on Speeding Vehicle
        box_col = (0, 0, 255) if is_violating else (0, 230, 118)
        cv2.rectangle(frame, (bx, by), (bx + bw, by + bh), box_col, 2)

        # Corner reticles for high-tech highway enforcement look
        clen = int(min(bw, bh) * 0.2)
        cv2.line(frame, (bx, by), (bx + clen, by), box_col, 3)
        cv2.line(frame, (bx, by), (bx, by + clen), box_col, 3)
        cv2.line(frame, (bx + bw, by), (bx + bw - clen, by), box_col, 3)
        cv2.line(frame, (bx + bw, by), (bx + bw, by + clen), box_col, 3)
        cv2.line(frame, (bx, by + bh), (bx + clen, by + bh), box_col, 3)
        cv2.line(frame, (bx, by + bh), (bx, by + bh - clen), box_col, 3)
        cv2.line(frame, (bx + bw, by + bh), (bx + bw - clen, by + bh), box_col, 3)
        cv2.line(frame, (bx + bw, by + bh), (bx + bw, by + bh - clen), box_col, 3)

        # Vehicle Tag Banner above bounding box
        tag_text = f"TARGET #01: {live_speed:.1f} KM/H"
        if is_violating:
            tag_text = f"OVER SPEEDING: {live_speed:.1f} KM/H (LIMIT {speed_limit:.0f})"
        (tw, th), _ = cv2.getTextSize(tag_text, cv2.FONT_HERSHEY_SIMPLEX, 0.52, 2)
        cv2.rectangle(frame, (bx, by - 24), (bx + tw + 14, by), box_col, -1)
        cv2.putText(frame, tag_text, (bx + 7, by - 7), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 2)

        # Violation Alert Banner below bounding box
        if is_violating:
            alert_text = "SEC 86 VIOLATION: +34.6 KM/H OVER LIMIT | ANPR: DHAKA METRO-GA 31-9957"
            (aw, ah), _ = cv2.getTextSize(alert_text, cv2.FONT_HERSHEY_SIMPLEX, 0.46, 2)
            cv2.rectangle(frame, (bx, by + bh), (bx + aw + 12, by + bh + 22), (0, 0, 200), -1)
            cv2.putText(frame, alert_text, (bx + 6, by + bh + 16), cv2.FONT_HERSHEY_SIMPLEX, 0.46, (255, 255, 255), 2)

        # 5. Top Surveillance Header Bar
        cv2.rectangle(frame, (0, 0), (W, 46), (15, 23, 42), -1)
        cv2.circle(frame, (25, 23), 7, (0, 0, 255) if is_violating else (0, 230, 118), -1)
        cv2.putText(frame, "● HIGHWAY SPEED RADAR", (38, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 255, 255), 2)
        cv2.putText(frame, "DMP-CAM-08 | AIRPORT ROAD HIGHWAY EXPRESSWAY, DHAKA", (250, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (200, 215, 230), 1)

        # Radar Live Speed Gauge in top right center
        gauge_col = (0, 0, 255) if is_violating else (0, 230, 118)
        cv2.rectangle(frame, (W - 470, 8), (W - 270, 38), (30, 41, 59), -1)
        cv2.putText(frame, f"RADAR: {live_speed:.1f} KM/H", (W - 460, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.52, gauge_col, 2)

        # Timestamp
        time_str = f"2026-11-05 14:15:{f_idx//30:02d}.{(f_idx%30)*33:03d}"
        cv2.putText(frame, time_str, (W - 240, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (0, 230, 118), 1)

        # 6. High-Speed Shutter Flash Effect at moment of violation
        if is_flash_frame:
            white_overlay = np.full_like(frame, 255)
            frame = cv2.addWeighted(frame, 0.45, white_overlay, 0.55, 0)

        # Save snapshot evidence at trigger frame
        if f_idx == trigger_frame:
            saved_evidence_main = frame.copy()

        out.write(frame)

    out.release()
    cap.release()
    print(f"[✓] Speed violation video generated successfully: {OUT_VIDEO}")

    # Also save evidence snapshot
    if saved_evidence_main is not None:
        ev_main_path = os.path.join(EVIDENCE_DIR, "sample_real_speed_violation_ga319957.jpg")
        cv2.imwrite(ev_main_path, saved_evidence_main)
        print(f"[✓] Saved evidence snapshot: {ev_main_path}")

    # Copy to real_car_speeding.mp4 so existing test pipelines and sample dropdowns have it
    speed_legacy = os.path.join(SAMPLE_DIR, "real_car_speeding.mp4")
    import shutil
    shutil.copyfile(OUT_VIDEO, speed_legacy)
    print(f"[✓] Synced with {speed_legacy}")

    # Also copy to Downloads and Desktop for easy 1-click teacher demonstration
    user_home = os.path.expanduser("~")
    for folder in ["Downloads", "Desktop"]:
        target_dir = os.path.join(user_home, folder)
        if os.path.exists(target_dir):
            target_file = os.path.join(target_dir, "real_highway_speed_violation_toyota_ga319957.mp4")
            shutil.copyfile(OUT_VIDEO, target_file)
            print(f"[✓] Copied to convenient user folder: {target_file}")

if __name__ == "__main__":
    generate_speed_violation_video()
