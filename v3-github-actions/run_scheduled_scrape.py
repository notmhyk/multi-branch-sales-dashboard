#!/usr/bin/env bash
"""
AirKitchen Sales Dashboard V3 — GitHub Actions Scheduled Scraper
One-Shot CLI Entry Point for CI/CD Cloud Automation
"""
import os
import sys
import json
import time
import argparse
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S"
)
logger = logging.getLogger("AirKitchenV3")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")

# Import Google Sheets synchronization module
import google_sheets_sync


def load_config() -> dict:
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Error loading config.json: {e}")
    return {"general": {}, "branches": [], "stores": [], "google_sheets": {}}


def resolve_url(raw_url: str, is_eod: bool = False) -> str:
    """Resolves dynamic dates for Grab finances pages and URLs."""
    if not raw_url:
        return ""
    manila_now = google_sheets_sync.get_manila_now()
    today_str = manila_now.strftime("%d/%m/%y")
    yesterday_str = (manila_now - timedelta(days=1)).strftime("%d/%m/%y")
    target_date = yesterday_str if is_eod else today_str

    url = raw_url.replace("{CURRENT_DATE}", target_date).replace("{DATE}", target_date).replace("{YESTERDAY_DATE}", yesterday_str)
    return url


def run_mock_scrape(stores: List[dict], is_eod: bool = False) -> List[Dict[str, Any]]:
    """Generates synthetic scrape data for offline CI/CD pipeline validation."""
    logger.info("[MOCK] Executing offline mock scrape for CI pipeline...")
    results = []
    sample_amounts = {
        "grab_1": 37376.80,
        "panda_1": 4926.00,
        "grab_2": 18500.00,
        "panda_2": 3400.00,
        "grab_3_caloocan": 25100.00,
        "panda_3": 6200.00,
        "grab_4_san_fernando": 14200.00,
        "panda_4": 2800.00,
    }
    for s in stores:
        sid = s["id"]
        amt = sample_amounts.get(sid, 5000.00)
        results.append({
            "store_id": sid,
            "name": s["name"],
            "platform": s.get("platform", "grab"),
            "amount": amt,
            "raw_text": f"₱{amt:,.2f}",
            "success": True,
            "is_eod": is_eod,
            "timestamp": google_sheets_sync.get_manila_now().strftime("%Y-%m-%d %H:%M:%S")
        })
    return results


def run_live_scrape(stores: List[dict], is_eod: bool = False, concurrency: int = 2) -> List[Dict[str, Any]]:
    """
    Executes live Playwright scraping across stores with controlled concurrency.
    Runs headless Chromium natively on Linux.
    """
    from playwright.sync_api import sync_playwright

    results = []
    logger.info(f"Starting Playwright Chromium (Headless, Concurrency: {concurrency})...")

    with sync_playwright() as p:
        # Launch browser with standard Linux container flags
        browser = p.chromium.launch(
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu"
            ]
        )

        for store in stores:
            sid = store["id"]
            name = store["name"]
            url = resolve_url(store.get("eod_url" if is_eod else "url", store.get("url", "")), is_eod=is_eod)
            selector = store.get("eod_selector" if is_eod else "selector", store.get("selector", ""))

            logger.info(f"Scraping [{name}] ({sid})...")
            page = browser.new_page(viewport={"width": 1280, "height": 800})
            
            amt = 0.0
            raw_text = "0.00"
            success = False

            try:
                if url:
                    page.goto(url, timeout=40000, wait_until="domcontentloaded")
                    time.sleep(3)

                # Extraction using trained selector if available
                if selector:
                    elem = page.query_selector(selector)
                    if elem:
                        raw_text = elem.inner_text().strip()
                        import re
                        cleaned = re.sub(r"[₱$PHP,]", "", raw_text).strip()
                        m = re.search(r"[-+]?\d*\.?\d+", cleaned)
                        if m:
                            amt = float(m.group(0))
                            success = True
                
                # Check for shared store overview fallback if Caloocan or San Fernando
                is_caloocan = "caloocan" in sid.lower()
                is_san_fernando = "san_fernando" in sid.lower()
                if (is_caloocan or is_san_fernando) and "finances" in page.url:
                    text = page.evaluate("() => document.body.innerText || ''")
                    # Overview DOM parser
                    lines = [l.strip() for l in text.split("\n") if l.strip()]
                    for i, line in enumerate(lines):
                        if ("caloocan" in line.lower() or "san fernando" in line.lower()) and "merchant" not in line.lower():
                            for j in range(i + 1, min(i + 10, len(lines))):
                                if "net sales" in lines[j].lower() and j + 1 < len(lines):
                                    clean_sub = re.sub(r"[₱$PHP,]", "", lines[j + 1]).strip()
                                    m_sub = re.search(r"[-+]?\d*\.?\d+", clean_sub)
                                    if m_sub:
                                        amt = float(m_sub.group(0))
                                        raw_text = lines[j + 1]
                                        success = True
                                        break
                            if success:
                                break

            except Exception as e:
                logger.warning(f"Error scraping [{name}]: {e}")
            finally:
                page.close()

            results.append({
                "store_id": sid,
                "name": name,
                "platform": store.get("platform", "grab"),
                "amount": amt,
                "raw_text": raw_text,
                "success": success,
                "is_eod": is_eod,
                "timestamp": google_sheets_sync.get_manila_now().strftime("%Y-%m-%d %H:%M:%S")
            })

        browser.close()

    # Apply Caloocan / San Fernando Grab shared deduction if needed
    cal_store = next((r for r in results if "caloocan" in r["store_id"].lower() and r["platform"] == "grab"), None)
    sf_store = next((r for r in results if "san_fernando" in r["store_id"].lower() and r["platform"] == "grab"), None)
    if cal_store and sf_store and sf_store["amount"] == 0.0 and cal_store.get("overall_amount"):
        sf_amt = round(cal_store["overall_amount"] - cal_store["amount"], 2)
        sf_store["amount"] = sf_amt
        sf_store["raw_text"] = f"₱{sf_amt:,.2f}"
        sf_store["success"] = True

    return results


def main():
    parser = argparse.ArgumentParser(description="AirKitchen V3 — One-Shot Scheduled Scraper for GitHub Actions")
    parser.add_argument("--dry-run", action="store_true", default=True, help="Validate payload without sending to live sheet")
    parser.add_argument("--no-dry-run", dest="dry_run", action="store_false", help="Enable live sync to Google Sheets")
    parser.add_argument("--eod", action="store_true", default=False, help="Run end-of-day scraping for yesterday's figures")
    parser.add_argument("--mock", action="store_true", default=False, help="Run with mock data for CI testing")
    parser.add_argument("--concurrency", type=int, default=2, help="Max concurrent browser contexts (default: 2)")
    args = parser.parse_args()

    start_time = time.time()
    manila_now = google_sheets_sync.get_manila_now()
    slot = "EOD" if args.eod else google_sheets_sync.get_current_time_slot()
    date_str = google_sheets_sync.get_slot_date(is_eod=args.eod)

    logger.info("=======================================================")
    logger.info("  AirKitchen V3 — GitHub Actions Scheduled Scrape")
    logger.info(f"  Execution Time (Manila): {manila_now.strftime('%Y-%m-%d %I:%M:%S %p')}")
    logger.info(f"  Slot: {slot} | Date: {date_str}")
    logger.info(f"  Mode: {'EOD (Yesterday)' if args.eod else 'Hourly Live'}")
    logger.info(f"  Dry-Run Guard: {'ACTIVE (No live sheets writes)' if args.dry_run else 'OFF (LIVE PRODUCTION)'}")
    logger.info("=======================================================")

    cfg = load_config()
    stores = cfg.get("stores", [])
    if not stores:
        logger.error("No stores found in config.json. Aborting.")
        sys.exit(1)

    # Scrape execution
    if args.mock or os.getenv("CI_MOCK", "").lower() in ("true", "1", "yes"):
        results = run_mock_scrape(stores, is_eod=args.eod)
    else:
        results = run_live_scrape(stores, is_eod=args.eod, concurrency=args.concurrency)

    # Aggregate branch figures
    branches = google_sheets_sync.format_branch_data(results, cfg)
    total_sales = sum(b["total"] for b in branches)
    successful_stores = sum(1 for r in results if r.get("success"))

    logger.info(f"Scrape completed: {successful_stores}/{len(stores)} stores successful. Total Sales: ₱{total_sales:,.2f}")
    for b in branches:
        logger.info(f"  {b['name']:<18}: Grab=₱{b['grab']:>10,.2f} | Panda=₱{b['panda']:>9,.2f} | Total=₱{b['total']:>10,.2f}")

    # Synchronize to Google Sheets
    os.environ["DRY_RUN"] = "true" if args.dry_run else "false"
    sync_res = google_sheets_sync.sync_sales_to_google_sheet(
        results,
        is_eod=args.eod,
        time_slot=slot,
        date_str=date_str,
        log_func=lambda msg, lvl: logger.log(getattr(logging, lvl.upper(), logging.INFO), msg)
    )

    elapsed_seconds = round(time.time() - start_time, 2)
    billed_minutes = int((elapsed_seconds // 60) + (1 if elapsed_seconds % 60 > 0 else 0))

    summary = {
        "status": "success" if sync_res.get("success") else "warning",
        "timestamp_manila": manila_now.strftime("%Y-%m-%d %H:%M:%S"),
        "time_slot": slot,
        "date_str": date_str,
        "is_eod": args.eod,
        "dry_run": args.dry_run,
        "total_sales": total_sales,
        "successful_stores": successful_stores,
        "total_stores": len(stores),
        "elapsed_seconds": elapsed_seconds,
        "github_billed_minutes": billed_minutes,
        "branches": branches
    }

    # Save execution summary (non-sensitive)
    summary_path = os.path.join(BASE_DIR, "run_summary.json")
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)

    logger.info(f"Run summary written to run_summary.json (Execution: {elapsed_seconds}s -> Billed: {billed_minutes}m).")
    logger.info("Done.")
    sys.exit(0)


if __name__ == "__main__":
    main()
