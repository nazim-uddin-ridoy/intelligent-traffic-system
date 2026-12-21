"""
API Integration Tests for Bangladesh Intelligent Traffic System FastAPI Backend.
"""
import unittest
import asyncio
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from backend.main import (
    get_dashboard_stats, list_violations, lookup_brta_vehicle,
    control_traffic_light, trigger_violation_scenario, search_challans,
    pay_challan_endpoint, download_challan_pdf, serve_dashboard,
    analyze_sample_video, get_video_analysis, dispute_challan_endpoint,
    admin_login, citizen_login, logout,
    get_system_architecture, inspect_sqlite_database, get_model_lab_data,
    PaymentRequest, LightControlRequest, TriggerViolationRequest, DisputeRequest,
    AdminLoginRequest, CitizenLoginRequest
)

class TestBangladeshAPIEndpoints(unittest.TestCase):
    def test_dashboard_html(self):
        """Verify root returns Bangladesh DMP/BRTA HTML portal."""
        res = asyncio.run(serve_dashboard())
        self.assertEqual(res.status_code, 200)
        self.assertIn("BANGLADESH INTELLIGENT TRAFFIC", res.body.decode("utf-8"))

    def test_stats_endpoint(self):
        """Verify stats API returns BDT currency and DMP camera status."""
        data = asyncio.run(get_dashboard_stats())
        self.assertIn("total_violations", data)
        self.assertIn("camera_status", data)
        self.assertEqual(data["currency"], "BDT (৳)")
        self.assertEqual(data["camera_status"]["speed_limit"], 50.0)

    def test_violations_endpoint(self):
        """Verify list of violations returns items."""
        vios = asyncio.run(list_violations())
        self.assertIsInstance(vios, list)
        self.assertGreater(len(vios), 0)

    def test_brta_lookup_endpoint(self):
        """Verify BRTA lookup for Dhaka Metro plate."""
        data = asyncio.run(lookup_brta_vehicle("DHAKA METRO-GA 13-4567"))
        self.assertEqual(data["owner_name"], "Mohammad Rafiqul Islam")
        self.assertIn("Toyota Premio", data["make_model"])

    def test_traffic_light_control(self):
        """Verify DMP traffic light state control."""
        res = asyncio.run(control_traffic_light(LightControlRequest(state="GREEN", auto_cycle=False)))
        self.assertEqual(res["traffic_light"], "GREEN")

    def test_trigger_violation_endpoint(self):
        """Verify manual Bangladesh scenario trigger."""
        data = asyncio.run(trigger_violation_scenario(TriggerViolationRequest(
            violation_type="Signal Jumping",
            vehicle_plate="DHAKA METRO-GA 13-4567"
        )))
        self.assertTrue(data["success"])
        self.assertEqual(data["currency"], "BDT")
        self.assertIn("challan_number", data)

    def test_bkash_payment_flow(self):
        """Verify citizen search and online payment via bKash."""
        challans = asyncio.run(search_challans("DHAKA METRO-GA 13-4567"))
        self.assertGreater(len(challans), 0)
        c_no = challans[0]["challan_number"]

        pay_res = asyncio.run(pay_challan_endpoint(c_no, PaymentRequest(
            payment_method="bKash",
            payer_name="Mohammad Rafiqul Islam",
            card_or_vpa="01711234567"
        )))
        self.assertTrue(pay_res["success"])
        self.assertEqual(pay_res["payment_method"], "bKash")

        pdf_res = asyncio.run(download_challan_pdf(c_no))
        self.assertEqual(pdf_res.media_type, "application/pdf")
        self.assertTrue(os.path.exists(pdf_res.path))

    def test_sample_video_ai_analysis(self):
        """Verify 1-click AI Detector analysis on sample Dhaka traffic video."""
        result = asyncio.run(analyze_sample_video())
        self.assertTrue(result["success"])
        self.assertEqual(result["status"], "COMPLETED")
        self.assertIn("task_id", result)
        self.assertIn("annotated_video_url", result)

        task_data = asyncio.run(get_video_analysis(result["task_id"]))
        self.assertEqual(task_data["status"], "COMPLETED")
        self.assertEqual(task_data["progress"], 100)

    def test_challan_dispute_workflow(self):
        """Verify citizen can submit a formal dispute against a challan."""
        challans = asyncio.run(search_challans("DHAKA METRO-GA 13-4567"))
        self.assertGreater(len(challans), 0)
        c_no = challans[0]["challan_number"]

        disp_res = asyncio.run(dispute_challan_endpoint(c_no, DisputeRequest(
            reason="Emergency medical transit / Patient transport",
            citizen_name="Mohammad Rafiqul Islam",
            citizen_phone="01711234567",
            notes="Transporting patient to Dhaka Medical College Hospital"
        )))
        self.assertTrue(disp_res["success"])
        self.assertEqual(disp_res["status"], "UNDER_REVIEW")
        self.assertIn("DISP-", disp_res["dispute_id"])
        self.assertIn("Review Board", disp_res["message"])

    def test_role_based_gateway_auth(self):
        """Verify role-based authentication gateway for Admin and Citizen personas."""
        # 1. Admin Login
        admin_res = asyncio.run(admin_login(AdminLoginRequest(
            officer_id="DMP-5582",
            password="dmp2026",
            station="Shahbagh Traffic Division (DMP)"
        )))
        self.assertTrue(admin_res["success"])
        self.assertEqual(admin_res["role"], "ADMIN")
        self.assertEqual(admin_res["user"]["name"], "SI K. Rahman")
        self.assertIn("TOKEN-ADMIN", admin_res["token"])

        # 2. Citizen Login
        cit_res = asyncio.run(citizen_login(CitizenLoginRequest(
            phone_or_nid="01711234567",
            vehicle_plate="DHAKA METRO-GA 13-4567"
        )))
        self.assertTrue(cit_res["success"])
        self.assertEqual(cit_res["role"], "CITIZEN")
        self.assertEqual(cit_res["user"]["name"], "Mohammad Rafiqul Islam")
        self.assertEqual(cit_res["user"]["vehicle_number"], "DHAKA METRO-GA 13-4567")

        # 3. Logout
        logout_res = asyncio.run(logout())
        self.assertTrue(logout_res["success"])

    def test_real_video_detection_demo_flow(self):
        """Verify the full 4-step real video detection implementation pipeline."""
        from backend.main import run_real_video_detection_demo, RealDemoDetectionRequest
        
        # 1. Video detection of DHAKA METRO-GA 13-4567
        res = asyncio.run(run_real_video_detection_demo(RealDemoDetectionRequest(
            vehicle_plate="DHAKA METRO-GA 13-4567",
            violation_type="Signal Jumping",
            source="Shahbagh Intersection, Dhaka (DMP Cam-04)"
        )))
        self.assertTrue(res["success"])
        self.assertEqual(res["plate"], "DHAKA METRO-GA 13-4567")
        self.assertEqual(res["owner_name"], "Mohammad Rafiqul Islam")
        self.assertEqual(res["fine_amount"], 1000.0)
        self.assertIn("DMP-", res["challan_number"])

        # 2. Check that citizen search finds this newly created challan
        challans = asyncio.run(search_challans(res["plate"]))
        c_match = [c for c in challans if c["challan_number"] == res["challan_number"]]
        self.assertEqual(len(c_match), 1)
        self.assertEqual(c_match[0]["payment_status"], "PENDING")

        # 3. Pay via bKash
        pay_res = asyncio.run(pay_challan_endpoint(res["challan_number"], PaymentRequest(
            payment_method="bKash",
            payer_name="Mohammad Rafiqul Islam",
            card_or_vpa="01711234567"
        )))
        self.assertTrue(pay_res["success"])
        
        # 4. Verify cleared
        updated_challans = asyncio.run(search_challans(res["plate"]))
        updated_c = [c for c in updated_challans if c["challan_number"] == res["challan_number"]][0]
        self.assertEqual(updated_c["payment_status"], "PAID")
        self.assertIn("BKASH-", updated_c["transaction_id"])

    def test_system_architecture_db_and_model_lab_endpoints(self):
        """Verify live backend architecture, SQLite inspector, and AI model lab endpoints."""
        arch = asyncio.run(get_system_architecture())
        self.assertGreaterEqual(arch["total_api_endpoints"], 20)
        self.assertIn("endpoints", arch)
        self.assertIn("fastapi", arch["runtime"])

        db_info = asyncio.run(inspect_sqlite_database(table="driving_licenses", limit=10))
        self.assertEqual(db_info["selected_table"], "driving_licenses")
        table_names = [t["name"] for t in db_info["tables"]]
        for expected_tbl in ("vehicles", "driving_licenses", "violations", "challans", "audit_logs"):
            self.assertIn(expected_tbl, table_names)
        self.assertGreater(len(db_info["rows"]), 0)

        lab = asyncio.run(get_model_lab_data())
        metrics = lab["metrics"]
        self.assertEqual(metrics["model"]["file"], "models/yolov5n.onnx")
        self.assertGreater(metrics["dataset"]["train_images"], 0)
        self.assertGreater(metrics["dataset"]["val_images"], 0)
        self.assertGreater(metrics["evaluation"]["mean_confidence"], 0.0)
        self.assertIn("train:", lab["data_yaml"])
        self.assertIn("YOLO", lab["train_script"])

if __name__ == "__main__":
    unittest.main()
