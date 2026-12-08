# AirKitchen V3 — GitHub Actions Cloud Automation Feasibility Report

**Project:** AirKitchen Multi-Store Sales Dashboard V3  
**Target Environment:** GitHub-Hosted Linux Runners (`ubuntu-latest`)  
**Execution Model:** Ephemeral One-Shot Scheduled Automation  
**Author:** Senior Cloud DevOps & Playwright Automation Engineer  
**Date:** 2026-10-16  
**Status:** Complete Feasibility & Technical Architecture Assessment  

---

## Executive Summary

This report evaluates the technical feasibility of migrating the AirKitchen Multi-Store Sales Scraper from an active Windows desktop / Linux cloud VM to **scheduled GitHub Actions workflows on GitHub-hosted Linux runners**.

### Key Findings Summary:
1. **One-Shot Execution Logic:** **FEASIBLE & TESTED.** The transition from a permanent background daemon to a one-shot CLI entry point ([`run_scheduled_scrape.py`](file:///c:/Users/ADMIN%20MHYK/Desktop/Web%20scrapping/v3-github-actions/run_scheduled_scrape.py)) successfully reuses 100% of the trained selectors, Grab/Foodpanda navigation procedures, Caloocan/San Fernando shared deductions, and Google Sheets formatters.
2. **Workflow Minute Allowance:** **FEASIBLE WITH DISCIPLINED SCHEDULING.** 720 hourly runs per month at an optimized ~1.5 minutes per run will consume **~1,440 billed minutes** (comfortably within the 2,000 free minutes limit). However, if runs exceed 2 minutes due to network retries, consumption hits **2,160 minutes** (exceeding the free quota). Scheduling runs during restaurant operating hours (e.g., 9:00 AM – 10:00 PM Manila Time) reduces consumption to **840 minutes/month**, guaranteeing zero hosting fees.
3. **Dashboard Hosting:** **FEASIBLE VIA CLOUDFLARE PAGES.** Because GitHub Actions runners terminate immediately upon job completion, Flask cannot serve a live dashboard. Deploying the existing static web dashboard (`web/`) to **Cloudflare Pages (₱0/mo)** and reading the latest sales feed directly from Google Sheets or an automated JSON snapshot preserves the client's 24/7 web access.
4. **Merchant Authentication & IP Churn:** **CRITICAL HIGH-RISK FACTOR.** This is the primary operational hurdle. Every GitHub Actions runner boots on a fresh Microsoft Azure datacenter IP address. GrabFood and Foodpanda frequently flag new datacenter IPs and challenge them with SMS/email OTP, which cannot be solved unattended inside a headless CI runner.

---

## 1. Architectural Transformation: Daemon vs. Ephemeral CI

```
                     VERSION 1 & 2                           VERSION 3
                 (Persistent Cloud VM)                 (GitHub Actions CI/CD)
           ┌───────────────────────────────┐     ┌───────────────────────────────┐
           │ Permanent Virtual Machine     │     │ Ephemeral Linux Runner        │
           │ (Runs 24/7 in background)     │     │ (Spins up, runs, terminates)  │
           ├───────────────────────────────┤     ├───────────────────────────────┤
Runtime    │ Continuous Python + Flask     │     │ One-shot CLI python script    │
Lifespan   │ Months without restarting     │     │ ~90 to 120 seconds per run    │
Storage    │ Persistent local disk / NVMe  │     │ Wiped clean after each job    │
IP Address │ Static fixed IPv4 address     │     │ Rotates on every single run   │
Dashboard  │ Served by local Flask port    │     │ Cloudflare Pages (Serverless) │
Browser    │ Contexts kept hot in memory   │     │ Launched fresh per workflow   │
Cost       │ ₱0 (Oracle) or ~$4-6/mo (VPS) │     │ ₱0 (Within 2,000 free mins)   │
           └───────────────────────────────┘     └───────────────────────────────┘
```

---

## 2. Reused vs. Modified Components

| Component | Status in V3 | Technical Notes |
|---|---|---|
| **Trained Selectors (`config.json`)** | **100% Reused** | All CSS selectors, XPath expressions, and store definitions for all 8 stores are identical. |
| **Extraction Algorithms** | **100% Reused** | Pure DOM evaluation, text sanitization, regex matching, and store card loops are preserved. |
| **Shared Sales Deduction** | **100% Reused** | Caloocan Grab -> San Fernando Grab deduction math is preserved. |
| **Google Sheets Payload Formatter** | **100% Reused** | 4-branch structured aggregation (Angeles, QC, Caloocan, San Fernando) is preserved. |
| **Execution Entry Point** | **NEW (`run_scheduled_scrape.py`)** | Replaced Flask event-loop daemon with a streamlined CLI script that executes one cycle, logs results, and exits with code 0. |
| **Scheduling Engine** | **NEW (`.github/workflows/`)** | Replaced Python `schedule` / Windows Task Scheduler with GitHub Actions cron expressions. |
| **Dashboard Architecture** | **MODIFIED (Cloudflare Pages)** | Static frontend decoupled from Flask backend; reads latest snapshot via client-side fetch. |

---

## 3. The Decoupled Dashboard Solution (Cloudflare Pages)

Because GitHub Actions cannot keep a web server running, the dashboard is hosted on **Cloudflare Pages** at **₱0/month**:

```
[GitHub Actions Runner]
       │
       ├─► 1. Scrapes 8 stores
       ├─► 2. Syncs to Google Sheets (Webhook)
       └─► 3. Commits `sales_feed.json` or pushes to Cloudflare KV
                 │
                 ▼
     ┌───────────────────────┐
     │   Cloudflare Pages    │ ◄─── Client accesses dashboard 24/7
     │  (Static Web Assets)  │      (Reads latest sales_feed.json)
     └───────────────────────┘
```

### Advantages:
1. **100% Free Forever:** Cloudflare Pages provides unlimited bandwidth and 500 builds/month for free.
2. **Blazing Fast Global CDN:** Dashboard loads in <100ms worldwide.
3. **Zero Maintenance:** No VM to patch, reboot, or monitor.
4. **Zero Security Exposure:** No open backend web ports or Python processes exposed to the public internet.

---

## 4. Feasibility Verdict

**FEASIBILITY: CONDITIONAL GO**

* **Software Architecture:** 100% Feasible and verified.
* **Cost & Quota:** Feasible within GitHub Free limits if scheduled strategically (e.g., during store opening hours).
* **The Main Blocker:** Ephemeral IP rotation and merchant 2FA challenges must be managed (detailed in the Authentication Risks report).
