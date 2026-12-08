# Cloud Architecture
## Multi-Store Sales Dashboard — AirKitchen

---

## Architecture Overview

The entire application runs on a **single Windows Cloud VM**.
This is the simplest, safest, and most compatible deployment model given the Win32 API requirements.

No microservices. No containers. One VM running the existing application exactly as it runs locally.

---

## Component Map

```
+-----------------------------------------------------+
|          WINDOWS CLOUD VM (x86_64)                  |
|          Windows Server 2019 or 2022                |
|          2–4 vCPU / 8 GB RAM / 40 GB SSD            |
|                                                     |
|  +--------------------------------------------------+|
|  | Python Environment                               ||
|  |  - Python 3.x                                   ||
|  |  - Flask (web server)                           ||
|  |  - Playwright (browser automation)              ||
|  |  - requests (HTTP for Sheets webhook)           ||
|  +--------------------------------------------------+|
|                                                     |
|  +--------------------------------------------------+|
|  | web_app.py  (Flask :5000)                        ||
|  |  PersistentScraperWorker thread:                 ||
|  |    ScraperEngine -> Playwright                   ||
|  |      grab_1 Chromium  (Angeles GrabFood)        ||
|  |      grab_2 Chromium  (QC GrabFood)             ||
|  |      grab_3 Chromium  (Caloocan GrabFood)       ||
|  |      grab_4 Chromium  (San Fernando GrabFood)   ||
|  |      panda_1 Chromium (Angeles Foodpanda)       ||
|  |      panda_2 Chromium (QC Foodpanda)            ||
|  |      panda_3 Chromium (Caloocan Foodpanda)      ||
|  |      panda_4 Chromium (San Fernando Foodpanda)  ||
|  |                                                  ||
|  |  Auto-scrape scheduler (internal thread):        ||
|  |    - Hourly scrape at :00 every hour            ||
|  |    - EOD scrape at 12:00 AM and 1:00 AM         ||
|  |    - Configurable interval countdown            ||
|  +--------------------------------------------------+|
|                                                     |
|  +--------------------------------------------------+|
|  | sheets_watcher.py  (background process)          ||
|  |  Polls localhost:5000/api/status every 3 sec    ||
|  |  Triggers Google Sheets sync on new scrape      ||
|  +--------------------------------------------------+|
|                                                     |
|  +--------------------------------------------------+|
|  | cloudflared.exe  (tunnel process)                ||
|  |  cloudflared.exe tunnel --url http://localhost:5000||
|  |  Creates temporary HTTPS tunnel to public URL   ||
|  +--------------------------------------------------+|
|                                                     |
|  File Storage:                                      |
|    config.json              (settings + selectors)  |
|    browser_profiles/        (8 Chromium sessions)   |
|    eod_yesterday.json       (EOD persistence)       |
|    web/sales_feed.json      (public data snapshot)  |
|    sales_records.csv        (history log)           |
|    sales_records.txt        (history log)           |
+-----------------------------------------------------+
          |                          |
          | HTTPS (scraping)         | HTTPS (webhook)
          v                          v
  GrabFood Merchant Portal    Google Apps Script
  Foodpanda Partner Portal     -> Google Sheets
          |
          | Cloudflare Tunnel (HTTPS public URL)
          v
    Client Browser
    (Read-Only Executive Viewer at /viewer)
```

---

## Data Flow

### Live Scraping (Hourly)
1. Scheduler thread fires at top of every hour (:00 minutes).
2. `scrape_all()` is queued → Playwright reads CSS selectors from `config.json`.
3. Each Chromium browser navigates to the live sales URL.
4. Sales amounts are extracted via trained CSS selectors.
5. San Fernando Grab = Overall Grab Total - Caloocan Grab Total (calculated).
6. `app_state` is updated → `web/sales_feed.json` is written.
7. SSE event is broadcast to all connected dashboard clients.
8. `google_sheets_sync.py` sends HTTP POST to Google Apps Script webhook.
9. Google Apps Script writes sales to the correct hourly cell block in Google Sheets.

### EOD Scraping (12:00 AM and 1:00 AM)
1. Same flow as live, but uses `eod_url` and `eod_selector` from `config.json`.
2. Navigates to yesterday's date finance pages.
3. Records are written to `eod_yesterday.json` for persistence across restarts.
4. Google Apps Script writes to the EOD table (S44) in Google Sheets.

### Dashboard Access (Client)
1. `cloudflared.exe` creates an HTTPS public URL (e.g. `https://xxxx.trycloudflare.com`).
2. Any request from outside localhost is automatically detected as external.
3. External visitors are served `viewer.html` (read-only executive dashboard).
4. POST requests from external visitors are blocked (403 Forbidden).
5. The viewer reads `sales_feed.json` or `/api/status` for live data.

---

## Startup Sequence (Cloud VM)

1. VM starts → Windows boots.
2. Windows Task Scheduler runs `start_app.bat` as the logged-in user.
3. `start_app.bat` starts `sheets_watcher.py` (background) and `web_app.py` (foreground).
4. `web_app.py` starts the PersistentScraperWorker thread.
5. ScraperEngine initializes Playwright and loads `config.json`.
6. Scheduler thread starts — waits for next :00 minute trigger.
7. `cloudflared.exe` is started separately (manually or via Task Scheduler).
8. Scraper is ready. Client can access the dashboard via the Cloudflare URL.

---

## Cloudflare Tunnel Architecture (Dashboard Access)

```
Client Browser
    |
    | HTTPS (port 443)
    v
Cloudflare Edge Server (global CDN)
    |
    | Encrypted tunnel (outbound from VM)
    v
cloudflared.exe (running on Windows Cloud VM)
    |
    | HTTP to localhost:5000
    v
Flask web_app.py
    |
    +-- /viewer       -> viewer.html (read-only executive dashboard)
    +-- /api/status   -> JSON sales data
    +-- /sales_feed.json -> static snapshot JSON
```

Security:
- Admin routes (`/`, `/api/launch_browsers`, all POST endpoints) are blocked for external visitors.
- The `is_external_visitor()` check in `web_app.py` detects Cloudflare headers (CF-Ray, CF-Connecting-IP).
- Only GET requests to viewer and data endpoints are allowed externally.

---

## Recovery Architecture

If the VM reboots:
1. Windows Auto-Login (configured) restores the desktop session.
2. Task Scheduler restarts `start_app.bat` on user login.
3. `web_app.py` loads `eod_yesterday.json` — yesterday's EOD data is immediately available.
4. Scraper waits for next hourly trigger.
5. Cloudflare Tunnel must be restarted (separate Task Scheduler entry or startup script).

Note: After reboot, the Cloudflare Tunnel generates a NEW public URL.
To avoid this, upgrade to a paid Cloudflare Tunnel with a fixed custom domain ($0/month for the tunnel, domain cost varies).

---
*Architecture based on READ-ONLY inspection of the existing application. No files were modified.*
