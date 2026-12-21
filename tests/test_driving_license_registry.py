"""
Unit and Integration Test Suite for BRTA Electronic Smart Card Driving License Registry.
Verifies database persistence, driver biometrics, vehicle plate linkage, and API endpoints.
"""
import unittest
import asyncio
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.main import get_brta_license, list_brta_licenses, get_dl_connectivity
from database.db_service import DatabaseService
from services.brta_service import BRTAService

class TestDrivingLicenseRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = DatabaseService()
        cls.brta = BRTAService(cls.db)

    def test_01_all_licenses_seeded(self):
        licenses = self.db.list_all_licenses()
        self.assertGreaterEqual(len(licenses), 4, "Should have at least 4 seeded driving licenses")
        dl_numbers = [l["license_number"] for l in licenses]
        self.assertIn("DK0123456L", dl_numbers)
        self.assertIn("DK0882194M", dl_numbers)
        self.assertIn("DK0458912P", dl_numbers)
        self.assertIn("CT0112233M", dl_numbers)

    def test_02_lookup_by_license_number(self):
        dl = self.brta.lookup_driving_license("DK0123456L")
        self.assertIsNotNone(dl)
        self.assertEqual(dl["driver_name"], "Mohammad Rafiqul Islam")
        self.assertIn("LIGHT", dl["vehicle_classes"])
        self.assertEqual(dl["linked_vehicle_reg"], "DHAKA METRO-GA 13-4567")
        self.assertIn("/static/assets/licenses/license_dk0123456l_front.png", dl["card_front_url"])
        self.assertIn("/static/assets/licenses/license_dk0123456l_back.png", dl["card_back_url"])

    def test_03_lookup_by_vehicle_plate(self):
        dl = self.brta.lookup_driving_license("DHAKA METRO-HA 12-3456")
        self.assertIsNotNone(dl)
        self.assertEqual(dl["license_number"], "DK0882194M")
        self.assertEqual(dl["driver_name"], "Tanvir Ahmed Shakib")
        self.assertEqual(dl["vehicle_classes"], "MOTORCYCLE ONLY")

    def test_04_demerit_points_calculation(self):
        dl = self.brta.lookup_driving_license("DK0123456L")
        self.assertIn("demerit_points_used", dl)
        self.assertIn("demerit_points_remaining", dl)
        self.assertEqual(dl["demerit_points_used"] + dl["demerit_points_remaining"], 12)

    def test_05_api_get_license(self):
        data = asyncio.run(get_brta_license("DK0458912P"))
        self.assertEqual(data["driver_name"], "Nusrat Jahan Chowdhury")
        self.assertEqual(data["blood_group"], "A+ (+ve)")
        self.assertIn("connectivity", data)
        self.assertEqual(data["connectivity"]["server_host"], "dl.brta.gov.bd")

    def test_06_api_list_licenses(self):
        licenses = asyncio.run(list_brta_licenses())
        self.assertGreaterEqual(len(licenses), 4)

    def test_07_api_connectivity_telemetry(self):
        data = asyncio.run(get_dl_connectivity())
        self.assertEqual(data["status"], "ONLINE_OPERATIONAL")
        self.assertEqual(data["host"], "dl.brta.gov.bd")
        self.assertIn("average_latency_ms", data)

    def test_08_card_assets_exist_on_disk(self):
        licenses_dir = os.path.join(BASE_DIR, "frontend", "assets", "licenses")
        for dl in ["dk0123456l", "dk0882194m", "dk0458912p", "ct0112233m"]:
            front_png = os.path.join(licenses_dir, f"license_{dl}_front.png")
            back_png = os.path.join(licenses_dir, f"license_{dl}_back.png")
            front_svg = os.path.join(licenses_dir, f"license_{dl}_front.svg")
            back_svg = os.path.join(licenses_dir, f"license_{dl}_back.svg")

            self.assertTrue(os.path.exists(front_png), f"Missing {front_png}")
            self.assertTrue(os.path.exists(back_png), f"Missing {back_png}")
            self.assertTrue(os.path.exists(front_svg), f"Missing {front_svg}")
            self.assertTrue(os.path.exists(back_svg), f"Missing {back_svg}")

if __name__ == "__main__":
    unittest.main()
