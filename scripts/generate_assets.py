"""
Generates initial demonstration assets, sample evidence snapshots, and seeds initial BRTA challans for Bangladesh.
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import cv2
import numpy as np
from datetime import datetime, timedelta

from database.db_service import DatabaseService
from services.brta_service import BRTAService
from services.challan_generator import ChallanGenerator

EVIDENCE_DIR = os.path.join(BASE_DIR, "data", "evidence")
CHALLANS_DIR = os.path.join(BASE_DIR, "data", "challans")

def create_synthetic_evidence_images(vio_id: str, plate: str, vio_type: str, color=(30, 80, 200)):
    """Creates realistic annotated evidence from real video camera frames with detected vehicles, Bangladesh plate crop, and face crop."""
    os.makedirs(EVIDENCE_DIR, exist_ok=True)
    
    # Special real photographic asset bypass for featured defense vehicles GA 31-9957 & LA 55-2877:
    if "31-9957" in plate or "GA 31" in plate or "55-2877" in plate or "LA 55" in plate:
        is_bike_55 = ("55-2877" in plate or "LA 55" in plate)
        if is_bike_55:
            if vio_type == "Triple Riding":
                ev_main_orig = os.path.join(EVIDENCE_DIR, "sample_real_bike_triple_la552877.jpg")
            else:
                ev_main_orig = os.path.join(EVIDENCE_DIR, "sample_real_bike_nohelmet_la552877.jpg")
            ev_plate_orig = os.path.join(EVIDENCE_DIR, "plate_dhaka_metro_la_55_2877.jpg")
            driver_portrait = os.path.join(BASE_DIR, "frontend", "assets", "licenses", "driver_dk0552877m.jpg")
        else:
            if vio_type == "Over Speeding":
                ev_main_orig = os.path.join(EVIDENCE_DIR, "sample_real_speed_violation_ga319957.jpg")
                if not os.path.exists(ev_main_orig):
                    ev_main_orig = os.path.join(EVIDENCE_DIR, "sample_speeding.jpg")
            else:
                ev_main_orig = os.path.join(EVIDENCE_DIR, "VIO_GA319957_SIGNAL_main.jpg")
            ev_plate_orig = os.path.join(EVIDENCE_DIR, "plate_dhaka_metro_ga_31_9957.jpg")
            driver_portrait = os.path.join(BASE_DIR, "frontend", "assets", "licenses", "driver_dk0319957l.jpg")

        main_path = os.path.join(EVIDENCE_DIR, f"{vio_id}_main.jpg")
        plate_path = os.path.join(EVIDENCE_DIR, f"{vio_id}_plate.jpg")
        face_path = os.path.join(EVIDENCE_DIR, f"{vio_id}_face.jpg")

        if os.path.exists(ev_main_orig):
            import shutil
            shutil.copyfile(ev_main_orig, main_path)
        if os.path.exists(ev_plate_orig):
            import shutil
            shutil.copyfile(ev_plate_orig, plate_path)
        if os.path.exists(driver_portrait):
            port = cv2.imread(driver_portrait)
            if port is not None:
                cv2.imwrite(face_path, cv2.resize(port, (120, 120)))
        if os.path.exists(main_path) and os.path.exists(plate_path) and os.path.exists(face_path):
            return main_path, plate_path, face_path

    # Category video mappings with guaranteed detected vehicle frame numbers and bounding boxes
    video_configs = {
        "Signal Jumping": {
            "video": "real_traffic_signal_violation.mp4",
            "frame_no": 60,
            "bbox": (596, 233, 259, 196),
            "sample_name": "sample_signal_jumping.jpg",
            "badge": "DMP CITATION: SIGNAL JUMPING (RED LIGHT)"
        },
        "No Helmet": {
            "video": "real_helmet_detection_stream.mp4",
            "frame_no": 60,
            "bbox": (415, 638, 252, 354),
            "sample_name": "sample_no_helmet.jpg",
            "badge": "DMP 2-WHEELER: NO PROTECTIVE HELMET"
        },
        "Triple Riding": {
            "video": "real_helmet_detection_stream.mp4",
            "frame_no": 10,
            "bbox": (619, 635, 326, 436),
            "sample_name": "sample_triple_riding.jpg",
            "badge": "DMP 2-WHEELER: TRIPLE RIDING OFFENSE"
        },
        "Over Speeding": {
            "video": "real_car_tracking_highway.mp4",
            "frame_no": 150,
            "bbox": (724, 242, 150, 175),
            "sample_name": "sample_speeding.jpg",
            "badge": "DMP RADAR TRAP: OVER-SPEEDING (>60 KM/H)"
        }
    }

    # Strict vehicle classification check: No Helmet & Triple Riding MUST belong to motorcycle
    if vio_type in ["No Helmet", "Triple Riding"] and ("GA 13" in plate or "CHA 11" in plate):
        plate = "DHAKA METRO-HA 12-3456" if vio_type == "No Helmet" else "DHAKA METRO-LA 45-8912"

    cfg = video_configs.get(vio_type, video_configs["Signal Jumping"])
    vpath = os.path.join(BASE_DIR, "data", "sample_videos", cfg["video"])
    frame = None

    if os.path.exists(vpath):
        cap = cv2.VideoCapture(vpath)
        cap.set(cv2.CAP_PROP_POS_FRAMES, cfg["frame_no"])
        ret, read_frame = cap.read()
        cap.release()
        if ret and read_frame is not None:
            frame = read_frame.copy()
            # Also save clean unannotated sample frame for preview
            sample_save_path = os.path.join(BASE_DIR, "data", "sample_videos", cfg["sample_name"])
            cv2.imwrite(sample_save_path, frame)

    if frame is None:
        # Fallback to existing sample image if video read fails
        sample_cand = os.path.join(BASE_DIR, "data", "sample_videos", cfg["sample_name"])
        if os.path.exists(sample_cand):
            frame = cv2.imread(sample_cand)

    if frame is not None:
        h, w = frame.shape[:2]
        vx, vy, vw, vh = cfg["bbox"]
        
        # Scale bbox if video frame dimensions differ
        if w != 1920 and cfg["video"] in ["real_traffic_signal_violation.mp4", "real_helmet_detection_stream.mp4"]:
            sx, sy = w / 1920.0, h / 1080.0
            vx, vy, vw, vh = int(vx * sx), int(vy * sy), int(vw * sx), int(vh * sy)
        elif w != 1280 and cfg["video"] == "real_car_tracking_highway.mp4":
            sx, sy = w / 1280.0, h / 720.0
            vx, vy, vw, vh = int(vx * sx), int(vy * sy), int(vw * sx), int(vh * sy)

        # Draw crisp bounding box around the real vehicle
        cv2.rectangle(frame, (vx, vy), (vx + vw, vy + vh), (0, 0, 255), 3)
        
        # DMP Violation Banner on real frame
        badge_title = cfg["badge"]
        (bw, bh), _ = cv2.getTextSize(badge_title, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
        cv2.rectangle(frame, (vx, max(0, vy - 34)), (vx + bw + 16, max(34, vy)), (15, 24, 20), -1)
        cv2.putText(frame, badge_title, (vx + 8, max(24, vy - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2)
        
        # Vehicle Bumper Bangladesh BRTA Plate
        pw, ph = int(vw * 0.65), max(22, int(vh * 0.12))
        px = vx + (vw - pw) // 2
        py = min(h - ph - 4, vy + vh - ph - 6)
        cv2.rectangle(frame, (px, py), (px + pw, py + ph), (0, 110, 0), -1)
        cv2.rectangle(frame, (px, py), (px + pw, py + ph), (255, 255, 255), 1)
        cv2.putText(frame, plate[-10:], (px + 6, py + ph - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 2)
    else:
        frame = np.full((480, 640, 3), 50, dtype=np.uint8)
        vx, vy, vw, vh = 240, 220, 160, 190
        cv2.rectangle(frame, (vx, vy), (vx + vw, vy + vh), color, -1)
        cv2.rectangle(frame, (vx - 10, vy - 10), (vx + vw + 10, vy + vh + 10), (0, 0, 255), 3)
        cv2.putText(frame, f"DMP VIOLATION: {vio_type.upper()}", (vx - 10, vy - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (0, 0, 255), 2)

    main_path = os.path.join(EVIDENCE_DIR, f"{vio_id}_main.jpg")
    cv2.imwrite(main_path, frame)

    # 2. Bangladesh Green/White Plate crop (Standard Retro-Reflective BRTA format)
    plate_img = np.full((90, 280, 3), 255, dtype=np.uint8)
    cv2.rectangle(plate_img, (4, 4), (275, 85), (0, 115, 0), -1)
    cv2.rectangle(plate_img, (4, 4), (275, 85), (255, 255, 255), 2)
    # Header: DHAKA METRO
    cv2.putText(plate_img, plate[:11], (22, 34), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 2)
    # Number: GA 13-4567
    cv2.putText(plate_img, plate[11:].strip(), (22, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.85, (255, 255, 255), 2)
    
    plate_path = os.path.join(EVIDENCE_DIR, f"{vio_id}_plate.jpg")
    cv2.imwrite(plate_path, plate_img)

    # 3. Face crop
    face_img = np.full((120, 120, 3), 70, dtype=np.uint8)
    cv2.circle(face_img, (60, 50), 28, (160, 190, 220), -1)
    cv2.ellipse(face_img, (60, 115), (42, 28), 0, 0, 360, (40, 80, 120), -1)
    if "Helmet" not in vio_type:
        cv2.circle(face_img, (60, 44), 27, (30, 30, 180), -1)
    else:
        cv2.circle(face_img, (60, 35), 20, (15, 15, 15), -1)
    face_path = os.path.join(EVIDENCE_DIR, f"{vio_id}_face.jpg")
    cv2.imwrite(face_path, face_img)

    return main_path, plate_path, face_path

def seed_sample_traffic_violations():
    db = DatabaseService()
    brta = BRTAService(db)
    challan_gen = ChallanGenerator()

    sample_scenarios = [
        {
            "id": "VIO-DMP-2026-0001",
            "type": "Signal Jumping",
            "plate": "DHAKA METRO-GA 13-4567",
            "location": "Shahbagh Intersection, Dhaka (DMP Cam-04)",
            "speed": 46.2,
            "fine": 1000.0,
            "section": "Section 87, Road Transport Act 2018 (Red Light Signal Violation)",
            "hours_ago": 2,
            "status": "CHALLAN_ISSUED",
            "color": (45, 120, 220)
        },
        {
            "id": "VIO-DMP-2026-0002",
            "type": "No Helmet",
            "plate": "DHAKA METRO-HA 12-3456",
            "location": "Bijoy Sarani Circle, Tejgaon, Dhaka",
            "speed": 38.0,
            "fine": 1000.0,
            "section": "Section 92(1), Road Transport Act 2018 (Riding Two-Wheeler Without Helmet)",
            "hours_ago": 4,
            "status": "CHALLAN_ISSUED",
            "color": (180, 80, 30)
        },
        {
            "id": "VIO-DMP-2026-0003",
            "type": "Triple Riding",
            "plate": "DHAKA METRO-LA 45-8912",
            "location": "Farmgate Crossing, Kazi Nazrul Islam Avenue",
            "speed": 32.5,
            "fine": 2000.0,
            "section": "Section 88, Road Transport Act 2018 (Carrying More Than One Pillion Rider)",
            "hours_ago": 7,
            "status": "CHALLAN_ISSUED",
            "color": (30, 160, 60)
        },
        {
            "id": "VIO-DMP-2026-0004",
            "type": "Over Speeding",
            "plate": "CHATTA METRO-CHA 11-2233",
            "location": "Mohakhali Flyover North Ramp (Cam-02)",
            "speed": 82.4,
            "fine": 2000.0,
            "section": "Section 86, Road Transport Act 2018 (Speed 82.4 km/h Exceeding Limit 50 km/h)",
            "hours_ago": 11,
            "status": "CHALLAN_ISSUED",
            "color": (200, 40, 40)
        }
    ]

    print("[*] Generating Bangladesh BRTA demonstration assets and official PDF e-challans...")
    for s in sample_scenarios:
        main_p, plate_p, face_p = create_synthetic_evidence_images(s["id"], s["plate"], s["type"], s["color"])
        ts = (datetime.now() - timedelta(hours=s["hours_ago"])).strftime("%Y-%m-%d %H:%M:%S")

        veh = brta.get_or_register_vehicle(s["plate"])
        
        vio_data = {
            "violation_id": s["id"],
            "violation_type": s["type"],
            "vehicle_number": s["plate"],
            "timestamp": ts,
            "location": s["location"],
            "speed": s["speed"],
            "speed_limit": 50.0,
            "evidence_image": main_p,
            "plate_crop": plate_p,
            "face_crop": face_p,
            "status": s["status"],
            "fine_amount": s["fine"],
            "section_violated": s["section"],
            "video_timestamp_sec": 0.0,
            "source_video": "DMP_CCTV_CAM04"
        }
        db.record_violation(vio_data)

        challan_no = f"DMP-2026-{s['id'][-4:]}"
        due_date = (datetime.now() + timedelta(days=15)).strftime("%Y-%m-%d")
        challan_data = {
            "challan_number": challan_no,
            "violation_id": s["id"],
            "vehicle_number": s["plate"],
            "owner_name": veh.get("owner_name", "Citizen of Bangladesh"),
            "fine_amount": s["fine"],
            "issue_date": ts,
            "due_date": due_date,
            "payment_status": "PENDING"
        }
        pdf_path = challan_gen.generate_pdf(challan_data, vio_data, veh)
        challan_data["pdf_path"] = pdf_path
        db.create_challan(challan_data)
        print(f"  + Generated BRTA Challan: {challan_no} for {s['plate']} ({s['type']}) - BDT {s['fine']}")

    print("[*] Bangladesh assets and challans generated successfully.")

if __name__ == "__main__":
    seed_sample_traffic_violations()
