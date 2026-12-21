"""System Architecture, Cloud Database Inspector, and AI Model Evaluation Console routes."""
import json
import os
import sys
from typing import Optional

import cv2
import fastapi
from fastapi import APIRouter
from fastapi.routing import APIRoute

from backend.config import BASE_DIR, DATASET_DIR, MODELS_DIR
from backend.dependencies import db

router = APIRouter(prefix="/api/system", tags=["System & Model Lab"])


def _collect_api_routes(items):
    collected = []
    seen = set()
    for route in items:
        if hasattr(route, "original_router") and hasattr(route.original_router, "routes"):
            for sub in _collect_api_routes(route.original_router.routes):
                key = (tuple(sub["methods"]), sub["path"])
                if key not in seen:
                    seen.add(key)
                    collected.append(sub)
        elif isinstance(route, APIRoute) and route.path.startswith("/api"):
            methods = sorted(m for m in (route.methods or []) if m not in ("HEAD", "OPTIONS"))
            key = (tuple(methods), route.path)
            if key not in seen:
                seen.add(key)
                collected.append({
                    "path": route.path,
                    "methods": methods,
                    "name": route.name,
                    "summary": (route.summary or (route.description or "")).strip().split("\n")[0][:120],
                })
    return collected


@router.get("/architecture")
async def get_system_architecture():
    """Expose live FastAPI backend routes, runtime versions, database engine, and storage telemetry."""
    from backend.main import app as target_app

    routes = _collect_api_routes(target_app.routes)
    routes.sort(key=lambda r: r["path"])

    db_size_kb = (
        round(os.path.getsize(db.db_path) / 1024.0, 1)
        if (db.is_sqlite and os.path.exists(db.db_path))
        else 0.0
    )
    model_path = os.path.join(MODELS_DIR, "yolov5n.onnx")
    model_mb = round(os.path.getsize(model_path) / (1024.0 * 1024.0), 2) if os.path.exists(model_path) else 0.0

    return {
        "service": "Bangladesh Intelligent Traffic Violation & E-Challan Platform",
        "version": target_app.version,
        "runtime": {
            "python": sys.version.split()[0],
            "fastapi": fastapi.__version__,
            "opencv": cv2.__version__,
            "database_engine": "SQLite 3" if db.is_sqlite else "PostgreSQL (Supabase)",
            "uvicorn_host": "0.0.0.0",
        },
        "storage": {
            "database_file": "data/traffic_system.db" if db.is_sqlite else "Supabase Cloud PostgreSQL",
            "database_size_kb": db_size_kb,
            "model_file": "models/yolov5n.onnx",
            "model_size_mb": model_mb,
            "dataset_dir": "dataset/traffic_bd",
        },
        "swagger_url": "/docs",
        "openapi_url": "/openapi.json",
        "total_api_endpoints": len(routes),
        "endpoints": routes,
    }


@router.get("/database-inspector")
async def inspect_sqlite_database(table: Optional[str] = None, limit: int = 12):
    """Engine-agnostic live DB inspector (works with Supabase PostgreSQL and SQLite)."""
    return db.inspect_tables(table=table, limit=limit)


@router.get("/model-lab")
async def get_model_lab_data():
    """Return YOLOv5n ONNX architecture, BD dataset metadata, YAML config, and evaluation metrics."""
    metrics_path = os.path.join(MODELS_DIR, "evaluation_metrics.json")
    if not os.path.exists(metrics_path):
        from scripts.build_dataset_and_eval import main as run_dataset_eval
        run_dataset_eval()

    with open(metrics_path, "r", encoding="utf-8") as mf:
        metrics = json.load(mf)

    yaml_path = os.path.join(DATASET_DIR, "traffic_bd", "data.yaml")
    data_yaml = ""
    if os.path.exists(yaml_path):
        with open(yaml_path, "r", encoding="utf-8") as yf:
            data_yaml = yf.read()

    train_script_path = os.path.join(BASE_DIR, "scripts", "train_yolo_model.py")
    train_script = ""
    if os.path.exists(train_script_path):
        with open(train_script_path, "r", encoding="utf-8") as tf:
            train_script = tf.read()

    return {"metrics": metrics, "data_yaml": data_yaml, "train_script": train_script}


@router.post("/model-lab/evaluate")
async def trigger_model_evaluation():
    """Re-run OpenCV DNN YOLOv5n validation across dataset/traffic_bd/images/val."""
    from scripts.build_dataset_and_eval import main as run_dataset_eval
    run_dataset_eval()
    return await get_model_lab_data()
