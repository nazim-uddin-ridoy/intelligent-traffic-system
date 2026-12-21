"""
Generates a realistic sample Dhaka traffic video clip for testing the AI Video Detector.
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import cv2
import numpy as np

SAMPLE_DIR = os.path.join(BASE_DIR, "data", "sample_videos")
os.makedirs(SAMPLE_DIR, exist_ok=True)

def generate_dhaka_sample_video(output_path: str = None, duration_sec: int = 5, fps: int = 25):
    if not output_path:
        output_path = os.path.join(SAMPLE_DIR, "dhaka_traffic_sample.mp4")

    real_src = os.path.join(SAMPLE_DIR, "real_highway_traffic.mp4")
    if not os.path.exists(real_src):
        real_src = os.path.join(SAMPLE_DIR, "real_car_detection.mp4")

    if os.path.exists(real_src):
        cap = cv2.VideoCapture(real_src)
        w, h = 854, 480
        total_frames = duration_sec * fps
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        writer = cv2.VideoWriter(output_path, fourcc, float(fps), (w, h))
        for _ in range(total_frames):
            ret, frame = cap.read()
            if not ret or frame is None: break
            frame = cv2.resize(frame, (w, h))
            writer.write(frame)
        writer.release()
        cap.release()
        return output_path

    width, height = 854, 480
    total_frames = duration_sec * fps
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    # Vehicles in scenario
    vehicles = [
        # 1. Car jumping stop line (Toyota Premio)
        {"type": "Car", "plate": "DHAKA METRO-GA 13-4567", "x": 220, "y": 60, "vy": 4.8, "w": 100, "h": 140, "color": (45, 120, 220), "helmet": True, "riders": 1, "speed": 46.0},
        # 2. Motorcycle with NO helmet (Bajaj Pulsar)
        {"type": "Motorcycle", "plate": "DHAKA METRO-HA 12-3456", "x": 380, "y": -40, "vy": 3.8, "w": 55, "h": 90, "color": (180, 80, 30), "helmet": False, "riders": 1, "speed": 38.0},
        # 3. Motorcycle with 3 riders (Yamaha FZS)
        {"type": "Motorcycle", "plate": "DHAKA METRO-LA 45-8912", "x": 520, "y": -140, "vy": 3.5, "w": 60, "h": 95, "color": (30, 160, 60), "helmet": True, "riders": 3, "speed": 34.0},
        # 4. Speeding Car (Toyota Noah)
        {"type": "Car", "plate": "CHATTA METRO-CHA 11-2233", "x": 660, "y": -220, "vy": 7.8, "w": 110, "h": 150, "color": (200, 40, 40), "helmet": True, "riders": 1, "speed": 78.5}
    ]

    print(f"[*] Generating sample Dhaka traffic video: {output_path} ({total_frames} frames)...")

    for f_idx in range(total_frames):
        # Road asphalt background
        frame = np.full((height, width, 3), 45, dtype=np.uint8)

        # Sidewalks & Curbs
        cv2.rectangle(frame, (0, 0), (140, height), (90, 95, 100), -1)
        cv2.rectangle(frame, (width - 140, 0), (width, height), (90, 95, 100), -1)
        cv2.line(frame, (140, 0), (140, height), (200, 200, 200), 3)
        cv2.line(frame, (width - 140, 0), (width - 140, height), (200, 200, 200), 3)

        # Dashed lane dividers
        lane_x1, lane_x2, lane_x3 = 330, 490, 630
        dash_offset = (f_idx * 4) % 40
        for y in range(-dash_offset, height, 40):
            cv2.line(frame, (lane_x1, y), (lane_x1, y + 20), (220, 220, 220), 2)
            cv2.line(frame, (lane_x2, y), (lane_x2, y + 20), (220, 220, 220), 2)
            cv2.line(frame, (lane_x3, y), (lane_x3, y + 20), (220, 220, 220), 2)

        # Stop Line
        stop_y = int(height * 0.72)
        cv2.line(frame, (140, stop_y), (width - 140, stop_y), (255, 255, 255), 4)

        # Zebra crossing
        for zx in range(160, width - 160, 45):
            cv2.rectangle(frame, (zx, stop_y + 8), (zx + 25, stop_y + 35), (200, 200, 200), -1)

        # Draw vehicles
        for v in vehicles:
            v["y"] += v["vy"]
            vx, vy, vw, vh = int(v["x"]), int(v["y"]), int(v["w"]), int(v["h"])

            if vy + vh > 0 and vy < height:
                cv2.rectangle(frame, (vx, vy), (vx + vw, vy + vh), v["color"], -1)
                cv2.rectangle(frame, (vx, vy), (vx + vw, vy + vh), (255, 255, 255), 1)

                if v["type"] == "Car":
                    cv2.rectangle(frame, (vx + 8, vy + 20), (vx + vw - 8, vy + 45), (180, 220, 240), -1)
                    cv2.rectangle(frame, (vx + 8, vy + 75), (vx + vw - 8, vy + 100), (180, 220, 240), -1)
                else: # Motorcycle
                    cv2.line(frame, (vx + 5, vy + 25), (vx + vw - 5, vy + 25), (10, 10, 10), 3)
                    rider_count = v.get("riders", 1)
                    has_helmet = v.get("helmet", True)
                    spacing = int(vh * 0.22)
                    for r in range(rider_count):
                        ry = vy + 15 + (r * spacing)
                        rx = vx + vw // 2
                        col = (40, 40, 200) if has_helmet else (150, 190, 220)
                        cv2.circle(frame, (rx, ry), 10, col, -1)
                        if not has_helmet:
                            cv2.circle(frame, (rx, ry - 3), 6, (20, 20, 20), -1)

                # License plate
                pw, ph = int(vw * 0.65), 14
                px = vx + (vw - pw) // 2
                py = vy + vh - 18
                cv2.rectangle(frame, (px, py), (px + pw, py + ph), (255, 255, 255), -1)
                cv2.rectangle(frame, (px, py), (px + pw, py + ph), (0, 100, 0), 1)
                cv2.putText(frame, v["plate"][-7:], (px + 2, py + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 0, 0), 1)

        writer.write(frame)

    writer.release()
    print(f"[*] Generated sample video successfully: {output_path} ({os.path.getsize(output_path)} bytes)")
    return output_path

if __name__ == "__main__":
    generate_dhaka_sample_video()
