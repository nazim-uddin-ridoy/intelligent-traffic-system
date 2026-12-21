"""
Unit & Integration Tests for Real Video Category Detection and Vehicle Class Integrity.
Verifies that:
1. No Helmet & Triple Riding violations are strictly assigned to Motorcycles (HA 12, LA 45).
2. Cars (GA 13, CHA 11) NEVER receive helmet or triple riding violations.
3. Over-speeding and Signal Jumping map to Cars/Microbuses.
4. Real category video footage files exist and can be analyzed.
"""
import unittest
import asyncio
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from fastapi import HTTPException
from backend.main import (
    run_real_video_detection_demo,
    trigger_violation_scenario,
    analyze_sample_video,
    RealDemoDetectionRequest,
    TriggerViolationRequest,
    db, brta
)

class TestCategoryVideoIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample_dir = os.path.join(BASE_DIR, "data", "sample_videos")

    def test_real_video_files_exist(self):
        """All 8 real category surveillance video clips must exist with valid non-zero byte size."""
        categories = [
            "precision_2d_toyota_ga319957_violation.mp4",
            "clean_perspective_toyota_ga319957_violation.mp4",
            "real_toyota_ga319957_signal_violation.mp4",
            "real_motorcycle_triple_riding.mp4",
            "real_motorcycle_no_helmet.mp4",
            "real_car_signal_jumping.mp4",
            "real_car_speeding.mp4",
            "real_helmet_detection_stream.mp4",
            "real_traffic_signal_violation.mp4",
            "real_urban_multilane_traffic.mp4",
            "real_car_tracking_highway.mp4"
        ]
        for c in categories:
            p = os.path.join(self.sample_dir, c)
            self.assertTrue(os.path.exists(p), f"Video file {c} must exist in {self.sample_dir}")
            self.assertGreater(os.path.getsize(p), 10000, f"Video {c} must be larger than 10KB")

    def test_real_video_detection_triple_riding(self):
        """Triple Riding detection must assign Motorcycle plate and correct video clip."""
        req = RealDemoDetectionRequest(
            vehicle_plate="DHAKA METRO-LA 45-8912",
            violation_type="Triple Riding",
            source="Shahbagh Intersection, Dhaka (DMP Cam-04)"
        )
        data = asyncio.run(run_real_video_detection_demo(req))
        self.assertTrue(data["success"])
        self.assertEqual(data["violation_type"], "Triple Riding")
        self.assertEqual(data["plate"], "DHAKA METRO-LA 45-8912")
        self.assertEqual(data["vehicle_type"], "Motorcycle")
        self.assertEqual(data["fine_amount"], 2000.0)
        self.assertIn("real_motorcycle_triple_riding.mp4", data["video_filename"])

    def test_real_video_detection_no_helmet(self):
        """No Helmet detection must assign Motorcycle plate and correct video clip."""
        req = RealDemoDetectionRequest(
            vehicle_plate="DHAKA METRO-HA 12-3456",
            violation_type="No Helmet",
            source="Shahbagh Intersection, Dhaka (DMP Cam-04)"
        )
        data = asyncio.run(run_real_video_detection_demo(req))
        self.assertTrue(data["success"])
        self.assertEqual(data["violation_type"], "No Helmet")
        self.assertEqual(data["plate"], "DHAKA METRO-HA 12-3456")
        self.assertEqual(data["vehicle_type"], "Motorcycle")
        self.assertEqual(data["fine_amount"], 1000.0)
        self.assertIn("real_motorcycle_no_helmet.mp4", data["video_filename"])

    def test_real_video_detection_signal_jumping(self):
        """Signal Jumping must assign Car plate and signal jumping clip."""
        req = RealDemoDetectionRequest(
            vehicle_plate="DHAKA METRO-GA 13-4567",
            violation_type="Signal Jumping",
            source="Shahbagh Intersection, Dhaka (DMP Cam-04)"
        )
        data = asyncio.run(run_real_video_detection_demo(req))
        self.assertTrue(data["success"])
        self.assertEqual(data["violation_type"], "Signal Jumping")
        self.assertEqual(data["plate"], "DHAKA METRO-GA 13-4567")
        self.assertEqual(data["vehicle_type"], "Car")
        self.assertEqual(data["fine_amount"], 1000.0)
        self.assertIn("real_car_signal_jumping.mp4", data["video_filename"])

    def test_real_video_detection_toyota_ga319957(self):
        """Featured Toyota Allion GA 31-9957 must map to generated video and real plate crop."""
        req = RealDemoDetectionRequest(
            vehicle_plate="DHAKA METRO-GA 31-9957",
            violation_type="Signal Jumping",
            source="Shahbagh Intersection, Dhaka (DMP Cam-04)"
        )
        data = asyncio.run(run_real_video_detection_demo(req))
        self.assertTrue(data["success"])
        self.assertEqual(data["violation_type"], "Signal Jumping")
        self.assertEqual(data["plate"], "DHAKA METRO-GA 31-9957")
        self.assertEqual(data["vehicle_type"], "Car")
        self.assertEqual(data["owner_name"], "Mohammad Tanvir Hossain")
        self.assertIn("real_toyota_ga319957_signal_violation.mp4", data["video_filename"])

    def test_real_video_detection_speeding(self):
        """Over Speeding must assign Microbus plate and speeding clip."""
        req = RealDemoDetectionRequest(
            vehicle_plate="CHATTA METRO-CHA 11-2233",
            violation_type="Over Speeding",
            source="Shahbagh Intersection, Dhaka (DMP Cam-04)"
        )
        data = asyncio.run(run_real_video_detection_demo(req))
        self.assertTrue(data["success"])
        self.assertEqual(data["violation_type"], "Over Speeding")
        self.assertEqual(data["plate"], "CHATTA METRO-CHA 11-2233")
        self.assertEqual(data["fine_amount"], 2000.0)
        self.assertIn("real_car_speeding.mp4", data["video_filename"])

    def test_car_cannot_get_helmet_violation(self):
        """Triggering No Helmet on a car plate must be rejected with 400 error."""
        req = TriggerViolationRequest(
            violation_type="No Helmet",
            vehicle_plate="DHAKA METRO-GA 13-4567"
        )
        with self.assertRaises(HTTPException) as ctx:
            asyncio.run(trigger_violation_scenario(req))
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertIn("cannot be issued against non-motorcycles", ctx.exception.detail)

    def test_car_cannot_get_triple_riding_violation(self):
        """Triggering Triple Riding on a car plate must be rejected with 400 error."""
        req = TriggerViolationRequest(
            violation_type="Triple Riding",
            vehicle_plate="DHAKA METRO-GA 13-4567"
        )
        with self.assertRaises(HTTPException) as ctx:
            asyncio.run(trigger_violation_scenario(req))
        self.assertEqual(ctx.exception.status_code, 400)
        self.assertIn("cannot be issued against non-motorcycles", ctx.exception.detail)

    def test_sample_video_endpoint_accepts_category_video(self):
        """The sample video endpoint must accept category video query parameter."""
        data = asyncio.run(analyze_sample_video(video_name="real_car_signal_jumping.mp4"))
        self.assertTrue(data["success"])
        self.assertEqual(data["video_name"], "real_car_signal_jumping.mp4")
        self.assertGreater(data["total_frames"], 0)

    def test_custom_hd_video_clip_honored(self):
        """Custom HD video clip must be honored in demo detection."""
        req = RealDemoDetectionRequest(
            vehicle_plate="DHAKA METRO-HA 12-3456",
            violation_type="No Helmet",
            video_clip="real_helmet_detection_stream.mp4"
        )
        data = asyncio.run(run_real_video_detection_demo(req))
        self.assertTrue(data["success"])
        self.assertEqual(data["video_filename"], "real_helmet_detection_stream.mp4")
        self.assertIn("real_helmet_detection_stream.mp4", data["video_clip_url"])

if __name__ == "__main__":
    unittest.main()
