"""
FastAPI Backend Application Entrypoint for Bangladesh Intelligent Traffic Enforcement System.
Wires modular route controllers, CORS policy (Vercel + localhost), static mounts, and startup seed.
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.config import (
    CHALLANS_DIR,
    DATASET_DIR,
    EVIDENCE_DIR,
    FRONTEND_DIR,
    PROCESSED_DIR,
    SAMPLE_VIDEOS_DIR,
    ensure_runtime_dirs,
    get_cors_origins,
)
from backend.dependencies import brta, challan_gen, db, detector, seed_starter_violations_if_empty, video_detector_service, video_processor, violation_engine
from backend.routes import auth, brta as brta_routes, dashboard, system, video_ai, violations, web

# Re-export route callables & schemas so existing test suites import seamlessly
from backend.routes.auth import admin_login, citizen_login, logout
from backend.routes.brta import get_brta_license, get_dl_connectivity, list_brta_licenses, lookup_brta_vehicle
from backend.routes.dashboard import control_traffic_light, get_dashboard_stats, health_check
from backend.routes.system import get_model_lab_data, get_system_architecture, inspect_sqlite_database
from backend.routes.video_ai import analyze_sample_video, get_video_analysis, run_real_video_detection_demo
from backend.routes.violations import (
    dispute_challan_endpoint,
    download_challan_pdf,
    list_violations,
    pay_challan_endpoint,
    search_challans,
    trigger_violation_scenario,
)
from backend.routes.web import serve_dashboard
from backend.schemas.requests import (
    AdminLoginRequest,
    CitizenLoginRequest,
    DisputeRequest,
    LightControlRequest,
    PaymentRequest,
    RealDemoDetectionRequest,
    TriggerViolationRequest,
)

ensure_runtime_dirs()
seed_starter_violations_if_empty()

app = FastAPI(
    title="Bangladesh Intelligent Traffic Violation Detection API",
    description="DMP & BRTA automated traffic monitoring, ANPR, video upload AI detector, and e-challan system",
    version="3.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_cors_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Static & Media Asset Directories
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
app.mount("/evidence", StaticFiles(directory=EVIDENCE_DIR), name="evidence")
app.mount("/challan-files", StaticFiles(directory=CHALLANS_DIR), name="challan-files")
app.mount("/processed-videos", StaticFiles(directory=PROCESSED_DIR), name="processed-videos")
app.mount("/sample-videos", StaticFiles(directory=SAMPLE_VIDEOS_DIR), name="sample-videos")
app.mount("/dataset", StaticFiles(directory=DATASET_DIR), name="dataset")

# Register Modular Route Controllers
app.include_router(web.router)
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(violations.router)
app.include_router(brta_routes.router)
app.include_router(video_ai.router)
app.include_router(system.router)


if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8000))
    print(f"[*] Starting Bangladesh Intelligent Traffic System on http://0.0.0.0:{port}")
    uvicorn.run("backend.main:app", host="0.0.0.0", port=port, reload=False)
