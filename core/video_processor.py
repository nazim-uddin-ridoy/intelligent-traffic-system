"""
Video Stream Processor and Real-Time HUD Overlay Engine for Bangladesh Traffic Enforcement.
Renders computer vision tracking, DMP traffic light status, and streams MJPEG to web clients.
"""
import cv2
import numpy as np
import time
import threading
from typing import Generator, List, Dict, Any, Optional, Tuple

from core.detector import VehicleDetector
from core.violation_engine import ViolationEngine

class VideoProcessor:
    def __init__(self, detector: VehicleDetector, violation_engine: ViolationEngine):
        self.detector = detector
        self.violation_engine = violation_engine
        self.is_running = True
        self.latest_violations: List[Dict[str, Any]] = []
        self.fps = 25
        self.frame_width = 854
        self.frame_height = 480
        
        self.sim_step = 0
        self.lock = threading.Lock()
        self.last_frame_time = 0.0
        self.cached_frame_bytes = None
        
        # Real Camera Video Sources (Real traffic recordings)
        import os
        self.sample_videos_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "sample_videos")
        self.real_video_sources = [
            os.path.join(self.sample_videos_dir, "real_urban_multilane_traffic.mp4"),
            os.path.join(self.sample_videos_dir, "real_car_tracking_highway.mp4"),
            os.path.join(self.sample_videos_dir, "real_traffic_signal_violation.mp4"),
            os.path.join(self.sample_videos_dir, "real_helmet_detection_stream.mp4"),
            os.path.join(self.sample_videos_dir, "dhaka_traffic_sample.mp4")
        ]
        self.real_cap = None
        self._init_real_video_capture()
        self._init_bangladesh_scenario_pool()

    def _init_real_video_capture(self):
        import os
        for vp in self.real_video_sources:
            if os.path.exists(vp):
                if self.real_cap and self.real_cap.isOpened():
                    self.real_cap.release()
                self.real_cap = cv2.VideoCapture(vp)
                if self.real_cap.isOpened():
                    break

    def _init_bangladesh_scenario_pool(self):
        """Initializes simulated Bangladeshi vehicles entering Dhaka intersection."""
        self.scenario_queue = [
            # 1. Car jumping red light (Toyota Premio)
            {
                "type": "Car", "plate": "DHAKA METRO-GA 13-4567", "speed": 45.0, "helmet": True, "riders": 1,
                "x": 220, "y": 40, "vy": 4.2, "w": 100, "h": 140, "color": (40, 120, 220), "name": "Red Light Jumper"
            },
            # 2. Motorcycle with NO helmet (Bajaj Pulsar)
            {
                "type": "Motorcycle", "plate": "DHAKA METRO-HA 12-3456", "speed": 38.0, "helmet": False, "riders": 1,
                "x": 380, "y": -60, "vy": 3.8, "w": 55, "h": 90, "color": (180, 80, 20), "name": "No Helmet Rider"
            },
            # 3. Motorcycle with TRIPLE riding (Yamaha FZS)
            {
                "type": "Motorcycle", "plate": "DHAKA METRO-LA 45-8912", "speed": 34.0, "helmet": True, "riders": 3,
                "x": 520, "y": -160, "vy": 3.5, "w": 60, "h": 95, "color": (30, 160, 50), "name": "Triple Rider"
            },
            # 4. Microbus with excessive speed (78 km/h > 50 km/h)
            {
                "type": "Car", "plate": "CHATTA METRO-CHA 11-2233", "speed": 78.5, "helmet": True, "riders": 1,
                "x": 660, "y": -260, "vy": 8.0, "w": 110, "h": 150, "color": (200, 40, 40), "name": "Over-Speeder"
            },
            # 5. Law abiding vehicle (Honda Civic)
            {
                "type": "Car", "plate": "DHAKA METRO-KHA 21-9876", "speed": 42.0, "helmet": True, "riders": 1,
                "x": 240, "y": -400, "vy": 4.0, "w": 95, "h": 135, "color": (100, 100, 100), "name": "Normal Traffic"
            }
        ]
        self.active_sim_vehicles = [dict(v) for v in self.scenario_queue]

    def reset_simulation(self):
        """Resets simulated vehicles to top of scene and restarts real video stream."""
        with self.lock:
            self.detector.tracked_vehicles.clear()
            self.detector.next_id = 1
            if self.real_cap and self.real_cap.isOpened():
                try:
                    self.real_cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                except Exception:
                    pass
            self.active_sim_vehicles = [dict(v) for v in self.scenario_queue]
            self.sim_step = 0
            self.cached_frame_bytes = None

    def generate_simulated_frame(self) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
        """Generates realistic roadway scene with lane markings, stop line, and vehicles."""
        frame = np.full((self.frame_height, self.frame_width, 3), 45, dtype=np.uint8)

        # Sidewalks
        cv2.rectangle(frame, (0, 0), (140, self.frame_height), (90, 95, 100), -1)
        cv2.rectangle(frame, (self.frame_width - 140, 0), (self.frame_width, self.frame_height), (90, 95, 100), -1)
        # Curbs
        cv2.line(frame, (140, 0), (140, self.frame_height), (200, 200, 200), 3)
        cv2.line(frame, (self.frame_width - 140, 0), (self.frame_width - 140, self.frame_height), (200, 200, 200), 3)

        # Lane dividers
        lane_x1, lane_x2, lane_x3 = 330, 490, 630
        dash_offset = (self.sim_step * 4) % 40
        for y in range(-dash_offset, self.frame_height, 40):
            cv2.line(frame, (lane_x1, y), (lane_x1, y + 20), (220, 220, 220), 2)
            cv2.line(frame, (lane_x2, y), (lane_x2, y + 20), (220, 220, 220), 2)
            cv2.line(frame, (lane_x3, y), (lane_x3, y + 20), (220, 220, 220), 2)

        # Speed Trap Lines
        cv2.line(frame, (140, self.violation_engine.speed_line1_y), (self.frame_width - 140, self.violation_engine.speed_line1_y), (0, 220, 255), 1)
        cv2.putText(frame, "BRTA SPEED SENSOR S1", (150, self.violation_engine.speed_line1_y - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 220, 255), 1)

        cv2.line(frame, (140, self.violation_engine.speed_line2_y), (self.frame_width - 140, self.violation_engine.speed_line2_y), (0, 220, 255), 1)
        cv2.putText(frame, "BRTA SPEED SENSOR S2", (150, self.violation_engine.speed_line2_y + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 220, 255), 1)

        # Stop Line (Solid white bar across road)
        cv2.line(frame, (140, self.violation_engine.stop_line_y), (self.frame_width - 140, self.violation_engine.stop_line_y), (255, 255, 255), 4)
        cv2.putText(frame, "STOP LINE (DMP TRAFFIC)", (self.frame_width - 340, self.violation_engine.stop_line_y - 8), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)

        # Zebra crossing stripes
        for zx in range(160, self.frame_width - 160, 45):
            cv2.rectangle(frame, (zx, self.violation_engine.stop_line_y + 8), (zx + 25, self.violation_engine.stop_line_y + 35), (200, 200, 200), -1)

        # Render simulated vehicles
        entities = []
        for v in self.active_sim_vehicles:
            v["y"] += v["vy"]
            if v["y"] > self.frame_height + 150:
                v["y"] = -150 - np.random.randint(0, 100)

            vx, vy, vw, vh = int(v["x"]), int(v["y"]), int(v["w"]), int(v["h"])

            if vy + vh > 0 and vy < self.frame_height:
                cv2.rectangle(frame, (vx, vy), (vx + vw, vy + vh), v["color"], -1)
                cv2.rectangle(frame, (vx, vy), (vx + vw, vy + vh), (255, 255, 255), 1)

                if v["type"] == "Car":
                    cv2.rectangle(frame, (vx + 8, vy + 20), (vx + vw - 8, vy + 45), (180, 220, 240), -1)
                    cv2.rectangle(frame, (vx + 8, vy + 75), (vx + vw - 8, vy + 100), (180, 220, 240), -1)
                    cv2.rectangle(frame, (vx + 6, vy + vh - 10), (vx + 20, vy + vh - 2), (255, 255, 100), -1)
                    cv2.rectangle(frame, (vx + vw - 20, vy + vh - 10), (vx + vw - 6, vy + vh - 2), (255, 255, 100), -1)
                else: # Motorcycle
                    cv2.line(frame, (vx + 5, vy + 25), (vx + vw - 5, vy + 25), (10, 10, 10), 3)
                    rider_count = v.get("riders", 1)
                    has_helmet = v.get("helmet", True)
                    rider_spacing = int(vh * 0.22)
                    for r in range(rider_count):
                        ry = vy + 15 + (r * rider_spacing)
                        rx = vx + vw // 2
                        head_color = (40, 40, 200) if has_helmet else (150, 190, 220)
                        cv2.circle(frame, (rx, ry), 10, head_color, -1)
                        if not has_helmet:
                            cv2.circle(frame, (rx, ry - 3), 6, (20, 20, 20), -1)

                # Bangladesh Green/White Plate on bumper
                pw, ph = int(vw * 0.65), 14
                px = vx + (vw - pw) // 2
                py = vy + vh - 18
                cv2.rectangle(frame, (px, py), (px + pw, py + ph), (255, 255, 255), -1)
                cv2.rectangle(frame, (px, py), (px + pw, py + ph), (0, 100, 0), 1)
                cv2.putText(frame, v["plate"][-7:], (px + 2, py + 10), cv2.FONT_HERSHEY_SIMPLEX, 0.3, (0, 0, 0), 1)

                entities.append({
                    "bbox": (vx, vy, vw, vh),
                    "class": v["type"],
                    "confidence": 0.96,
                    "plate": v["plate"],
                    "helmet": v.get("helmet", True),
                    "riders": v.get("riders", 1),
                    "speed": v.get("speed", 45.0)
                })

        self.sim_step += 1
        return frame, entities

    def process_frame(self, frame: np.ndarray, entities: Optional[List[Dict[str, Any]]] = None) -> np.ndarray:
        self.violation_engine.update_light_cycle()
        detections = self.detector.detect_vehicles_in_frame(frame, synthetic_entities=entities)
        tracked = self.detector.update_tracks(detections)

        for tv in tracked:
            face_boxes = self.detector.detect_rider_faces(frame, tv.bbox)
            new_vios = self.violation_engine.check_violations(frame, tv, face_boxes)
            if new_vios:
                self.latest_violations.extend(new_vios)
                if len(self.latest_violations) > 20:
                    self.latest_violations.pop(0)

        display = frame.copy()
        self._draw_hud(display, tracked)
        return display

    def process_real_frame(self, frame: np.ndarray) -> np.ndarray:
        """Processes real camera video frame with computer vision tracking & DMP violation detection."""
        self.violation_engine.update_light_cycle()
        detections = self.detector.detect_vehicles_in_frame(frame)
        tracked = self.detector.update_tracks(detections)

        for tv in tracked:
            face_boxes = self.detector.detect_rider_faces(frame, tv.bbox)
            new_vios = self.violation_engine.check_violations(frame, tv, face_boxes, source_video="REAL_CCTV_CAM_04")
            if new_vios:
                self.latest_violations.extend(new_vios)
                if len(self.latest_violations) > 20:
                    self.latest_violations.pop(0)

        display = frame.copy()
        self._draw_real_hud(display, tracked)
        return display

    def _draw_real_hud(self, frame: np.ndarray, tracked_vehicles: List[Any]):
        """Renders authentic DMP CCTV overlay onto real camera video stream."""
        h, w = frame.shape[:2]
        
        # 1. Top HUD Dashboard Bar
        cv2.rectangle(frame, (0, 0), (w, 40), (15, 24, 20), -1)
        cv2.putText(frame, "DMP LIVE CCTV FEED (CAM-04) | SHAHBAGH INTERSECTION, DHAKA", (16, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.50, (255, 255, 255), 1)

        # 2. Live Traffic Light Indicator
        tl_state = self.violation_engine.traffic_light_state
        tl_x = w - 165
        cv2.rectangle(frame, (tl_x, 6), (tl_x + 155, 34), (30, 42, 35), -1)
        r_col = (0, 0, 255) if tl_state == "RED" else (40, 40, 70)
        y_col = (0, 220, 255) if tl_state == "YELLOW" else (40, 60, 70)
        g_col = (0, 255, 0) if tl_state == "GREEN" else (30, 60, 40)
        cv2.circle(frame, (tl_x + 18, 20), 8, r_col, -1)
        cv2.circle(frame, (tl_x + 42, 20), 8, y_col, -1)
        cv2.circle(frame, (tl_x + 66, 20), 8, g_col, -1)
        cv2.putText(frame, tl_state, (tl_x + 85, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1)

        # 3. Stop Line & Speed Sensors
        stop_y = self.violation_engine.stop_line_y
        stop_col = (0, 0, 255) if tl_state == "RED" else (200, 200, 200)
        cv2.line(frame, (30, stop_y), (w - 30, stop_y), stop_col, 3)
        cv2.putText(frame, "DMP STOP LINE", (w - 180, stop_y - 6), cv2.FONT_HERSHEY_SIMPLEX, 0.42, stop_col, 1)

        cv2.line(frame, (30, self.violation_engine.speed_line1_y), (w - 30, self.violation_engine.speed_line1_y), (0, 220, 255), 1)
        cv2.putText(frame, "SPEED SENSOR S1", (40, self.violation_engine.speed_line1_y - 4), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 220, 255), 1)
        cv2.line(frame, (30, self.violation_engine.speed_line2_y), (w - 30, self.violation_engine.speed_line2_y), (0, 220, 255), 1)
        cv2.putText(frame, "SPEED SENSOR S2", (40, self.violation_engine.speed_line2_y + 14), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (0, 220, 255), 1)

        # 4. Draw Vehicle Bounding Boxes & Bangladesh Plates (Only active, physically present detections)
        for tv in tracked_vehicles:
            if getattr(tv, 'disappeared', 0) > 0:
                continue
            vx, vy, vw, vh = tv.bbox
            if vw < 12 or vh < 12:
                continue

            is_violator = len(tv.violations_logged) > 0
            box_col = (0, 0, 255) if is_violator else (0, 255, 120)

            cv2.rectangle(frame, (vx, vy), (vx + vw, vy + vh), box_col, 2)
            tag_text = f"#{tv.track_id} {tv.vehicle_type} | {tv.plate_hint[-10:]}"
            (tw, th), _ = cv2.getTextSize(tag_text, cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1)
            cv2.rectangle(frame, (vx, max(0, vy - 20)), (vx + tw + 6, max(20, vy)), (15, 24, 20), -1)
            cv2.putText(frame, tag_text, (vx + 3, max(14, vy - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1)

            if is_violator:
                v_label = f"ALERT: {list(tv.violations_logged)[0]}"
                (vw_sz, _), _ = cv2.getTextSize(v_label, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
                cv2.rectangle(frame, (vx, vy + vh), (vx + vw_sz + 8, vy + vh + 20), (0, 0, 200), -1)
                cv2.putText(frame, v_label, (vx + 4, vy + vh + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1)

        # 5. Bottom Infraction Ticker
        if self.latest_violations:
            latest = self.latest_violations[-1]
            vio = latest["violation"]
            ticker_txt = f"LATEST INFRACTION: {vio['violation_type'].upper()} | {vio['vehicle_number']} | CHALLAN: {latest['challan']['challan_number']} (৳{vio['fine_amount']:.0f})"
            cv2.rectangle(frame, (0, h - 28), (w, h), (0, 0, 180), -1)
            cv2.putText(frame, ticker_txt, (16, h - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)

    def _draw_hud(self, frame: np.ndarray, tracked_vehicles: List[Any]):
        # Top HUD Dashboard Bar
        cv2.rectangle(frame, (0, 0), (self.frame_width, 42), (15, 24, 20), -1)
        cv2.putText(frame, "DMP CCTV CAM-04 | SHAHBAGH INTERSECTION, DHAKA", (16, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 1)

        # Traffic Light Indicator Box
        tl_state = self.violation_engine.traffic_light_state
        tl_x = self.frame_width - 155
        cv2.rectangle(frame, (tl_x, 6), (tl_x + 145, 36), (30, 42, 35), -1)
        
        r_col = (0, 0, 255) if tl_state == "RED" else (50, 50, 80)
        y_col = (0, 220, 255) if tl_state == "YELLOW" else (50, 70, 80)
        g_col = (0, 255, 0) if tl_state == "GREEN" else (40, 70, 50)
        
        cv2.circle(frame, (tl_x + 18, 21), 9, r_col, -1)
        cv2.circle(frame, (tl_x + 42, 21), 9, y_col, -1)
        cv2.circle(frame, (tl_x + 66, 21), 9, g_col, -1)
        cv2.putText(frame, tl_state, (tl_x + 85, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)

        # Tracked Vehicles Bounding Boxes & Bangladesh Plate Labels
        for tv in tracked_vehicles:
            if getattr(tv, 'disappeared', 0) > 0:
                continue
            x, y, w, h = tv.bbox
            if w < 12 or h < 12:
                continue
            is_violator = len(tv.violations_logged) > 0
            box_color = (0, 0, 255) if is_violator else (0, 255, 120)

            cv2.rectangle(frame, (x, y), (x + w, y + h), box_color, 2)

            if len(tv.trajectory) > 1:
                pts = np.array([(p[0], p[1]) for p in tv.trajectory], np.int32).reshape((-1, 1, 2))
                cv2.polylines(frame, [pts], False, box_color, 1)

            tag_text = f"#{tv.track_id} {tv.vehicle_type} | {tv.plate_hint[-10:]}"
            (tw, th), _ = cv2.getTextSize(tag_text, cv2.FONT_HERSHEY_SIMPLEX, 0.38, 1)
            cv2.rectangle(frame, (x, max(0, y - 20)), (x + tw + 6, max(20, y)), (15, 24, 20), -1)
            cv2.putText(frame, tag_text, (x + 3, max(14, y - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1)

            if is_violator:
                v_label = f"ALERT: {list(tv.violations_logged)[0]}"
                (vw, vh_sz), _ = cv2.getTextSize(v_label, cv2.FONT_HERSHEY_SIMPLEX, 0.42, 1)
                cv2.rectangle(frame, (x, y + h), (x + vw + 8, y + h + 20), (0, 0, 200), -1)
                cv2.putText(frame, v_label, (x + 4, y + h + 15), cv2.FONT_HERSHEY_SIMPLEX, 0.42, (255, 255, 255), 1)

        # Bottom Infraction Ticker
        if self.latest_violations:
            latest = self.latest_violations[-1]
            vio = latest["violation"]
            ticker_txt = f"LATEST INFRACTION: {vio['violation_type'].upper()} | {vio['vehicle_number']} | CHALLAN: {latest['challan']['challan_number']} (BDT {vio['fine_amount']:.0f})"
            cv2.rectangle(frame, (0, self.frame_height - 28), (self.frame_width, self.frame_height), (0, 0, 180), -1)
            cv2.putText(frame, ticker_txt, (16, self.frame_height - 9), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (255, 255, 255), 1)

    def _get_next_encoded_frame(self) -> Optional[bytes]:
        """Thread-safe and throttled frame processing for MJPEG stream."""
        now = time.time()
        with self.lock:
            # Throttle processing to ~25fps: if less than 38ms passed, return cached frame
            if self.cached_frame_bytes is not None and (now - self.last_frame_time) < 0.038:
                return self.cached_frame_bytes

            raw_frame = None
            if self.real_cap and self.real_cap.isOpened():
                try:
                    ret, frame = self.real_cap.read()
                    if not ret or frame is None:
                        self.real_cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                        ret, frame = self.real_cap.read()
                    if ret and frame is not None and frame.size > 0:
                        raw_frame = cv2.resize(frame, (self.frame_width, self.frame_height))
                except Exception:
                    raw_frame = None

            if raw_frame is not None:
                try:
                    annotated = self.process_real_frame(raw_frame)
                except Exception:
                    sim_frame, entities = self.generate_simulated_frame()
                    annotated = self.process_frame(sim_frame, entities)
            else:
                sim_frame, entities = self.generate_simulated_frame()
                annotated = self.process_frame(sim_frame, entities)

            ret, buffer = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 75])
            if ret and buffer is not None:
                self.cached_frame_bytes = buffer.tobytes()
                self.last_frame_time = now
                return self.cached_frame_bytes
            return self.cached_frame_bytes

    def get_stream_generator(self) -> Generator[bytes, None, None]:
        while self.is_running:
            try:
                frame_bytes = self._get_next_encoded_frame()
                if frame_bytes:
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                time.sleep(0.04)
            except Exception:
                time.sleep(0.05)
