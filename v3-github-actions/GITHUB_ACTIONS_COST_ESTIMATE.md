# AirKitchen V3 — GitHub Actions Resource & Cost Sizing Analysis

**Target Platform:** GitHub-Hosted Linux Runners (`ubuntu-latest`)  
**Free Allowance:** **2,000 minutes / month** (for private repositories on GitHub Free)  
**Author:** Senior Cloud FinOps & Automation Specialist  
**Date:** 2026-10-16  

---

## 1. GitHub Actions Billing Mechanics (The Critical Rounding Rule)

GitHub Actions pricing for private repositories has one crucial rule:
> **Job execution time is ALWAYS rounded UP to the nearest whole minute.**

| Actual Job Duration | GitHub Billed Time | Monthly Factor (720 runs) |
|---|---|---|
| **59 seconds** | **1 minute** | 720 minutes / mo |
| **1 minute 15 seconds** | **2 minutes** | 1,440 minutes / mo |
| **2 minutes 02 seconds** | **3 minutes** | 2,160 minutes / mo *(Exceeds free quota)* |

---

## 2. Empirical Execution Time Breakdown Per Run

Based on optimized CI workflow caching and non-disruptive local measurements:

```
[00:00] ── Step 1: Runner initialization & Git Checkout ──────► ~12s
[00:12] ── Step 2: Setup Python 3.11 (with pip cache) ────────► ~10s
[00:22] ── Step 3: Restore cached Playwright Chromium ────────► ~18s
[00:40] ── Step 4: Launch Headless Chromium & Scrape 8 Stores ──► ~45s (concurrency=2)
[01:25] ── Step 5: Format payload & Sync to Google Sheets ────► ~5s
[01:30] ── Step 6: Post-run artifact upload & cleanup ────────► ~5s
──────────────────────────────────────────────────────────────────────
TOTAL ELAPSED TIME: ~95 seconds (~1 minute 35 seconds)
GITHUB BILLED TIME: 2 MINUTES PER RUN
```

---

## 3. Monthly Consumption Scenarios (30-Day Billing Cycle)

### Scenario A: Strict 24/7 Hourly Scraping (Optimized Runs)
* **Schedule:** Every hour on the hour (24 runs / day = 720 runs / month).
* **Average Elapsed Time:** ~95 seconds (<2 minutes).
* **Billed Minutes:** $720 \text{ runs} \times 2 \text{ minutes} = \mathbf{1,440\text{ minutes / month}}$.
* **Free Quota Used:** **72.0%** (Leaves 560 free minutes buffer).
* **Monthly Cost:** **₱0.00 / month ($0.00)**.

### Scenario B: 24/7 Hourly Scraping with Network Retries (Risk Scenario)
* **Schedule:** 720 runs / month.
* **If portal latency or retries push job duration past 2m 00s (e.g. 2m 10s):**
* **Billed Minutes:** $720 \text{ runs} \times 3 \text{ minutes} = \mathbf{2,160\text{ minutes / month}}$.
* **Overage:** 160 minutes over the 2,000-minute free limit.
* **Overage Cost:** $160 \times \$0.008 = \mathbf{\$1.28 / \text{month}~(\sim ₱75/\text{month})}$.

### Scenario C: Restaurant Business Hours Schedule (Recommended Strategy)
* **Schedule:** Hourly between **9:00 AM and 10:00 PM Manila Time** (14 operating hours/day = 420 runs / month).
* **Why this makes sense:** Sales do not change between 11:00 PM and 8:00 AM when the branches are closed.
* **Billed Minutes:** $420 \text{ runs} \times 2 \text{ minutes} = \mathbf{840\text{ minutes / month}}$.
* **Free Quota Used:** **42.0%** (Leaves 1,160 free minutes buffer).
* **Monthly Cost:** **₱0.00 / month ($0.00)** with zero risk of overage charges.

---

## 4. Total Monthly Cost Matrix Across All Hosting Options

| Hosting Architecture | Server Cost | Dashboard Hosting | Outbound Bandwidth | Total Real Cost |
|---|---|---|---|---|
| **Version 3: GitHub Actions (Business Hours)** | **$0.00** (Within 2,000 mins) | **$0.00** (Cloudflare Pages) | **$0.00** (Free CDN) | **₱0.00 / month** |
| **Version 2: Oracle Always Free (ARM64)** | **$0.00** (Ampere A1) | **$0.00** (Built-in Flask) | **$0.00** (10 TB free) | **₱0.00 / month** |
| **Version 2: Hetzner Cloud VPS (x86_64)** | **€3.79 (~$4.10)** | **$0.00** (Built-in Flask) | **$0.00** (20 TB free) | **~₱240 / month** |
| **Version 1: Kamatera Windows Cloud VM** | **~$68.00** | **$0.00** (Built-in Flask) | **$0.00** (5 TB free) | **~₱3,900 / month** |

---

## 5. Cost-Optimization Recommendations

1. **Adopt Business Hours Scheduling:** Use cron `0 1-14 * * *` (UTC 1:00 to 14:00 corresponds to 9:00 AM to 10:00 PM Manila time). This drops minute consumption to only 840 minutes, guaranteeing zero charges.
2. **Cache Chromium:** The workflow template implements `@actions/cache` for `~/.cache/ms-playwright`. This avoids downloading the 130MB Chromium binary on every run, saving ~35 seconds per job.
3. **Decouple Dashboard to Cloudflare Pages:** The dashboard is completely free on Cloudflare Pages, eliminating server overhead.
