"""Dashboard telemetry, traffic light controller, and live CCTV MJPEG stream routes."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from backend.dependencies import db, detector, video_processor, violation_engine
from backend.schemas.requests import LightControlRequest

router = APIRouter(prefix="/api", tags=["Dashboard & CCTV"])


@router.get("/health")
async def health_check():
    """Health check endpoint for Azure / cloud hosting readiness probes."""
    return {
        "status": "ok",
        "service": "bangladesh-traffic-ai",
        "version": "3.0.0",
        "database": "SQLite 3" if db.is_sqlite else "PostgreSQL (Supabase)",
    }


@router.get("/stats")
async def get_dashboard_stats():
    """Retrieve overview metrics, violation distribution, and recent audit logs."""
    stats = db.get_dashboard_stats()
    stats["camera_status"] = {
        "cam_id": "DMP-CCTV-SHAHBAGH-04",
        "location": "Shahbagh Intersection, Dhaka",
        "fps": video_processor.fps,
        "traffic_light": violation_engine.traffic_light_state,
        "auto_cycle": violation_engine.auto_cycle_lights,
        "active_tracks": len(detector.tracked_vehicles),
        "speed_limit": violation_engine.speed_limit,
        "authority": "Dhaka Metropolitan Police & BRTA",
    }
    return stats


@router.post("/traffic-light")
async def control_traffic_light(req: LightControlRequest):
    """Manually change or automate DMP traffic signal."""
    state = req.state.upper()
    if state not in ["RED", "YELLOW", "GREEN"]:
        raise HTTPException(status_code=400, detail="State must be RED, YELLOW, or GREEN")

    violation_engine.set_traffic_light(state)
    violation_engine.auto_cycle_lights = req.auto_cycle or False
    db.log_audit(
        "DMP_OFFICER",
        "TRAFFIC_LIGHT_MANUAL",
        f"Traffic signal changed to {state} (Auto-cycle: {violation_engine.auto_cycle_lights})",
    )
    return {"status": "success", "traffic_light": state, "auto_cycle": violation_engine.auto_cycle_lights}


@router.post("/reset-simulation")
async def reset_stream():
    """Resets simulated vehicles to start of route."""
    video_processor.reset_simulation()
    return {"status": "Simulation reset"}


@router.get("/stream")
async def video_stream():
    """Real-time multipart MJPEG video stream with Bangladesh DMP computer vision annotations."""
    return StreamingResponse(
        video_processor.get_stream_generator(),
        media_type="multipart/x-mixed-replace; boundary=frame",
    )
