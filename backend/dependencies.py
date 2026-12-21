"""
Shared application service instances (Database, BRTA, Challan PDF, Vision Engine, Video Processor).
"""
from backend.config import ensure_runtime_dirs
from core.detector import VehicleDetector
from core.video_processor import VideoProcessor
from core.violation_engine import ViolationEngine
from database.db_service import DatabaseService
from services.brta_service import BRTAService
from services.challan_generator import ChallanGenerator
from services.video_detector_service import VideoDetectorService

ensure_runtime_dirs()

db = DatabaseService()
brta = BRTAService(db)
challan_gen = ChallanGenerator()
detector = VehicleDetector()
violation_engine = ViolationEngine(db, brta, challan_gen)
video_processor = VideoProcessor(detector, violation_engine)
video_detector_service = VideoDetectorService(db, brta, challan_gen)


def seed_starter_violations_if_empty() -> None:
    """Auto-seed starter violations on clean cloud deployment when violations table is empty."""
    try:
        if db.get_dashboard_stats().get("total_violations", 0) == 0:
            from scripts.generate_assets import seed_sample_traffic_violations
            seed_sample_traffic_violations()
    except Exception as exc:
        print(f"[WARN] Starter violation auto-seed skipped: {exc}")
