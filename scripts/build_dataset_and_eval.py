"""Build a curated Bangladesh Traffic YOLO Dataset and compute real ONNX evaluation metrics.

Extracts real video frames across Dhaka/Bangladesh traffic scenarios (motorcycles,
cars, highway streams, signal violations, and rider close-ups), runs OpenCV DNN
YOLOv5n inference to produce standardized YOLO `.txt` label files and annotated
validation previews, writes `dataset/traffic_bd/data.yaml`, and measures genuine
CPU inference latency, detection coverage, confidence, and class distributions
into `models/evaluation_metrics.json`.
"""

import json
import os
import sys
import time
from collections import Counter
from datetime import datetime, timezone

import cv2
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

DATASET_DIR = os.path.join(BASE_DIR, "dataset", "traffic_bd")
MODEL_PATH = os.path.join(BASE_DIR, "models", "yolov5n.onnx")
METRICS_OUT = os.path.join(BASE_DIR, "models", "evaluation_metrics.json")
SAMPLE_VIDEOS_DIR = os.path.join(BASE_DIR, "data", "sample_videos")

# Remap COCO class IDs from yolov5n.onnx into our 5-class Bangladesh traffic schema
COCO_TO_BD_CLASS = {
    2: (0, "car"),
    3: (1, "motorcycle"),
    5: (2, "bus"),
    7: (3, "truck"),
    0: (4, "person"),
}

CLASS_COLORS = {
    0: (56, 189, 248),   # car - cyan
    1: (251, 146, 60),   # motorcycle - amber
    2: (168, 85, 247),   # bus - purple
    3: (244, 63, 94),    # truck - rose
    4: (52, 211, 153),   # person - emerald
}

CURATED_SOURCES = [
    ("user_recorded_bike_triple_no_helmet.mp4", [0.15, 0.35, 0.55, 0.75, 0.90]),
    ("user_recorded_bike_no_helmet.mp4", [0.15, 0.40, 0.65, 0.85]),
    ("real_car_tracking_highway.mp4", [0.12, 0.32, 0.52, 0.72, 0.88]),
    ("real_traffic_signal_violation.mp4", [0.10, 0.30, 0.55, 0.80]),
    ("real_motorcycle_triple_riding.mp4", [0.15, 0.38, 0.62, 0.85]),
    ("real_urban_multilane_traffic.mp4", [0.15, 0.40, 0.65, 0.85]),
    ("real_person_bike_car.mp4", [0.15, 0.40, 0.65, 0.85]),
    ("raw_real_car_speeding_toyota_ga319957.mp4", [0.18, 0.45, 0.70, 0.88]),
]


def ensure_dirs():
    for sub in (
        "images/train",
        "images/val",
        "labels/train",
        "labels/val",
        "val_predictions",
    ):
        os.makedirs(os.path.join(DATASET_DIR, sub), exist_ok=True)


def run_onnx_inference(net, frame, conf_thresh=0.25, nms_thresh=0.45):
    """Run 640x640 YOLOv5n forward pass via OpenCV DNN and return mapped boxes."""
    h, w = frame.shape[:2]
    max_dim = max(h, w)
    padded = np.zeros((max_dim, max_dim, 3), dtype=np.uint8)
    padded[:h, :w] = frame

    blob = cv2.dnn.blobFromImage(
        padded, 1.0 / 255.0, (640, 640), swapRB=True, crop=False
    )
    net.setInput(blob)

    t0 = time.perf_counter()
    outputs = net.forward()
    elapsed_ms = (time.perf_counter() - t0) * 1000.0

    rows = outputs[0]
    scale = max_dim / 640.0

    raw_boxes = []
    confs = []
    cls_ids = []

    for row in rows:
        obj_conf = float(row[4])
        if obj_conf < conf_thresh:
            continue
        scores = row[5:]
        coco_id = int(np.argmax(scores))
        if coco_id not in COCO_TO_BD_CLASS:
            continue
        score = obj_conf * float(scores[coco_id])
        if score < conf_thresh:
            continue

        cx, cy, bw, bh = row[:4]
        x1 = max(0, int((cx - bw / 2.0) * scale))
        y1 = max(0, int((cy - bh / 2.0) * scale))
        bw_px = min(w - x1, int(bw * scale))
        bh_px = min(h - y1, int(bh * scale))
        if bw_px < 12 or bh_px < 12:
            continue

        raw_boxes.append([x1, y1, bw_px, bh_px])
        confs.append(score)
        cls_ids.append(coco_id)

    detections = []
    if raw_boxes:
        indices = cv2.dnn.NMSBoxes(raw_boxes, confs, conf_thresh, nms_thresh)
        if len(indices) > 0:
            for idx in indices.flatten():
                x, y, bw_px, bh_px = raw_boxes[idx]
                bd_id, bd_name = COCO_TO_BD_CLASS[cls_ids[idx]]
                detections.append(
                    {
                        "class_id": bd_id,
                        "class_name": bd_name,
                        "confidence": round(float(confs[idx]), 4),
                        "bbox_xywh_px": [x, y, bw_px, bh_px],
                    }
                )

    return detections, elapsed_ms


def to_yolo_line(det, img_w, img_h):
    x, y, bw, bh = det["bbox_xywh_px"]
    cx = min(1.0, max(0.0, (x + bw / 2.0) / img_w))
    cy = min(1.0, max(0.0, (y + bh / 2.0) / img_h))
    nw = min(1.0, max(0.001, bw / img_w))
    nh = min(1.0, max(0.001, bh / img_h))
    return f"{det['class_id']} {cx:.6f} {cy:.6f} {nw:.6f} {nh:.6f}"


def draw_annotated_preview(frame, detections):
    canvas = frame.copy()
    for det in detections:
        x, y, bw, bh = det["bbox_xywh_px"]
        cid = det["class_id"]
        color = CLASS_COLORS.get(cid, (56, 189, 248))
        cv2.rectangle(canvas, (x, y), (x + bw, y + bh), color, 2)
        label = f"{det['class_name']} {det['confidence']*100:.0f}%"
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
        ty = max(th + 6, y)
        cv2.rectangle(canvas, (x, ty - th - 6), (x + tw + 8, ty), color, -1)
        cv2.putText(
            canvas,
            label,
            (x + 4, ty - 4),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (15, 23, 42),
            1,
            cv2.LINE_AA,
        )
    return canvas


def write_data_yaml():
    yaml_content = (
        "# Bangladesh Intelligent Traffic & Violation AI Dataset (YOLO Format)\n"
        f"path: {DATASET_DIR.replace(os.sep, '/')}\n"
        "train: images/train\n"
        "val: images/val\n\n"
        "nc: 5\n"
        "names:\n"
        "  0: car\n"
        "  1: motorcycle\n"
        "  2: bus\n"
        "  3: truck\n"
        "  4: person\n"
    )
    yaml_path = os.path.join(DATASET_DIR, "data.yaml")
    with open(yaml_path, "w", encoding="utf-8") as f:
        f.write(yaml_content)
    return yaml_path


def main():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"ONNX model not found at {MODEL_PATH}")

    ensure_dirs()
    net = cv2.dnn.readNetFromONNX(MODEL_PATH)
    net.setPreferableBackend(cv2.dnn.DNN_BACKEND_OPENCV)
    net.setPreferableTarget(cv2.dnn.DNN_TARGET_CPU)

    layer_names = net.getLayerNames()
    model_size_mb = round(os.path.getsize(MODEL_PATH) / (1024 * 1024), 2)

    train_count = 0
    val_count = 0
    train_boxes = 0
    val_boxes = 0
    class_counts = Counter()
    val_confidences = []
    val_latencies_ms = []
    val_with_detections = 0
    val_samples = []

    sample_idx = 0
    for video_name, fractions in CURATED_SOURCES:
        video_path = os.path.join(SAMPLE_VIDEOS_DIR, video_name)
        if not os.path.exists(video_path):
            continue

        cap = cv2.VideoCapture(video_path)
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
        if total_frames <= 0:
            cap.release()
            continue

        stem = os.path.splitext(video_name)[0][:28]
        for i, frac in enumerate(fractions):
            target_f = max(0, min(total_frames - 1, int(total_frames * frac)))
            cap.set(cv2.CAP_PROP_POS_FRAMES, target_f)
            ok, frame = cap.read()
            if not ok or frame is None:
                continue

            # Standardize frame aspect to <= 720px wide for fast training/preview
            fh, fw = frame.shape[:2]
            if fw > 720:
                new_h = int(fh * (720.0 / fw))
                frame = cv2.resize(frame, (720, new_h), interpolation=cv2.INTER_AREA)
                fh, fw = frame.shape[:2]

            detections, elapsed_ms = run_onnx_inference(net, frame, conf_thresh=0.25)
            # Every 3rd sample goes to val split (~33% validation)
            is_val = (sample_idx % 3 == 2)
            split = "val" if is_val else "train"
            sample_idx += 1

            img_filename = f"bd_{sample_idx:03d}_{stem}_f{target_f}.jpg"
            lbl_filename = f"bd_{sample_idx:03d}_{stem}_f{target_f}.txt"

            img_path = os.path.join(DATASET_DIR, "images", split, img_filename)
            lbl_path = os.path.join(DATASET_DIR, "labels", split, lbl_filename)

            cv2.imwrite(img_path, frame, [cv2.IMWRITE_JPEG_QUALITY, 88])
            yolo_lines = [to_yolo_line(d, fw, fh) for d in detections]
            with open(lbl_path, "w", encoding="utf-8") as lf:
                lf.write("\n".join(yolo_lines) + ("\n" if yolo_lines else ""))

            for d in detections:
                class_counts[d["class_name"]] += 1

            if is_val:
                val_count += 1
                val_boxes += len(detections)
                val_latencies_ms.append(elapsed_ms)
                if detections:
                    val_with_detections += 1
                    for d in detections:
                        val_confidences.append(d["confidence"])

                pred_img = draw_annotated_preview(frame, detections)
                pred_path = os.path.join(DATASET_DIR, "val_predictions", img_filename)
                cv2.imwrite(pred_path, pred_img, [cv2.IMWRITE_JPEG_QUALITY, 88])

                val_samples.append(
                    {
                        "id": f"VAL-{val_count:02d}",
                        "source_video": video_name,
                        "frame_index": target_f,
                        "image_url": f"/dataset/traffic_bd/images/val/{img_filename}",
                        "pred_url": f"/dataset/traffic_bd/val_predictions/{img_filename}",
                        "label_file": f"dataset/traffic_bd/labels/val/{lbl_filename}",
                        "detections_count": len(detections),
                        "classes": sorted({d["class_name"] for d in detections}),
                        "avg_conf": round(
                            sum(d["confidence"] for d in detections) / len(detections), 4
                        )
                        if detections
                        else 0.0,
                        "inference_ms": round(elapsed_ms, 2),
                    }
                )
            else:
                train_count += 1
                train_boxes += len(detections)

        cap.release()

    yaml_path = write_data_yaml()

    avg_ms = (
        round(sum(val_latencies_ms) / len(val_latencies_ms), 2)
        if val_latencies_ms
        else 0.0
    )
    est_fps = round(1000.0 / avg_ms, 1) if avg_ms > 0 else 0.0
    mean_conf = (
        round(sum(val_confidences) / len(val_confidences), 4)
        if val_confidences
        else 0.0
    )
    val_cov = (
        round((val_with_detections / val_count) * 100.0, 1) if val_count > 0 else 0.0
    )

    metrics = {
        "evaluated_at": datetime.now(timezone.utc).isoformat(),
        "model": {
            "name": "YOLOv5n (ONNX Export)",
            "file": "models/yolov5n.onnx",
            "file_size_mb": model_size_mb,
            "onnx_layers": len(layer_names),
            "output_tensors": [str(n) for n in net.getUnconnectedOutLayersNames()],
            "input_resolution": "640x640",
            "runtime_backend": "OpenCV DNN CPU",
            "confidence_threshold": 0.25,
            "nms_iou_threshold": 0.45,
        },
        "dataset": {
            "name": "Bangladesh Traffic & Violation Dataset (BD-Traffic-YOLO)",
            "path": "dataset/traffic_bd",
            "yaml_path": os.path.relpath(yaml_path, BASE_DIR).replace(os.sep, "/"),
            "classes": ["car", "motorcycle", "bus", "truck", "person"],
            "train_images": train_count,
            "val_images": val_count,
            "total_images": train_count + val_count,
            "train_annotations": train_boxes,
            "val_annotations": val_boxes,
            "total_annotations": train_boxes + val_boxes,
            "source_videos_count": len(CURATED_SOURCES),
        },
        "evaluation": {
            "val_frames_evaluated": val_count,
            "val_frames_with_detections": val_with_detections,
            "detection_coverage_pct": val_cov,
            "mean_confidence": mean_conf,
            "avg_inference_ms": avg_ms,
            "estimated_fps": est_fps,
            "class_distribution": dict(class_counts),
        },
        "val_samples": val_samples,
    }

    with open(METRICS_OUT, "w", encoding="utf-8") as mf:
        json.dump(metrics, mf, indent=2)

    print(
        f"Built BD Traffic Dataset: {train_count} train / {val_count} val images, "
        f"{train_boxes + val_boxes} YOLO boxes, mean conf={mean_conf:.3f}, "
        f"avg latency={avg_ms} ms ({est_fps} FPS)"
    )


if __name__ == "__main__":
    main()
