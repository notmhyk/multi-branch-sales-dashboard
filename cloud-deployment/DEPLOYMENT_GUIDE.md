# Deployment Guide
## Multi-Store Sales Dashboard — AirKitchen
### Beginner-Friendly Step-by-Step Cloud Deployment

**Target Environment:** Windows Cloud VM (x86_64)
**Recommended Provider:** Kamatera (https://www.kamatera.com)
**Estimated Monthly Cost:** $30–50 USD

---

> IMPORTANT: This guide deploys your EXISTING application without changing it.
> Do NOT modify any Python files, config.json, browser_profiles/, or web/ files during deployment.
> The application will run on the cloud exactly as it runs on your local PC.

---

## Step 1 — Create Your Cloud Account

### Option A: Kamatera (Recommended)
1. Go to https://www.kamatera.com
2. Click "Start Free Trial" (30 days free)
3. Register with your email address
4. Add a payment method (required even for free trial)

### Option B: Hetzner Cloud (Alternative)
1. Go to https://console.hetzner.cloud
2. Create an account and verify your email
3. Add a payment method

---

## Step 2 — Create a Windows Cloud VM

### On Kamatera:
1. Log into your Kamatera console
2. Click "Create New Server"
3. Select the following specifications:
   - **Region:** Choose closest to Philippines (Singapore or Hong Kong)
   - **OS:** Windows Server 2022 (Standard)
   - **CPU:** 2 vCPU (minimum) — choose 4 vCPU for better performance
   - **RAM:** 8 GB (minimum — required for 8 Chromium browsers)
   - **SSD:** 50 GB (minimum — browser profiles need ~20 GB)
   - **Network:** 1 Gbps, unmetered
4. Set a strong administrator password
5. Wait 5–10 minutes for the VM to provision
6. Note down the public IP address

---

## Step 3 — Connect to the VM via RDP

### From your Windows PC:
1. Press `Win + R`, type `mstsc`, press Enter
2. In "Computer" field, enter the VM's public IP address
3. Click "Connect"
4. Enter: Username = `Administrator`, Password = (your password from Step 2)
5. Click OK — you are now connected to your cloud VM

### IMPORTANT — Keep the RDP Session Active:
Your application uses `headless: false`, meaning real browser windows appear on screen.
The Windows desktop session must remain active.

To prevent auto-disconnect:
1. On the cloud VM, press `Win + R`, type `gpedit.msc`
2. Navigate to: Computer Configuration > Administrative Templates > Windows Components > Remote Desktop Services > Remote Desktop Session Host > Session Time Limits
3. Set "Set time limit for active but idle Remote Desktop Services sessions" to "Disabled"
4. Set "Set time limit for disconnected sessions" to "Disabled"

---

## Step 4 — Install Python on the Cloud VM

Inside the cloud VM (via RDP):

1. Open Microsoft Edge or download Python installer
2. Go to https://www.python.org/downloads/
3. Download the latest Python 3.x (64-bit) installer
4. Run the installer:
   - CHECK "Add Python to PATH"
   - Click "Install Now"
5. Open Command Prompt and verify:
   ```
   python --version
   pip --version
   ```

---

## Step 5 — Install Python Dependencies

Open Command Prompt (Admin) on the cloud VM and run:

```cmd
pip install flask playwright requests
playwright install chromium
```

If your application also uses PyQt5 (for gui_app.py):
```cmd
pip install PyQt5
```

If google_sheets_sync.py gspread fallback is needed:
```cmd
pip install gspread
```

---

## Step 6 — Transfer Your Application Files

### Method A: Using FileZilla (SFTP/FTP — NOT recommended for browser profiles)
### Method B: Shared Drive via RDP (Recommended)

Via RDP, you can share a local drive:
1. In the RDP connection dialog, click "Show Options"
2. Click "Local Resources" tab
3. Click "More..." under Local devices and resources
4. Check your local drive (e.g., C:)
5. Connect — your local C: drive appears as `\\tsclient\C` inside the VM
6. Copy your project folder from `\\tsclient\C\Users\ADMIN MHYK\Desktop\Web scrapping\` to the VM desktop

### Method C: ZIP + Upload via Browser
1. On your local PC, ZIP the entire project folder (exclude browser_profiles for now)
2. Upload the ZIP to a private cloud storage (e.g., Google Drive with restricted link)
3. Download and extract on the VM

### What to Transfer:
- ALL files in the project root EXCEPT `browser_profiles/` (transfer separately — see Step 7)
- The `web/` subfolder
- `config.json`
- All `.py` files
- All `.bat` files
- `cloudflared.exe`

---

## Step 7 — Securely Transfer Browser Profiles

The `browser_profiles/` folder contains saved merchant login sessions.
This is sensitive data — handle carefully.

### Transfer Method:
1. On your local PC, open Command Prompt:
   ```
   cd "C:\Users\ADMIN MHYK\Desktop\Web scrapping"
   ```
2. Compress the browser_profiles folder:
   ```
   powershell Compress-Archive -Path browser_profiles -DestinationPath browser_profiles_backup.zip
   ```
3. Via RDP shared drive, copy `browser_profiles_backup.zip` to the VM
4. On the VM, extract it into the project folder:
   ```
   powershell Expand-Archive -Path browser_profiles_backup.zip -DestinationPath .
   ```
5. DELETE `browser_profiles_backup.zip` from both locations after transfer
6. DO NOT upload browser_profiles to GitHub, Google Drive public links, or email

### After Transfer:
- Verify the folder exists: `project_folder\browser_profiles\grab_1\`, `\grab_2\` ... `\panda_4\`
- Each subfolder should contain: `Default\`, `Local State`, `Last Version`, etc.

### If Sessions Have Expired:
- Launch the browser for that profile via the dashboard
- Log in to GrabFood/Foodpanda manually once
- Sessions will be saved to the profile folder automatically

---

## Step 8 — First Launch Test

On the cloud VM, navigate to your project folder and run:

```cmd
python web_app.py
```

Expected output:
```
 * Running on http://127.0.0.1:5000
 * Running on http://0.0.0.0:5000
```

Open Microsoft Edge on the VM and go to: http://localhost:5000

You should see the full admin dashboard.

Click "Launch All 8 Browsers" to test that all 8 Chromium windows open and tile correctly on the VM desktop.

---

## Step 9 — Configure Automatic Startup (Windows Task Scheduler)

So the app restarts automatically after a VM reboot:

1. On the VM, press `Win + R`, type `taskschd.msc`, press Enter
2. Click "Create Task" (not "Create Basic Task")
3. Fill in the General tab:
   - Name: `AirKitchen Sales Dashboard`
   - Run only when user is logged on (REQUIRED for visible browser windows)
   - Configure for: Windows Server 2022
4. Click the "Triggers" tab > "New":
   - Begin the task: At log on
   - Specific user: Administrator
   - Click OK
5. Click the "Actions" tab > "New":
   - Action: Start a program
   - Program: `cmd.exe`
   - Arguments: `/k "cd /d C:\path\to\your\project && start /b python sheets_watcher.py && python web_app.py"`
   - (Replace `C:\path\to\your\project` with your actual path)
6. Click the "Settings" tab:
   - Check "Run task as soon as possible after a scheduled start is missed"
7. Click OK

---

## Step 10 — Start Cloudflare Tunnel (Public Dashboard Access)

On the cloud VM, double-click `start_public_live_tunnel.bat`

Or run manually:
```cmd
cloudflared.exe tunnel --url http://localhost:5000
```

The tunnel will output a public HTTPS URL like:
```
https://xxxx-xxxx-xxxx.trycloudflare.com
```

Share this URL with your client. They should use:
```
https://xxxx-xxxx-xxxx.trycloudflare.com/viewer
```

The `/viewer` path shows the read-only executive dashboard — no admin controls visible.

### Persistent Cloudflare URL (Optional Upgrade):
The free tunnel URL changes every restart. To get a fixed URL:
1. Create a free Cloudflare account at https://cloudflare.com
2. Add your domain or use a Cloudflare Pages subdomain
3. Configure a named tunnel (see `cloud-deployment/NAMED_TUNNEL_SETUP.md` for future reference)
4. Cost: $0/month for the tunnel; domain registration ~$10/year

---

## Step 11 — Add Tunnel to Task Scheduler

Create a second Task Scheduler entry for cloudflared:

1. Open Task Scheduler > Create Task
2. Name: `AirKitchen Cloudflare Tunnel`
3. Trigger: At log on (same as Step 9)
4. Action: Start a program
   - Program: `C:\path\to\project\cloudflared.exe`
   - Arguments: `tunnel --url http://localhost:5000`
   - Start in: `C:\path\to\project\`
5. Click OK

---

## Step 12 — Verify Google Sheets Sync

1. Wait for the next hourly trigger (or trigger a manual scrape from the dashboard)
2. Open your Google Sheet: "Sales Report - AirKitchen"
3. Confirm that new sales figures appear in the correct hourly block
4. The webhook URL in `config.json` does not need to change — it is already an HTTPS public endpoint

---

## Step 13 — Verify Online Dashboard Access

1. From your personal PC (not the VM), open a browser
2. Navigate to the Cloudflare URL + `/viewer`
3. You should see the read-only executive sales dashboard
4. Verify that:
   - Sales figures are displayed
   - No admin controls are visible
   - Auto-refresh shows updated data

---

## Step 14 — Monitor the Application

### From inside the VM:
- Watch the Command Prompt window running `web_app.py` for log output
- Check logs in the project folder for any error messages

### Quick health check from browser:
```
http://localhost:5000/api/status
```
This returns a JSON snapshot of all store statuses and last sales figures.

### For disk usage monitoring (run in Task Scheduler weekly):
```cmd
powershell Get-PSDrive C | Select-Object Used,Free
```

---

## Step 15 — Rollback to Local PC

If anything goes wrong, your local PC is untouched.

1. Stop the cloud VM (pause billing or delete)
2. Your local `start_app.bat` works exactly as before
3. Your local browser profiles, config.json, and all data remain unchanged
4. No cloud changes affect the local version

See `ROLLBACK_GUIDE.md` for full rollback procedure.

---

## Troubleshooting

| Problem | Solution |
|---|---|
| Browsers do not open | Verify Windows desktop session is active (RDP connected) |
| Browser shows blank page | Session may have expired — log in manually to that profile |
| Google Sheets not updating | Check webhook URL in config.json > google_sheets > webhook_url |
| Cloudflare URL changes every day | Upgrade to named tunnel with fixed domain |
| VM runs out of RAM | Upgrade to 12–16 GB RAM plan |
| Sales feed shows "Not Synced Yet" | Click "Scrape All" on the dashboard, or wait for next :00 trigger |
| App not starting after reboot | Check Task Scheduler history for errors |
