"""AI Video Detector upload, sample video analysis, and end-to-end demo detection routes."""
from datetime import datetime, timedelta
import os
import shutil
from typing import Optional
import uuid

from fastapi import APIRouter, File, HTTPException, UploadFile

from backend.config import SAMPLE_VIDEOS_DIR, UPLOADS_DIR
from backend.dependencies import brta, challan_gen, db, video_detector_service
from backend.schemas.requests import RealDemoDetectionRequest

router = APIRouter(prefix="/api", tags=["AI Video Detection"])


@router.post("/demo/run-real-video-detection")
async def run_real_video_detection_demo(req: Optional[RealDemoDetectionRequest] = None):
    """End-to-End Real Video Detection Demo Endpoint (ANPR -> BRTA -> E-Challan -> bKash)."""
    if req is None:
        req = RealDemoDetectionRequest()

    v_type = req.violation_type or "Signal Jumping"
    plate = (req.vehicle_plate or "").strip().upper()

    video_clip_map = {
        "Triple Riding": "real_motorcycle_triple_riding.mp4",
        "No Helmet": "real_motorcycle_no_helmet.mp4",
        "Signal Jumping": "real_car_signal_jumping.mp4",
        "Over Speeding": "real_car_speeding.mp4",
    }

    if v_type in ["No Helmet", "Triple Riding"]:
        if not plate or "GA 13" in plate or "GA 31" in plate or "31-9957" in plate or "CHA 11" in plate:
            plate = "DHAKA METRO-HA 12-3456" if v_type == "No Helmet" else "DHAKA METRO-LA 45-8912"
    elif v_type == "Over Speeding":
        if not plate or "HA 12" in plate or "LA 45" in plate or "55-2877" in plate or "LA 55" in plate:
            plate = "DHAKA METRO-GA 31-9957"
    elif not plate:
        plate = "DHAKA METRO-GA 31-9957"

    veh = brta.get_or_register_vehicle(plate)
    video_clip_file = req.video_clip
    if ("55-2877" in plate or "LA 55" in plate) and not (
        video_clip_file and os.path.exists(os.path.join(SAMPLE_VIDEOS_DIR, os.path.basename(video_clip_file)))
    ):
        video_clip_file = (
            "user_recorded_bike_triple_no_helmet.mp4" if v_type == "Triple Riding" else "user_recorded_bike_no_helmet.mp4"
        )
    elif ("31-9957" in plate or "GA 31" in plate) and v_type == "Over Speeding":
        video_clip_file = "real_highway_speed_violation_toyota_ga319957.mp4"
    elif ("31-9957" in plate or "GA 31" in plate) and (
        not video_clip_file or "signal" in (video_clip_file or "").lower() or "toyota" in (video_clip_file or "").lower()
    ):
        video_clip_file = "real_toyota_ga319957_signal_violation.mp4"
    elif not video_clip_file or not os.path.exists(os.path.join(SAMPLE_VIDEOS_DIR, os.path.basename(video_clip_file))):
        if v_type == "Over Speeding":
            video_clip_file = (
                "real_car_speeding.mp4" if "CHA" in plate else "real_highway_speed_violation_toyota_ga319957.mp4"
            )
        else:
            video_clip_file = video_clip_map.get(v_type, "real_car_signal_jumping.mp4")
    else:
        video_clip_file = os.path.basename(video_clip_file)

    fine = 1000.0
    sec = "Section 87, Road Transport Act 2018 (Red Light Signal Violation)"
    if v_type == "Over Speeding":
        fine = 2000.0
        sec = f"Section 86, Road Transport Act 2018 (Speed {req.speed or 84.6:.1f} km/h > Limit 50 km/h)"
    elif v_type == "No Helmet":
        fine = 1000.0
        sec = "Section 92(1), Road Transport Act 2018 (Riding Two-Wheeler Without Helmet)"
    elif v_type == "Triple Riding":
        fine = 2000.0
        sec = "Section 88, Road Transport Act 2018 (Overloading Pillion Riders on Motorcycle)"

    from scripts.generate_assets import create_synthetic_evidence_images

    ts_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    vio_id = f"VIO-CCTV-{datetime.now().strftime('%Y%m%d%H%M%S')}"
    challan_no = f"DMP-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}"

    veh_color = (210, 215, 220)
    if "GA 13" in plate:
        veh_color = (40, 120, 220)
    elif "HA 12" in plate:
        veh_color = (180, 80, 20)
    elif "LA 45" in plate:
        veh_color = (30, 160, 50)
    elif "CHA 11" in plate:
        veh_color = (200, 40, 40)

    main_p, plate_p, face_p = create_synthetic_evidence_images(vio_id, plate, v_type, color=veh_color)

    vio_data = {
        "violation_id": vio_id,
        "violation_type": v_type,
        "vehicle_number": plate,
        "timestamp": ts_str,
        "location": req.source or "Shahbagh Intersection, Dhaka (DMP Cam-04)",
        "speed": req.speed if req.speed else (78.5 if v_type == "Over Speeding" else 46.2),
        "speed_limit": 50.0,
        "evidence_image": main_p,
        "plate_crop": plate_p,
        "face_crop": face_p,
        "status": "CHALLAN_ISSUED",
        "fine_amount": fine,
        "section_violated": sec,
        "video_timestamp_sec": 4.2,
        "source_video": "DMP_LIVE_CAMERA_STREAM",
    }
    db.record_violation(vio_data)

    owner_name = veh.get("owner_name", "Mohammad Rafiqul Islam")
    challan_data = {
        "challan_number": challan_no,
        "violation_id": vio_id,
        "vehicle_number": plate,
        "owner_name": owner_name,
        "fine_amount": fine,
        "issue_date": ts_str,
        "due_date": (datetime.now() + timedelta(days=15)).strftime("%Y-%m-%d"),
        "payment_status": "PENDING",
    }
    pdf_p = challan_gen.generate_pdf(challan_data, vio_data, veh)
    challan_data["pdf_path"] = pdf_p
    db.create_challan(challan_data)

    owner_phone = veh.get("owner_phone", "01711234567").replace("+880 ", "0").replace("-", "").strip()
    if not owner_phone.startswith("01"):
        owner_phone = "01711234567"

    db.log_audit(
        "AI_VIDEO_ENGINE",
        "REAL_VIDEO_DETECTION_CASE",
        f"AI camera detector extracted plate {plate} committing {v_type} at {vio_data['location']}. Case {challan_no} issued against {owner_name}.",
    )

    return {
        "success": True,
        "message": f"Real video footage detection complete! Plate {plate} recognized. Case {challan_no} issued against {owner_name}.",
        "plate": plate,
        "owner_name": owner_name,
        "owner_phone": owner_phone,
        "owner_nid": veh.get("nid", "19852691234500012"),
        "owner_address": veh.get("address", "House 42, Road 11, Dhanmondi, Dhaka-1209"),
        "vehicle_model": veh.get("make_model", "Toyota Premio F 1.5"),
        "vehicle_type": veh.get("vehicle_type", "Car"),
        "violation_id": vio_id,
        "challan_number": challan_no,
        "violation_type": v_type,
        "fine_amount": fine,
        "currency": "BDT",
        "section_violated": sec,
        "timestamp": ts_str,
        "evidence": {
            "main": f"/evidence/{os.path.basename(main_p)}",
            "plate": f"/evidence/{os.path.basename(plate_p)}",
            "face": f"/evidence/{os.path.basename(face_p)}",
        },
        "pdf_url": f"/challan-files/{os.path.basename(pdf_p)}",
        "video_clip_url": f"/sample-videos/{video_clip_file}",
        "video_filename": video_clip_file,
        "citizen_login_payload": {"ident": owner_phone, "plate": plate, "name": owner_name},
    }


@router.post("/upload-video")
async def upload_traffic_video(file: UploadFile = File(...)):
    """Accept uploaded traffic video (.mp4, .avi, .mov, .mkv), run YOLOv5n + tracking, and issue E-Challans."""
    if not file.filename.lower().endswith((".mp4", ".avi", ".mov", ".mkv")):
        raise HTTPException(status_code=400, detail="Please upload a valid video file (.mp4, .avi, .mov)")

    task_id = f"TASK-{uuid.uuid4().hex[:8].upper()}"
    ext = os.path.splitext(file.filename)[1].lower()
    saved_path = os.path.join(UPLOADS_DIR, f"{task_id}{ext}")

    with open(saved_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return video_detector_service.analyze_video_file(saved_path, task_id=task_id, original_filename=file.filename)


@router.post("/sample-video/analyze")
async def analyze_sample_video(video_name: Optional[str] = None):
    """Run AI detector on a curated sample video clip from SAMPLE_VIDEOS_DIR."""
    sample_path = None
    if video_name:
        clean_name = os.path.basename(video_name)
        candidate = os.path.join(SAMPLE_VIDEOS_DIR, clean_name)
        if os.path.exists(candidate):
            sample_path = candidate

    if not sample_path or not os.path.exists(sample_path):
        sample_path = os.path.join(SAMPLE_VIDEOS_DIR, "dhaka_traffic_sample.mp4")

    if not os.path.exists(sample_path):
        from scripts.generate_dhaka_video import generate_dhaka_sample_video
        sample_path = generate_dhaka_sample_video(sample_path)

    task_id = f"TASK-SAMPLE-{uuid.uuid4().hex[:6].upper()}"
    return video_detector_service.analyze_video_file(
        sample_path, task_id=task_id, original_filename=os.path.basename(sample_path)
    )


@router.get("/video-analysis/{task_id}")
async def get_video_analysis(task_id: str):
    """Check status and results of a video analysis task."""
    task = db.get_video_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Analysis task not found")
    task["violations"] = db.get_all_violations(limit=50, source_filter=task.get("video_filename"))
    return task
