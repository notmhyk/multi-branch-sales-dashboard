# Cloud Readiness Report
## Multi-Store Sales Dashboard — AirKitchen

**Report Date:** 2026-10-16
**Report Type:** READ-ONLY Inspection — No application files were modified.

---

## 1. Existing Project Architecture

A fully self-contained Python application that:
1. Launches **8 persistent Chromium browsers** (via Playwright) tiled in a 2x4 grid on the Windows desktop.
2. Scrapes live and EOD sales data from GrabFood Merchant Portal and Foodpanda Partner Portal for 4 city branches.
3. Serves a Flask web dashboard on `localhost:5000`.
4. Exposes a read-only executive view via Cloudflare Tunnel (temporary HTTPS URL).
5. Pushes sales data to Google Sheets via a Google Apps Script webhook (HTTPS POST).

### Entry Points

| Purpose | File |
|---|---|
| Main Web Dashboard | `web_app.py` (Flask, port 5000) |
| Scraper Engine | `scraper_engine.py` (Playwright) |
| Google Sheets Sync | `google_sheets_sync.py` |
| Sheets Auto-Sync Daemon | `sheets_watcher.py` |
| PyQt5 Desktop GUI | `gui_app.py` (alternate UI) |
| Quick Launch | `start_app.bat` (runs `sheets_watcher.py` + `web_app.py`) |
| Public Tunnel | `start_public_live_tunnel.bat` (runs `cloudflared.exe tunnel --url http://localhost:5000`) |

---

## 2. Technology Stack

| Component | Technology |
|---|---|
| Language | Python 3.x |
| Web Framework | Flask |
| Browser Automation | **Playwright** (`playwright.sync_api`) — Chromium persistent contexts |
| Desktop GUI (optional) | PyQt5 |
| Frontend | Vanilla HTML/CSS/JavaScript (`web/` folder) |
| Google Sheets | Google Apps Script Webhook (HTTP POST via `requests`) |
| Tunnel | `cloudflared.exe` (Cloudflare Tunnel binary) |
| Scheduling | Built-in Python `threading` + `time.sleep` loop (no cron, no celery) |
| Data Storage | `config.json`, `sales_records.csv`, `sales_records.txt`, `eod_yesterday.json`, `web/sales_feed.json` |
| OS APIs | `ctypes.windll.user32` — Windows-only Win32 API calls |

---

## 3. Browser Automation Architecture

**Playwright** (`playwright.sync_api`) launches **persistent Chromium contexts** using `launch_persistent_context()`.

### Browser Sessions
- **8 total persistent browser windows** (4 GrabFood + 4 Foodpanda)
- Dedicated subfolder per browser under `browser_profiles/`:
  - `grab_1`, `grab_2`, `grab_3`, `grab_4` (GrabFood)
  - `panda_1`, `panda_2`, `panda_3`, `panda_4` (Foodpanda)

### Scraping Method
The scraper uses **DOM CSS selectors** stored in `config.json` per store — NOT pixel coordinates.

**Window positioning uses Win32 APIs:**
- `ctypes.windll.user32.SystemParametersInfoW()` — get screen work area
- `ctypes.windll.user32.EnumWindows()` — find window by title
- `ctypes.windll.user32.SetWindowPos()` — position and size each browser window
- `ctypes.windll.user32.IsWindow()` — validate window handle

### headless Setting
Currently `false` in `config.json` — all 8 browsers run with a **visible graphical window**.

---

## 4. Training and Profile Dependencies

### Selectors (Stored in config.json — DO NOT MODIFY)
- `selector` — live sales CSS path per store
- `eod_selector` — yesterday's sales CSS path per store
- `eod_dropdown_selector` — dropdown interaction selector (Panda)
- `eod_yesterday_selector` — alternative EOD CSS path
- `multi_selectors` — array of per-sub-store selectors (Caloocan: 30 stores, San Fernando: 35 stores)

### Browser Profiles (Saved Authentication)
Stored in `browser_profiles/` — excluded from git (`.gitignore`).
Each profile is a full Chromium user data directory containing:
- Cookies and session tokens (GrabFood and Foodpanda logins)
- Extension data, cached shaders

> IMPORTANT: Browser profiles contain active merchant login sessions.
> These must be securely transferred to the cloud server — they CANNOT be regenerated without manual re-login.

---

## 5. Operating System Requirements — HARD Windows Dependencies

| Win32 API | File | Line | Purpose |
|---|---|---|---|
| `ctypes.windll.user32.SystemParametersInfoW` | `scraper_engine.py` | 31 | Get screen work area |
| `ctypes.windll.user32.EnumWindows` | `scraper_engine.py` | 177 | Find browser window by title |
| `ctypes.windll.user32.SetWindowPos` | `scraper_engine.py` | 184 | Position browser window |
| `ctypes.windll.user32.IsWindow` | `scraper_engine.py` | 155, 182 | Check if window handle valid |
| `ctypes.wintypes.RECT` | `scraper_engine.py` | 30 | Windows RECT structure |
| `ctypes.windll.user32.GetWindowTextLengthW` | `scraper_engine.py` | 167 | Window enumeration |
| `ctypes.windll.user32.GetWindowTextW` | `scraper_engine.py` | 169 | Read window title |

---

## 6. Linux Compatibility

**INCOMPATIBLE — The existing scraper CANNOT run unchanged on Linux.**

`ctypes.windll` is Windows-only. On any Linux distro, Python raises:
```
AttributeError: module 'ctypes' has no attribute 'windll'
```
on the very first import of `scraper_engine.py`. This is not patchable without modifying the scraper.

---

## 7. ARM64 Compatibility

**INCOMPATIBLE — Oracle Cloud ARM64 is doubly incompatible.**

1. Runs Linux → `ctypes.windll` fails immediately.
2. Windows Chromium browser profiles may not be portable to ARM64 Linux Chromium.

**Conclusion:** Oracle Cloud Always Free (ARM64 Linux) CANNOT run this application.

---

## 8. Resource Estimates

| Resource | Estimate | Basis |
|---|---|---|
| CPU | 2–4 vCPUs | 8 Chromium + Flask + scheduler |
| RAM | 6–8 GB minimum | ~700 MB/browser × 8 = 5.6 GB + OS |
| Storage | 20–40 GB | Browser profiles ~16 GB + app + logs |
| Network | Minimal outbound | HTTPS scraping + webhook to Sheets |
| Display | Required | headless: false requires a graphical session |

---

## 9. Deployment Blockers

| # | Blocker | Severity |
|---|---|---|
| 1 | `ctypes.windll.user32.*` Win32 API calls in `scraper_engine.py` | CRITICAL |
| 2 | `headless: false` requires visible display | CRITICAL |
| 3 | 8 Chromium windows require 6–8 GB RAM and a desktop session | CRITICAL |
| 4 | Browser profiles with merchant login sessions must be transferred securely | HIGH |
| 5 | `cloudflared.exe` is a Windows binary (works on Windows Server as-is) | LOW |
| 6 | Growing CSV/TXT log files need disk monitoring | LOW |

---

## 10. Hosting Recommendation

### RECOMMENDED: Windows Cloud VM (x86_64)

Only a Windows Server environment can run this application **unchanged**.

| Option | OS | Compatible? |
|---|---|---|
| Oracle Cloud Always Free (ARM64) | ARM64 Linux | NO — 2 blocking incompatibilities |
| Hetzner / DigitalOcean Linux VPS | x86_64 Linux | NO — ctypes.windll unavailable |
| **Windows Cloud VM (Kamatera / Hetzner)** | **Windows Server 2019/2022** | **YES — fully compatible** |
| Microsoft Azure Windows VM | Windows Server | YES — more expensive |
| AWS EC2 Windows | Windows Server | YES — more expensive |

---

## 11. Monthly Cost Estimate

| Provider | Spec | Windows? | USD/month |
|---|---|---|---|
| Kamatera | 2 vCPU, 8 GB RAM, 50 GB SSD | Included | ~$30–50 |
| Hetzner CPX31 + Windows license | 4 vCPU, 8 GB RAM | BYOL | ~$25–40 |
| Google Cloud e2-standard-2 | 2 vCPU, 8 GB RAM | Included | ~$75–100 |
| Azure B2s | 2 vCPU, 4 GB RAM | Included | ~$70–90 |
| AWS t3.large | 2 vCPU, 8 GB RAM | Included | ~$80–120 |

**Cheapest fully compatible option: Kamatera ~$30–50/mo**

---

## 12. Architecture (Cloud Target)

```
[Windows Cloud VM — RDP Active or Background Service Session]
    |
    +-- web_app.py (Flask :5000)  <-- PersistentScraperWorker thread
    |       +-- ScraperEngine (Playwright, headless:false)
    |               +-- 8 Chromium windows (grab_1..grab_4, panda_1..panda_4)
    |               +-- Hourly auto-scrape scheduler (internal Python thread)
    |               +-- EOD scrape at midnight + 1AM
    |               +-- Live sales -> sales_feed.json (updated every scrape)
    |
    +-- sheets_watcher.py (background Python process)
    |
    +-- cloudflared.exe --url http://localhost:5000
    |       +-- Cloudflare Edge (HTTPS) -> client browser (read-only viewer)
    |
    +-- Outbound HTTPS -> Google Apps Script Webhook -> Google Sheets
```

---
*All analysis performed in READ-ONLY mode. No application files were modified.*
