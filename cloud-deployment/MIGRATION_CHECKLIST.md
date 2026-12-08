# Migration Checklist
## Multi-Store Sales Dashboard — AirKitchen

Use this checklist to track every step of the cloud migration.
Check off each item as you complete it.

---

## Phase 1 — Pre-Migration Preparation (Do on Local PC)

- [ ] 1. Read CLOUD_READINESS_REPORT.md and confirm you understand the Windows VM requirement.
- [ ] 2. Verify local application is working normally (all 8 browsers, scraping, Google Sheets).
- [ ] 3. Run SHA-256 checksum verification on existing files (see INTEGRITY_CHECKSUMS.txt).
- [ ] 4. Create a local backup ZIP of the full project folder (excluding browser_profiles).
- [ ] 5. Separately backup browser_profiles/ to a secure local location (external drive or encrypted archive).
- [ ] 6. Note down the Google Apps Script webhook URL from config.json.
- [ ] 7. Confirm your Google Sheet name ("Sales Report - AirKitchen") and verify it is still receiving data.

---

## Phase 2 — Cloud VM Setup

- [ ] 8. Create cloud account (Kamatera or preferred provider).
- [ ] 9. Provision Windows Server 2022 VM with: 2+ vCPU, 8+ GB RAM, 40+ GB SSD.
- [ ] 10. Note down the VM public IP address.
- [ ] 11. Connect via RDP and verify Windows desktop is accessible.
- [ ] 12. Configure RDP session timeout to "Never disconnect idle sessions" (via Group Policy).
- [ ] 13. Set a strong password for the Administrator account.
- [ ] 14. Enable Windows Firewall — block inbound ports except RDP (3389).
- [ ] 15. Confirm VM has internet access (open browser, visit google.com).

---

## Phase 3 — Software Installation (On Cloud VM)

- [ ] 16. Install Python 3.x (64-bit) with "Add to PATH" checked.
- [ ] 17. Verify: `python --version` and `pip --version` work in Command Prompt.
- [ ] 18. Install Flask: `pip install flask`
- [ ] 19. Install Playwright: `pip install playwright`
- [ ] 20. Install Playwright Chromium: `playwright install chromium`
- [ ] 21. Install requests: `pip install requests`
- [ ] 22. (Optional) Install PyQt5: `pip install PyQt5`
- [ ] 23. Verify Playwright can launch a browser: `python -c "from playwright.sync_api import sync_playwright; p=sync_playwright().start(); b=p.chromium.launch(); b.close(); p.stop(); print('OK')"`

---

## Phase 4 — File Transfer (Local PC to Cloud VM)

- [ ] 24. Enable drive sharing in RDP (Local Resources > Drives).
- [ ] 25. Copy all application files from local project folder to cloud VM (exclude browser_profiles).
  - web_app.py
  - scraper_engine.py
  - google_sheets_sync.py
  - sheets_watcher.py
  - gui_app.py
  - config.json
  - eod_yesterday.json
  - google_apps_script.js
  - start_app.bat
  - start_public_live_tunnel.bat
  - cloudflared.exe
  - web/ folder (all files)
- [ ] 26. Verify file sizes on the VM match the local originals.
- [ ] 27. Securely transfer browser_profiles/ (ZIP, copy via RDP drive share, extract, delete ZIP).
- [ ] 28. Verify browser_profiles/ contains 8 subfolders: grab_1..grab_4, panda_1..panda_4.
- [ ] 29. Verify each profile subfolder contains a "Default" folder and "Local State" file.

---

## Phase 5 — First Launch Verification (On Cloud VM)

- [ ] 30. Open Command Prompt in the project folder.
- [ ] 31. Run: `python web_app.py`
- [ ] 32. Verify Flask starts without errors on port 5000.
- [ ] 33. Open browser on VM, go to http://localhost:5000 — admin dashboard loads.
- [ ] 34. Click "Launch All 8 Browsers" — 8 Chromium windows open and tile on screen.
- [ ] 35. Verify each browser loads the correct URL (GrabFood/Foodpanda).
- [ ] 36. Check that browser sessions are logged in (no login screen appearing).
- [ ] 37. If any browser shows login screen, log in manually and verify session is saved.
- [ ] 38. Click "Scrape All" — verify all 8 stores return sales figures.
- [ ] 39. Verify Grand Total matches expected values.
- [ ] 40. Verify Google Sheets receives updated data (check the sheet after scrape).

---

## Phase 6 — Automation Setup (On Cloud VM)

- [ ] 41. Configure Windows Task Scheduler entry for web_app.py (at user logon).
- [ ] 42. Configure Windows Task Scheduler entry for sheets_watcher.py (at user logon).
- [ ] 43. Configure Windows Task Scheduler entry for cloudflared.exe (at user logon).
- [ ] 44. Configure Windows auto-login if VM reboots unattended (Sysinternals Autologon tool).
- [ ] 45. Test reboot: Restart the VM and verify Task Scheduler restarts all processes.
- [ ] 46. After reboot, verify dashboard is accessible at http://localhost:5000 (on VM browser).

---

## Phase 7 — Client Access Setup

- [ ] 47. Start Cloudflare Tunnel: `cloudflared.exe tunnel --url http://localhost:5000`
- [ ] 48. Note the generated public HTTPS URL (e.g. https://xxxx.trycloudflare.com).
- [ ] 49. Test from your personal PC: visit https://xxxx.trycloudflare.com/viewer
- [ ] 50. Verify read-only executive dashboard loads and shows sales data.
- [ ] 51. Verify that admin controls are NOT visible from the external URL.
- [ ] 52. Verify POST requests to external URL are blocked (expected: 403 response).
- [ ] 53. Share the /viewer URL with your client.

---

## Phase 8 — Monitoring Setup

- [ ] 54. Verify hourly scrape triggers at the top of the next hour.
- [ ] 55. Verify Google Sheets updates at that hour.
- [ ] 56. Verify EOD scrape triggers at midnight or 1:00 AM.
- [ ] 57. Set up a disk space check reminder (check weekly that C: drive has at least 10 GB free).

---

## Phase 9 — Documentation

- [ ] 58. Record the VM public IP address in a secure password manager.
- [ ] 59. Record the Administrator password in a secure password manager.
- [ ] 60. Record the Cloudflare Tunnel URL (update when it changes after reboots).
- [ ] 61. Record the Google Apps Script webhook URL.
- [ ] 62. Keep this checklist updated.

---

## Phase 10 — Post-Migration Verification

- [ ] 63. Run SHA-256 checksum verification on cloud VM files vs INTEGRITY_CHECKSUMS.txt.
- [ ] 64. Confirm local PC version is still working (untouched).
- [ ] 65. Confirm cloud VM is scraping and updating Google Sheets independently of local PC.
- [ ] 66. Confirm client can access the dashboard from their browser.

---

## Emergency Rollback Triggers

Roll back to local PC immediately if:
- Cloud VM is unresponsive for more than 1 hour
- Browser sessions stop working and remote re-login is not possible
- VM billing fails and server is suspended
- Google Sheets stops receiving data for more than 6 hours unexpectedly

See ROLLBACK_GUIDE.md for full rollback procedure.
