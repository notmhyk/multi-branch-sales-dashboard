# Rollback Guide
## Multi-Store Sales Dashboard — AirKitchen

This guide explains how to safely return to your local PC setup if cloud deployment encounters any issues.

---

## Key Principle

Your local PC version was NEVER modified during this cloud deployment.
Rollback is always available and does not require any restoration steps on your local PC.
Simply stop the cloud VM and resume using your local machine.

---

## Quick Rollback (Emergency)

1. On your local PC, open Command Prompt in your project folder:
   ```
   cd "C:\Users\ADMIN MHYK\Desktop\Web scrapping"
   ```
2. Run the local application:
   ```
   start_app.bat
   ```
3. Your local dashboard is running at http://localhost:5000
4. Run `start_public_live_tunnel.bat` if you need to share the dashboard externally
5. The client can use the Cloudflare URL from your local tunnel

---

## Full Rollback Procedure

### Step 1 — Stop the Cloud VM

Option A: Pause/stop the VM (keeps data, stops billing):
- Log into your cloud provider console
- Stop or pause the VM
- Data is preserved if you resume later

Option B: Delete the VM (full termination):
- Log into your cloud provider console
- Delete the VM and all associated storage
- Stops all billing

### Step 2 — Verify Local Application

On your local PC:
1. Open Command Prompt in project folder
2. Run `python web_app.py`
3. Open http://localhost:5000 in your browser
4. Click "Launch All 8 Browsers" — verify all 8 open correctly
5. Click "Scrape All" — verify all stores return sales data
6. Verify Google Sheets receives updated data

### Step 3 — Update Client Dashboard Link

If you were sharing a cloud Cloudflare URL with your client, generate a new one from your local PC:
1. Run `start_public_live_tunnel.bat`
2. Share the new local tunnel URL with your client at /viewer

---

## What Was NOT Changed on Local PC

This deployment was strictly READ-ONLY on the local machine. The following files are confirmed UNCHANGED:

| File | Status |
|---|---|
| `web_app.py` | UNCHANGED |
| `scraper_engine.py` | UNCHANGED |
| `google_sheets_sync.py` | UNCHANGED |
| `sheets_watcher.py` | UNCHANGED |
| `gui_app.py` | UNCHANGED |
| `config.json` | UNCHANGED |
| `browser_profiles/` | UNCHANGED |
| `web/` folder | UNCHANGED |
| `start_app.bat` | UNCHANGED |
| `cloudflared.exe` | UNCHANGED |
| All other existing files | UNCHANGED |

Only NEW files were created in `cloud-deployment/` — these do not affect local operation.

---

## Rollback Checksum Verification

To confirm no local files were modified, run this from your project folder:

```powershell
Get-ChildItem -Path "." -File | ForEach-Object {
    $hash = Get-FileHash $_.FullName -Algorithm SHA256
    [PSCustomObject]@{File=$_.Name; SHA256=$hash.Hash}
} | Format-Table -AutoSize
```

Compare the output against INTEGRITY_CHECKSUMS.txt to verify all hashes match.

---

## Browser Profile Rollback

If you transferred browser_profiles/ to the cloud VM and sessions were modified there:
- Your local browser_profiles/ folder is UNCHANGED — local sessions were never touched.
- The cloud VM has its own copy of the profiles.
- Local logins remain valid.

---

## Google Sheets Rollback

The Google Sheets webhook URL and all sheet data are unchanged by cloud deployment.
If cloud scraping wrote some data to the sheet during testing, that data may need to be manually reviewed.
No structural changes to the sheet were made.

---

## Resuming Cloud Deployment Later

If you rolled back and want to retry cloud deployment:
1. Stop local scraping (close web_app.py)
2. Re-transfer updated files to the VM (re-do MIGRATION_CHECKLIST.md Phase 4–7)
3. The cloud VM (if kept stopped, not deleted) has all previous files intact

---
*This rollback guide assumes no local PC files were modified — which is guaranteed by this deployment plan.*
