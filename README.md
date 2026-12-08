# Multi-Branch Delivery Sales Scraper & Real-Time Executive Dashboard

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-Browser%20Automation-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-SSE%20Dashboard-000000?style=for-the-badge&logo=flask&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Cloud%20Edition-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-Serverless%20V3-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)
![Cloudflare](https://img.shields.io/badge/Cloudflare-Tunnel%20%26%20Pages-F38020?style=for-the-badge&logo=cloudflare&logoColor=white)

An end-to-end **real-time sales monitoring, browser automation, and reporting platform** built to aggregate live and End-of-Day (EOD) revenue across **4 multi-city cloud kitchen hubs (8 GrabFood & Foodpanda merchant portals)**, stream live metrics to an executive dashboard, and automatically synchronize hourly/EOD figures to **Google Sheets**.

This repository also demonstrates full architectural evolution from a **Windows desktop operations station (V1)** to a **containerized Linux/ARM64 cloud service (V2)** and a **serverless GitHub Actions + Cloudflare Pages pipeline (V3)**.

---

> **Showcase repository.** This is a cleaned public copy of a system used in daily operations. Real sales records, store links, webhook URLs and credentials were removed, and the screenshots use **fictional hubs and sample sales figures**. The production version is kept private.

## Screenshots

**Operator dashboard: live sales per hub, scheduled auto-scraping and activity log**
![Operator dashboard](docs/screenshots/01-sales-scraper-operator-dashboard.png)

**Read-only executive viewer, shareable over HTTPS**
![Executive viewer](docs/screenshots/02-sales-scraper-executive-viewer.png)

| Mobile view: yesterday's end-of-day totals | Settings: intervals, retries and Google Sheets sync |
| :---: | :---: |
| ![Mobile EOD](docs/screenshots/03-sales-scraper-viewer-mobile-eod.png) | ![Settings](docs/screenshots/04-sales-scraper-settings.png) |

---

## Problem & Solution

Multi-branch food delivery operators lack a unified real-time sales view across separate **GrabFood** and **Foodpanda** merchant portals—requiring staff to manually log into 8 separate accounts, calculate shared-account branch splits, and type hourly updates into spreadsheets.

This system solves that end-to-end:
- **Persistent Multi-Context Automation:** Runs 8 isolated Playwright browser profiles (4 Grab + 4 Foodpanda) with saved login sessions and interactive point-and-click selector training when portal UIs change.
- **Automated Branch Reconciliation:** Computes per-branch totals, grand totals, and shared-portal deductions automatically (e.g., deriving a sub-branch's Grab sales from an overall merchant portal total minus a sibling branch).
- **Live Executive Visibility:** Streams incremental scrape updates and logs via **Server-Sent Events (SSE)** to an operator control panel and a read-only **Executive Viewer (`/viewer`)**, shareable securely over HTTPS via **Cloudflare Tunnel**.
- **Hands-Free Google Sheets Sync:** A background watcher daemon detects completed live and EOD scrapes and pushes structured rows to Google Sheets via a Google Apps Script webhook.

---

## Key Features

### Real-Time Scraping Engine (`scraper_engine.py`)
- **8 Isolated Browser Profiles:** Persistent Chromium contexts (`browser_profiles/`) preserve logins across restarts without re-authenticating every cycle.
- **Stationary 2×4 Desktop Grid Tiling (V1 Windows):** Uses Win32 APIs (`ctypes.windll.user32`) to detect the usable work area excluding the taskbar and lock 4 Grab windows (top row) and 4 Foodpanda windows (bottom row) into non-overlapping quadrants.
- **Interactive Selector Training:** Built-in UI tools (`Train Single`, `Train EOD`, `Train Multi`, `Train CSV Export`) allow operators to point-and-click on live DOM elements to update CSS selectors in `config.json` without touching code.
- **Live & EOD (Yesterday) Workflows:** Automatically resolves dynamic date ranges for Grab finance URLs and persists yesterday's finalized EOD figures (`eod_yesterday.json`) alongside live intraday totals.
- **Safe Cancellation & Retry Handling:** Supports immediate mid-scrape cancellation (`Stop Scraping`), zero-value retry guards, and per-store or per-branch targeted scraping.

### Live Web Dashboard & Executive Viewer (`web_app.py`, `web/`)
- **Operator Control Center (`/`):** Launch/tile browsers, toggle scheduled auto-scraping with live countdowns, trigger individual or full-fleet scrapes, inspect real-time logs over SSE (`/api/events`), and export `sales_records.csv` / `sales_records.txt`.
- **Read-Only Executive Viewer (`/viewer`, `/boss`):** Clean, mobile-friendly dashboard backed by live SSE + static `sales_feed.json` snapshots, featuring light/dark themes and zero destructive controls.
- **One-Click Public HTTPS Sharing (`start_public_live_tunnel.bat`):** Automatically downloads/launches `cloudflared` to expose the local `/viewer` dashboard over a secure Cloudflare Tunnel URL.

### Automated Google Sheets Integration (`sheets_watcher.py`, `google_sheets_sync.py`, `google_apps_script.js`)
- **Background Auto-Sync Daemon:** Polls `/api/status` and triggers automatic Google Sheets updates whenever a new hourly live scrape or EOD scrape completes.
- **Isolated Test & Promotion Workflow:** Includes a dedicated test environment (`test_web_app.py`, `test_config.json`, `test_app.bat`) and `promote_test_to_live.bat` for safe changes before deploying to live operations.

---

## Multi-Version Architecture Evolution

This repository includes three complete deployment architectures evaluated and built for different operational and cost constraints:

| Edition | Directory | Runtime Environment | Highlights |
| :--- | :--- | :--- | :--- |
| **V1 — Desktop Ops Station** | Root (`/`) | Windows 10/11 Desktop / Server | Headed 2×4 tiled Playwright browsers, Flask + SSE UI, Win32 tiling, Cloudflare Tunnel, live Google Sheets watcher |
| **V2 — Cloud Edition** | [`v2-cloud-edition/`](v2-cloud-edition/) | Linux VPS / Docker / Oracle Cloud ARM64 | Cross-platform headless Chromium, `Dockerfile` + `docker-compose.yml`, `systemd` service, `/api/health` endpoint, dry-run protection, offline test suite (`test_v2_offline.py`) |
| **V3 — Serverless Pipeline** | [`v3-github-actions/`](v3-github-actions/) | GitHub Actions + Cloudflare Pages | Scheduled workflow (`airkitchen-scheduled-scrape.yml`), mock/dry-run modes, static edge dashboard on Cloudflare Pages protected by Cloudflare Access |
| **Cloud Readiness Docs** | [`cloud-deployment/`](cloud-deployment/) | Architecture & Ops Documentation | Cost estimates, provider comparison, risk assessment, security checklist, migration & rollback guides |

---

## System Architecture

```mermaid
flowchart TB
    subgraph Automation["Playwright Multi-Context Engine"]
        G["4x GrabFood Merchant Contexts"]
        P["4x Foodpanda Partner Contexts"]
    end

    G --> E["Scraper Engine & Branch Aggregator"]
    P --> E

    E -->|"SSE Stream / REST API"| F["Flask Web Server (web_app.py)"]
    E -->|"CSV / TXT / JSON"| S["Local Persistence (sales_records, eod_yesterday, sales_feed.json)"]

    F --> OP["Operator Dashboard (/)"]
    F -->|"Cloudflare Tunnel"| EX["Executive Viewer (/viewer)"]

    F -->|"/api/status"| W["Sheets Watcher Daemon (sheets_watcher.py)"]
    W -->|"Webhook POST"| GS["Google Apps Script → Google Sheets"]
```

### Branch Aggregation Logic
- **Per-Branch Total:** `Branch Sales = Branch Grab + Branch Foodpanda`
- **Shared Account Deduction:** Supports derived branch calculations (`Derived Branch Grab = Overall Portal Total - Sibling Branch Grab`)
- **Grand Total:** Sum of all consolidated branch totals across both delivery platforms

---

## Tech Stack

| Category | Technologies |
| :--- | :--- |
| **Backend & Automation** | Python 3.10+, Playwright (Chromium persistent contexts), Flask, Requests |
| **Frontend & Realtime** | Vanilla HTML5 / CSS3 / JavaScript, Server-Sent Events (SSE) |
| **Integrations** | Google Apps Script Webhooks, Google Sheets, Cloudflare Tunnel (`cloudflared`), Cloudflare Pages |
| **DevOps & Cloud** | Docker, Docker Compose, systemd, GitHub Actions (`ubuntu-latest`), Win32 `ctypes` |

---

## Project Structure

```text
Web-scrapping/
├── web_app.py                  # Flask server, REST API, SSE broadcaster & task queue
├── scraper_engine.py           # Playwright automation engine, Win32 2x4 tiling & training flows
├── sheets_watcher.py           # Background daemon for automatic hourly & EOD Google Sheets sync
├── google_sheets_sync.py       # Google Sheets webhook client & payload formatter
├── google_apps_script.js       # Apps Script receiver for hourly and EOD sheet tables
├── gui_app.py                  # Desktop GUI entry point
├── test_web_app.py             # Isolated test server for safe pre-production validation
├── config.json                 # Branch definitions, store URLs, selectors & intervals
├── web/                        # Operator UI (index.html/app.js) & Executive Viewer (viewer.html/viewer.js)
├── start_app.bat               # Launches Sheets watcher daemon + Flask dashboard
├── start_public_live_tunnel.bat# Exposes /viewer over HTTPS via Cloudflare Tunnel
├── cloud-deployment/           # Cloud architecture, cost, risk, security & migration guides
├── v2-cloud-edition/           # Containerized Linux/ARM64 headless edition (Docker + systemd)
└── v3-github-actions/          # Serverless GitHub Actions workflow + Cloudflare Pages bundle
```

---

## Quick Start

### V1 — Local Windows Dashboard
1. **Clone the repository**
   ```bash
   git clone https://github.com/notmhyk/Web-scrapping.git
   cd Web-scrapping
   ```
2. **Install dependencies & Playwright Chromium**
   ```bash
   pip install flask playwright requests python-dotenv
   playwright install chromium
   ```
3. **Configure branches & webhook**
   - Update `config.json` with your merchant portal URLs, branch definitions, and Google Sheets webhook settings.
4. **Launch the dashboard & background Sheets watcher**
   ```bash
   # Windows one-click launcher
   start_app.bat

   # Or run manually
   python web_app.py
   ```
5. **Open the UI**
   - Operator Control Panel: `http://localhost:5000`
   - Read-Only Executive Viewer: `http://localhost:5000/viewer`
6. **Initial Setup in the Dashboard**
   - Click **Launch All 8 Browsers** (automatically tiles 4 Grab + 4 Foodpanda windows).
   - Sign in once per browser profile (sessions persist locally in `browser_profiles/`).
   - Use **Train** on any store if portal selectors need updating.
   - Click **Scrape All** or enable **Auto-Scrape** for continuous real-time updates.

### V2 — Docker / Linux Cloud Edition
```bash
cd v2-cloud-edition
python test_v2_offline.py   # Run 6 offline validation suites
docker compose up -d        # Start containerized headless scraper & dashboard
```
See [`v2-cloud-edition/README.md`](v2-cloud-edition/README.md) and [`v2-cloud-edition/DEPLOYMENT_GUIDE_V2.md`](v2-cloud-edition/DEPLOYMENT_GUIDE_V2.md) for full Linux/Oracle Cloud ARM64 instructions.

### V3 — Serverless GitHub Actions + Cloudflare Pages
See [`v3-github-actions/GITHUB_ACTIONS_DEPLOYMENT_GUIDE.md`](v3-github-actions/GITHUB_ACTIONS_DEPLOYMENT_GUIDE.md) for setting up repository secrets, mock/dry-run workflow dispatch, and Cloudflare Pages deployment.

---

## Security & Operational Notes
- Browser session folders (`browser_profiles/`), `.env` secrets, logs, and local binaries (`cloudflared.exe`) are excluded via `.gitignore`.
- Use `.env.example` templates in `cloud-deployment/`, `v2-cloud-edition/`, and `v3-github-actions/` for environment-specific secrets and webhook URLs.


## Author

**John Mhyk A. Magdangal** · [github.com/notmhyk](https://github.com/notmhyk)
