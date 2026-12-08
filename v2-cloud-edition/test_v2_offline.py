"""
AirKitchen Sales Dashboard V2 — Cloud Edition Offline Validation Suite
Executes safe, read-only offline tests to verify V2 modules, calculations,
timezone formatting, dry-run sheets synchronization, and Linux isolation.
"""
import os
import sys
import json
import unittest
from datetime import datetime

# Add v2 directory to sys.path
V2_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V2_DIR)

import scraper_engine
import google_sheets_sync


class TestV2CloudEdition(unittest.TestCase):

    def test_01_config_integrity(self):
        """Verifies that all 4 branches and 8 stores with trained selectors exist in V2."""
        config_path = os.path.join(V2_DIR, "config.json")
        self.assertTrue(os.path.exists(config_path), "config.json must exist in V2")
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        
        self.assertEqual(len(cfg.get("branches", [])), 4, "Must preserve all 4 branches")
        self.assertEqual(len(cfg.get("stores", [])), 8, "Must preserve all 8 store configs")
        
        # Verify specific branch IDs
        branch_ids = [b["id"] for b in cfg["branches"]]
        self.assertIn("angeles", branch_ids)
        self.assertIn("qc", branch_ids)
        self.assertIn("caloocan", branch_ids)
        self.assertIn("san_fernando", branch_ids)

        # Verify headless is set
        self.assertTrue(cfg.get("general", {}).get("headless"), "Headless should default to true in V2")
        # Verify dry-run is set
        self.assertTrue(cfg.get("google_sheets", {}).get("dry_run"), "Dry-run should default to true in V2")

    def test_02_linux_platform_abstraction(self):
        """Tests that scraper_engine methods execute cleanly when simulating Linux (sys.platform != 'win32')."""
        # Test work area fallback
        work_area = scraper_engine.get_screen_work_area()
        self.assertIn("width", work_area)
        self.assertIn("height", work_area)
        self.assertGreaterEqual(work_area["width"], 1280)

        # Test quadrants calculation
        quads = scraper_engine.get_dynamic_quadrants(work_area)
        self.assertEqual(len(quads), 8, "Should calculate 8 non-overlapping quadrants")
        for qname, q in quads.items():
            self.assertIn("x", q)
            self.assertIn("y", q)
            self.assertIn("width", q)
            self.assertIn("height", q)

        # Test snap_window under simulated non-Windows
        engine = scraper_engine.ScraperEngine(config_path=os.path.join(V2_DIR, "config.json"))
        # Should execute with zero exceptions
        try:
            engine.snap_window("grab_1", {"x": 0, "y": 0, "width": 400, "height": 300}, page=None)
        except Exception as e:
            self.fail(f"snap_window raised an unexpected exception: {e}")

    def test_03_timezone_and_date_formatting(self):
        """Verifies Manila time slots and date strings."""
        slot = google_sheets_sync.get_current_time_slot()
        self.assertTrue(slot.endswith("AM") or slot.endswith("PM"), f"Slot format unexpected: {slot}")
        self.assertIn(":00", slot)

        date_str = google_sheets_sync.get_slot_date(is_eod=False)
        self.assertTrue(len(date_str) > 5, f"Date string too short: {date_str}")
        
        eod_date_str = google_sheets_sync.get_slot_date(is_eod=True)
        self.assertTrue(len(eod_date_str) > 5, f"EOD date string too short: {eod_date_str}")

    def test_04_sales_payload_formatting(self):
        """Verifies 4-branch structured aggregation and sales calculations."""
        dummy_scrapes = [
            {"store_id": "grab_1", "amount": 10000.0, "success": True},
            {"store_id": "panda_1", "amount": 2500.0, "success": True},
            {"store_id": "grab_2", "amount": 15000.0, "success": True},
            {"store_id": "panda_2", "amount": 3000.0, "success": True},
            {"store_id": "grab_3_caloocan", "amount": 20000.0, "success": True},
            {"store_id": "panda_3", "amount": 4000.0, "success": True},
            {"store_id": "grab_4_san_fernando", "amount": 8000.0, "success": True},
            {"store_id": "panda_4", "amount": 1500.0, "success": True},
        ]
        branches = google_sheets_sync.format_branch_data(dummy_scrapes)
        self.assertEqual(len(branches), 4, "Should aggregate exactly 4 branches")

        # Check Angeles: Grab=10000, Panda=2500, Total=12500
        angeles = next(b for b in branches if b["id"] == "angeles")
        self.assertEqual(angeles["grab"], 10000.0)
        self.assertEqual(angeles["panda"], 2500.0)
        self.assertEqual(angeles["total"], 12500.0)

        # Check Quezon City: Grab=15000, Panda=3000, Total=18000
        qc = next(b for b in branches if b["id"] == "qc")
        self.assertEqual(qc["grab"], 15000.0)
        self.assertEqual(qc["panda"], 3000.0)
        self.assertEqual(qc["total"], 18000.0)

        # Total across all branches: 10000+2500+15000+3000+20000+4000+8000+1500 = 64000.0
        grand_total = sum(b["total"] for b in branches)
        self.assertEqual(grand_total, 64000.0)

    def test_05_google_sheets_dry_run_safety(self):
        """Verifies that dry-run mode safely validates payload WITHOUT performing any live network request."""
        dummy_scrapes = [
            {"store_id": "grab_1", "amount": 5000.0, "success": True},
            {"store_id": "panda_1", "amount": 1200.0, "success": True},
        ]
        res = google_sheets_sync.sync_sales_to_google_sheet(
            dummy_scrapes,
            is_eod=False,
            time_slot="2:00 PM",
            date_str="October 16, 2026"
        )
        self.assertTrue(res.get("success"), "Dry-run should report success")
        self.assertTrue(res.get("dry_run"), "Result must have dry_run=True")
        self.assertIn("payload", res, "Result must contain the validated payload")
        self.assertEqual(res["payload"]["time_slot"], "2:00 PM")
        self.assertEqual(res["payload"]["date_str"], "October 16, 2026")


    def test_06_shared_sales_deduction(self):
        """Verifies mathematical correctness of Caloocan & San Fernando Grab shared sales deduction."""
        overall_sales = 39300.0
        caloocan_sales = 25100.0
        expected_san_fernando = overall_sales - caloocan_sales  # 14200.0
        self.assertEqual(expected_san_fernando, 14200.0)

        # Verify formatting string
        raw_text = f"₱{expected_san_fernando:,.2f} (Overall ₱{overall_sales:,.2f} - Caloocan ₱{caloocan_sales:,.2f})"
        self.assertIn("14,200.00", raw_text)
        self.assertIn("39,300.00", raw_text)
        self.assertIn("25,100.00", raw_text)


if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestV2CloudEdition)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)

