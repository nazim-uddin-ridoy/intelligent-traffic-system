"""
Unit & Integration Tests for AI Video Detector Service.
Tests video upload, frame extraction, tracking, violation detection, and annotated video generation.
"""
import unittest
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from database.db_service import DatabaseService
from services.brta_service import BRTAService
from services.challan_generator import ChallanGenerator
from services.video_detector_service import VideoDetectorService
from scripts.generate_dhaka_video import generate_dhaka_sample_video

class TestVideoDetectorService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = DatabaseService()
        cls.brta = BRTAService(cls.db)
        cls.challan_gen = ChallanGenerator()
        cls.detector_service = VideoDetectorService(cls.db, cls.brta, cls.challan_gen)

        # Ensure sample video exists
        sample_path = os.path.join(BASE_DIR, "data", "sample_videos", "dhaka_traffic_sample.mp4")
        if not os.path.exists(sample_path):
            sample_path = generate_dhaka_sample_video(sample_path, duration_sec=4)
        cls.sample_path = sample_path

    def test_video_analysis_pipeline(self):
        """Verify video file is read, analyzed, and produces detection results + annotated video."""
        task_id = "TEST-TASK-VIDEO-01"
        result = self.detector_service.analyze_video_file(self.sample_path, task_id=task_id)

        self.assertTrue(result["success"])
        self.assertEqual(result["status"], "COMPLETED")
        self.assertGreater(result["total_frames"], 0)
        self.assertIn("annotated_video_url", result)
        
        # Verify annotated video file was actually written to disk
        annotated_file = os.path.join(BASE_DIR, "data", "processed_videos", f"annotated_{task_id}.mp4")
        self.assertTrue(os.path.exists(annotated_file))
        self.assertGreater(os.path.getsize(annotated_file), 1000)

        # Verify task is recorded in DB
        db_task = self.db.get_video_task(task_id)
        self.assertIsNotNone(db_task)
        self.assertEqual(db_task["status"], "COMPLETED")
        self.assertEqual(db_task["progress"], 100)

if __name__ == "__main__":
    unittest.main()
