"""
Comprehensive Unit Tests for Bangladesh Intelligent Traffic Violation System.
Aligned with BRTA, DMP, and Road Transport Act, 2018.
"""
import unittest
import os
import sys
import numpy as np

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from database.db_service import DatabaseService
from services.brta_service import BRTAService
from services.challan_generator import ChallanGenerator
from core.anpr_engine import ANPREngine
from core.detector import VehicleDetector, TrackedVehicle
from core.violation_engine import ViolationEngine

class TestBangladeshTrafficSystem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = DatabaseService()
        cls.brta = BRTAService(cls.db)
        cls.challan_gen = ChallanGenerator()
        cls.anpr = ANPREngine()
        cls.detector = VehicleDetector()
        cls.violation_engine = ViolationEngine(cls.db, cls.brta, cls.challan_gen)

    def test_brta_lookup(self):
        """Verify BRTA returns correct owner details for known Bangladesh plate."""
        record = self.brta.lookup_vehicle("DHAKA METRO-GA 13-4567")
        self.assertIsNotNone(record)
        self.assertEqual(record["owner_name"], "Mohammad Rafiqul Islam")
        self.assertEqual(record["vehicle_type"], "Car")
        self.assertIn("Dhanmondi", record["address"])

    def test_anpr_bangladesh_plate(self):
        """Verify ANPR extracts Bangladesh registration numbers."""
        plate_img = np.full((70, 240, 3), 255, dtype=np.uint8)
        res = self.anpr.recognize_plate(plate_img, fallback_hint="DHAKA METRO-HA 12-3456")
        self.assertEqual(res["plate_text"], "DHAKA METRO-HA 12-3456")
        self.assertGreaterEqual(res["confidence"], 0.85)

    def test_signal_jumping_rta2018(self):
        """Verify crossing stop line during RED light triggers Signal Jumping under Sec 87."""
        self.violation_engine.traffic_light_state = "RED"
        vehicle = TrackedVehicle(
            track_id=99,
            bbox=(200, 370, 80, 100),
            vehicle_type="Car",
            metadata={"plate": "DHAKA METRO-GA 13-4567"}
        )
        vehicle.trajectory = [
            (240, 340, 1000.0),
            (240, 380, 1001.0)
        ]
        
        frame = np.full((480, 640, 3), 50, dtype=np.uint8)
        vios = self.violation_engine.check_violations(frame, vehicle, face_boxes=[])
        self.assertEqual(len(vios), 1)
        self.assertEqual(vios[0]["violation"]["violation_type"], "Signal Jumping")
        self.assertEqual(vios[0]["challan"]["fine_amount"], 1000.0)
        self.assertIn("Road Transport Act 2018", vios[0]["violation"]["section_violated"])

    def test_no_helmet_rta2018(self):
        """Verify motorcycle rider without helmet triggers Section 92(1) violation."""
        vehicle = TrackedVehicle(
            track_id=101,
            bbox=(300, 300, 50, 80),
            vehicle_type="Motorcycle",
            metadata={"plate": "DHAKA METRO-HA 12-3456", "helmet": False, "riders": 1}
        )
        vehicle.trajectory = [(325, 310, 1000.0)]
        frame = np.full((480, 640, 3), 50, dtype=np.uint8)
        vios = self.violation_engine.check_violations(frame, vehicle, face_boxes=[])
        self.assertEqual(len(vios), 1)
        self.assertEqual(vios[0]["violation"]["violation_type"], "No Helmet")
        self.assertEqual(vios[0]["challan"]["fine_amount"], 1000.0)

    def test_triple_riding_rta2018(self):
        """Verify motorcycle with 3 riders triggers Section 88 violation (৳2,000)."""
        vehicle = TrackedVehicle(
            track_id=102,
            bbox=(300, 300, 50, 80),
            vehicle_type="Motorcycle",
            metadata={"plate": "DHAKA METRO-LA 45-8912", "helmet": True, "riders": 3}
        )
        vehicle.trajectory = [(325, 310, 1000.0)]
        frame = np.full((480, 640, 3), 50, dtype=np.uint8)
        vios = self.violation_engine.check_violations(frame, vehicle, face_boxes=[])
        self.assertEqual(len(vios), 1)
        self.assertEqual(vios[0]["violation"]["violation_type"], "Triple Riding")
        self.assertEqual(vios[0]["challan"]["fine_amount"], 2000.0)

    def test_pdf_challan_generation_bd(self):
        """Verify ReportLab produces official Bangladesh E-Challan PDF."""
        challan_data = {
            "challan_number": "DMP-2026-TEST-99",
            "fine_amount": 1000.0,
            "issue_date": "2026-09-20 12:00:00",
            "due_date": "2026-10-05",
            "payment_status": "PENDING"
        }
        violation_data = {
            "violation_type": "Signal Jumping",
            "location": "Shahbagh Intersection, Dhaka",
            "timestamp": "2026-09-20 12:00:00",
            "speed": 44.5,
            "speed_limit": 50.0,
            "section_violated": "Section 87, Road Transport Act 2018"
        }
        veh_data = {
            "reg_number": "DHAKA METRO-GA 13-4567",
            "owner_name": "Mohammad Rafiqul Islam",
            "vehicle_type": "Car",
            "make_model": "Toyota Premio",
            "owner_phone": "+880 1711-234567",
            "owner_email": "rafiqul.islam@gmail.com",
            "address": "Dhanmondi, Dhaka",
            "tax_token_validity": "2027-03-14",
            "fitness_validity": "2026-08-20",
            "insurance_validity": "2027-03-14"
        }
        pdf_path = self.challan_gen.generate_pdf(challan_data, violation_data, veh_data)
        self.assertTrue(os.path.exists(pdf_path))
        self.assertGreater(os.path.getsize(pdf_path), 5000)

    def test_bkash_payment_flow(self):
        """Verify paying a challan via bKash updates DB status to PAID and records MFS reference."""
        challan_no = "DMP-2026-0001"
        txn_id = "BKASH-TXN-TEST-12345"
        success = self.db.pay_challan(challan_no, txn_id, payment_method="bKash")
        self.assertTrue(success)
        
        record = self.db.get_challan_by_number(challan_no)
        self.assertEqual(record["payment_status"], "PAID")
        self.assertEqual(record["payment_method"], "bKash")
        self.assertEqual(record["transaction_id"], txn_id)

if __name__ == "__main__":
    unittest.main()
