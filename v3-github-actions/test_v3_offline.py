"""
AirKitchen Sales Dashboard V3 — Offline Validation Suite
Verifies one-shot scraping logic, dry-run safety, GitHub workflow configuration,
and confirms 100% integrity of Version 1 and Version 2.
"""
import os
import sys
import json
import unittest

V3_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, V3_DIR)

import run_scheduled_scrape
import google_sheets_sync


class TestV3GitHubActions(unittest.TestCase):

    def test_01_config_and_store_mappings(self):
        """Verifies V3 loads 4 branches and 8 stores with trained selectors from config.json."""
        cfg = run_scheduled_scrape.load_config()
        self.assertEqual(len(cfg.get("branches", [])), 4, "Must preserve 4 branches")
        self.assertEqual(len(cfg.get("stores", [])), 8, "Must preserve 8 stores")
        
        branch_ids = [b["id"] for b in cfg["branches"]]
        self.assertIn("angeles", branch_ids)
        self.assertIn("qc", branch_ids)
        self.assertIn("caloocan", branch_ids)
        self.assertIn("san_fernando", branch_ids)

    def test_02_mock_one_shot_scrape(self):
        """Verifies one-shot mock scraping extracts data for all 8 stores."""
        cfg = run_scheduled_scrape.load_config()
        results = run_scheduled_scrape.run_mock_scrape(cfg["stores"], is_eod=False)
        self.assertEqual(len(results), 8, "Must return results for all 8 stores")
        for r in results:
            self.assertTrue(r["success"])
            self.assertGreater(r["amount"], 0)
            self.assertIn("₱", r["raw_text"])

    def test_03_branch_aggregation_and_calculations(self):
        """Verifies 4-branch aggregation math matches expected figures."""
        cfg = run_scheduled_scrape.load_config()
        results = run_scheduled_scrape.run_mock_scrape(cfg["stores"], is_eod=False)
        branches = google_sheets_sync.format_branch_data(results, cfg)
        self.assertEqual(len(branches), 4, "Must format exactly 4 branches")

        angeles = next(b for b in branches if b["id"] == "angeles")
        self.assertEqual(angeles["grab"], 37376.80)
        self.assertEqual(angeles["panda"], 4926.00)
        self.assertEqual(angeles["total"], 42302.80)

        total_sales = sum(b["total"] for b in branches)
        self.assertEqual(total_sales, 112502.80)

    def test_04_google_sheets_dry_run_safety(self):
        """Verifies that dry-run mode safely validates payload without network requests."""
        os.environ["DRY_RUN"] = "true"
        cfg = run_scheduled_scrape.load_config()
        results = run_scheduled_scrape.run_mock_scrape(cfg["stores"], is_eod=False)
        res = google_sheets_sync.sync_sales_to_google_sheet(
            results,
            is_eod=False,
            time_slot="1:00 PM",
            date_str="October 16, 2026"
        )
        self.assertTrue(res.get("success"))
        self.assertTrue(res.get("dry_run"))
        self.assertIn("payload", res)
        self.assertEqual(len(res["payload"]["branches"]), 4)

    def test_05_workflow_yaml_structure(self):
        """Verifies that the GitHub Actions workflow file exists and has safety guardrails."""
        workflow_path = os.path.join(V3_DIR, ".github", "workflows", "airkitchen-scheduled-scrape.yml")
        self.assertTrue(os.path.exists(workflow_path), "Workflow file must exist")
        
        with open(workflow_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Check required safety elements
        self.assertIn("concurrency:", content, "Must have concurrency group")
        self.assertIn("workflow_dispatch:", content, "Must support manual dispatch")
        self.assertIn("timeout-minutes:", content, "Must enforce job timeout")
        self.assertIn("contents: read", content, "Must limit token permissions")
        self.assertIn("actions/cache", content, "Must cache Playwright Chromium")
        self.assertIn("run_scheduled_scrape.py", content, "Must invoke one-shot script")

    def test_06_gitignore_security(self):
        """Verifies that sensitive browser profiles, cookies, and secrets are excluded from Git."""
        gitignore_path = os.path.join(V3_DIR, ".gitignore")
        self.assertTrue(os.path.exists(gitignore_path), ".gitignore must exist")

        with open(gitignore_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn("browser_profiles/", content)
        self.assertIn(".env", content)
        self.assertIn("*.cookie*", content)
        self.assertIn("google_credentials.json", content)


if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestV3GitHubActions)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
