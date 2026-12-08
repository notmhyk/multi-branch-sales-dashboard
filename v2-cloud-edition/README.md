# AirKitchen Multi-Store Sales Dashboard V2 — Cloud Edition

An independent, cross-platform, cloud-native adaptation of the AirKitchen Multi-Store Sales Dashboard and Scraper.

Built specifically to run **unattended 24/7 on inexpensive or free Linux cloud infrastructure** (Oracle Cloud Always Free ARM64 or low-cost x86_64 Linux VPS) with zero modifications to original V1 application files.

---

## Key Features & Differences from V1

| Feature | Version 1 (Windows Desktop) | Version 2 (Cloud Edition) |
|---|---|---|
| **Host Operating System** | Windows 10/11 Desktop / Windows Server | **Ubuntu / Debian Linux / Docker / ARM64 & x86_64** |
| **Window Management** | Win32 `ctypes.windll.user32` tiling | **Cross-platform abstracted; Headless Chromium native** |
| **Session Model** | Requires interactive desktop (Session 1+) | **Unattended daemon via Docker or systemd** |
| **RAM Footprint** | ~5.4 GB across 8 headed windows | **~1.2 – 3.2 GB in headless mode** |
| **Target Hosting Cost** | $45 – $76/month (Windows Server VPS) | **₱0/month (Oracle Always Free) or ~₱250/mo (Linux VPS)** |
| **Trained Selectors** | Original `config.json` | **100% Reused from V1 without alteration** |
| **Google Sheets Sync** | Direct live sync to production sheet | **Dry-Run protection toggle + Asia/Manila timezone** |
| **Health Monitoring** | Local console logs | **HTTP `/api/health` monitoring endpoint** |

---

## Directory Structure

```
v2-cloud-edition/
├── .env.example              # Environment variables template
├── Dockerfile                # Multi-architecture container build
├── docker-compose.yml        # Multi-container orchestration
├── DEPLOYMENT_GUIDE_V2.md    # Complete cloud deployment guide
├── V2_FEASIBILITY_REPORT.md  # Detailed code reuse and feasibility audit
├── README.md                 # Project documentation
├── requirements.txt          # Python dependencies
├── start_v2.sh               # Linux launcher script
├── test_v2_offline.py        # Automated offline validation suite
├── config.json               # Reused store & selector configuration
├── scraper_engine.py         # Linux-adapted Playwright scraping engine
├── web_app.py                # Cross-platform Flask dashboard
├── google_sheets_sync.py     # Timezone-aware sheets sync with dry-run
├── sheets_watcher.py         # Background auto-sync watcher
├── systemd/
│   └── airkitchen.service    # Linux system service definition
└── web/                      # Static dashboard UI (HTML/CSS/JS)
```

---

## Quick Start (Offline Verification)

```bash
# Run automated validation suite
python test_v2_offline.py
```

All 6 test suites verify:
1. Config & trained selector integrity
2. Linux platform abstraction (zero `ctypes` errors)
3. Asia/Manila timezone and date slot calculations
4. 4-branch sales aggregation math
5. Google Sheets dry-run payload validation
6. Caloocan / San Fernando Grab shared sales deduction logic
