"""Reproducible YOLOv5 Fine-Tuning & ONNX Export Pipeline for BD Traffic AI.

This script defines the full PyTorch / Ultralytics training, validation, and ONNX
export workflow targeting `dataset/traffic_bd/data.yaml` so the exported weights
match `models/yolov5n.onnx` consumed by `core/detector.py` via OpenCV DNN.

Usage (in a PyTorch GPU/CPU training environment):
    python scripts/train_yolo_model.py --epochs 50 --batch 16 --imgsz 640
"""

import argparse
import os
import subprocess
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_DATA_YAML = os.path.join(BASE_DIR, "dataset", "traffic_bd", "data.yaml")
DEFAULT_MODEL_OUT = os.path.join(BASE_DIR, "models", "yolov5n.onnx")


def parse_args():
    parser = argparse.ArgumentParser(
        description="Fine-tune YOLOv5n on Bangladesh Traffic Dataset and export ONNX."
    )
    parser.add_argument("--data", default=DEFAULT_DATA_YAML, help="Path to data.yaml")
    parser.add_argument("--weights", default="yolov5n.pt", help="Pretrained backbone")
    parser.add_argument("--epochs", type=int, default=50, help="Training epochs")
    parser.add_argument("--batch", type=int, default=16, help="Mini-batch size")
    parser.add_argument("--imgsz", type=int, default=640, help="Square input size")
    parser.add_argument("--device", default="0", help="CUDA device or 'cpu'")
    parser.add_argument(
        "--export-only",
        action="store_true",
        help="Skip training and re-run ONNX validation benchmark only.",
    )
    return parser.parse_args()


def train_with_ultralytics(args):
    """Run Ultralytics YOLOv5 training + validation + ONNX export."""
    try:
        from ultralytics import YOLO
    except ImportError:
        print(
            "[INFO] PyTorch/Ultralytics is not installed in this lightweight runtime.\n"
            "Running local OpenCV DNN ONNX validation instead (`scripts/build_dataset_and_eval.py`)."
        )
        subprocess.run(
            [sys.executable, os.path.join(BASE_DIR, "scripts", "build_dataset_and_eval.py")],
            check=True,
        )
        return

    model = YOLO(args.weights)
    results = model.train(
        data=args.data,
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=args.device,
        project=os.path.join(BASE_DIR, "runs", "train"),
        name="bd_traffic_yolov5n",
        patience=15,
        hsv_h=0.015,
        hsv_s=0.7,
        hsv_v=0.4,
        mosaic=1.0,
    )
    metrics = model.val(data=args.data, imgsz=args.imgsz)
    print("Validation mAP50:", metrics.box.map50)

    onnx_file = model.export(format="onnx", imgsz=args.imgsz, simplify=True, opset=12)
    if onnx_file and os.path.exists(onnx_file):
        os.replace(onnx_file, DEFAULT_MODEL_OUT)
        print(f"Exported production ONNX weights to {DEFAULT_MODEL_OUT}")
    return results


def main():
    args = parse_args()
    if args.export_only:
        subprocess.run(
            [sys.executable, os.path.join(BASE_DIR, "scripts", "build_dataset_and_eval.py")],
            check=True,
        )
        return
    train_with_ultralytics(args)


if __name__ == "__main__":
    main()
