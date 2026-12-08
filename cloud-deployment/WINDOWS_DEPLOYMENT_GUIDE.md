# Windows Cloud VM Deployment Guide
## Multi-Store Sales Dashboard — AirKitchen
### Step-by-Step Operator Runbook for Zero-Modification Deployment on Windows Server 2022

**Target Platform:** Windows Server 2022 (Standard or Datacenter 64-bit)  
**Hardware Specification:** 4 vCPU, 16 GB RAM (or 8 GB with NVMe pagefile), 80 GB SSD  
**Architecture:** Windows Cloud VM → Existing Scraper → Google Sheets → Existing Flask Dashboard → Cloudflare Tunnel → Remote Client  
**Guiding Principle:** **ZERO changes to existing application files.** All source code, browser training, and configurations are treated as strictly READ-ONLY.

---

## Preparation Overview: Current State vs. Cloud VM State

| Phase | Where Performed | Status Today | Action Needed |
|---|---|---|---|
| **Integrity Baseline** | Local PC | Done (100% match) | None (Checksums recorded in `INTEGRITY_CHECKSUMS.txt`) |
| **VM Provisioning** | Cloud Provider | Not Started | Deploy Windows Server 2022 instance (e.g. Kamatera Singapore) |
| **Security Hardening** | Cloud VM | Not Started | Configure Windows Firewall, dedicated user `AirKitchenBot` |
| **Files Transfer** | Local → Cloud | Ready | Transfer application directory & `browser_profiles/` via encrypted archive |
| **Environment Setup** | Cloud VM | Ready | Run `cloud-deployment\install_dependencies.bat` |
| **Unattended Setup** | Cloud VM | Ready | Configure Sysinternals AutoLogon & Task Scheduler |
| **Cloudflare Access** | Cloudflare / VM | Ready | Authorize tunnel or transfer existing credentials |
| **Testing & Sign-off** | Cloud VM | Not Started | Execute disconnection and reboot validation tests |

---

## SECTION 1: Creating and Provisioning the Windows Cloud VM

### 1.1 Deploy Instance
1. Log in to your cloud provider console (e.g., Kamatera, Vultr, Azure).
2. Select **Windows Server 2022 Standard 64-bit**.
3. Choose Datacenter Region: **Singapore** or **Hong Kong** (closest proximity to GrabFood/Foodpanda Philippines endpoints).
4. Set hardware configuration:
   - **4 vCPUs**
   - **16 GB RAM** (or 8 GB if starting on lower tier)
   - **80 GB+ SSD Storage**
5. Set a strong administrator password (at least 16 characters with letters, numbers, and symbols).

### 1.2 Secure Network & Firewall Rules
1. In the cloud provider firewall:
   - Allow RDP (`TCP 3389`) **ONLY from your current personal IP address** (do not leave open to `0.0.0.0/0`).
   - Outbound traffic: Allow all (`HTTP/HTTPS/DNS` required for scraping, sheets, and Cloudflare Tunnel).
   - Inbound ports for Flask (`5000` or `80`): **DO NOT OPEN PUBLICLY**. The dashboard will be served securely via Cloudflare Tunnel, eliminating any open public web ports on the VM.

---

## SECTION 2: Initial Connection & Dedicated User Setup

### 2.1 Connect via Remote Desktop (RDP)
1. On your personal PC, press `Win + R`, type `mstsc.exe`, and press Enter.
2. In the Computer field, enter the VM's Public IP.
3. In the display settings, set display resolution to **1920x1080** with 32-bit color.
4. Connect and log in as `Administrator`.

### 2.2 Create Dedicated Service Account
Open PowerShell as Administrator on the VM:
```powershell
# Create dedicated user for scraper execution
$Password = Read-Host -AsSecureString "Enter strong password for AirKitchenBot"
New-LocalUser -Name "AirKitchenBot" -Password $Password -FullName "AirKitchen Automation" -Description "Dedicated user for sales scraping" -PasswordNeverExpires $true

# Add to Administrators group (required for window management and console switching)
Add-LocalGroupMember -Group "Administrators" -Member "AirKitchenBot"

# Add to Remote Desktop Users
Add-LocalGroupMember -Group "Remote Desktop Users" -Member "AirKitchenBot"
```
Log out of `Administrator` and log in via RDP as `AirKitchenBot`.

---

## SECTION 3: Application Transfer & Integrity Verification

### 3.1 Package the Application on Local PC
On your local PC, create a password-protected zip file containing:
- All source files (`web_app.py`, `scraper_engine.py`, `config.json`, etc.)
- The entire `browser_profiles/` directory (preserving all 8 store sessions)
- The `cloud-deployment/` folder

*(Tip: In Windows PowerShell, you can run `Compress-Archive -Path "c:\Users\ADMIN MHYK\Desktop\Web scrapping\*" -DestinationPath "C:\AirKitchen_Deploy.zip"`)*

### 3.2 Transfer to Cloud VM
Transfer `AirKitchen_Deploy.zip` to the VM using:
- Secure RDP Clipboard/Drive redirection, OR
- WinSCP / SFTP, OR
- Cloud Object Storage (e.g., private S3/Google Drive signed download).

Unzip the folder onto the VM desktop:
`C:\Users\AirKitchenBot\Desktop\Web scrapping`

### 3.3 Verify File Integrity on the VM
Open PowerShell in the folder and execute:
```powershell
# Run integrity verification against recorded baseline
Get-ChildItem -File | ForEach-Object {
    $h = (Get-FileHash $_.FullName -Algorithm SHA256).Hash
    Write-Host "$($_.Name): $h"
}
```
Compare the output against `cloud-deployment\INTEGRITY_CHECKSUMS.txt`. Every core file must match 100%.

---

## SECTION 4: Runtime Environment Setup

### 4.1 Install Python 3.11 / 3.12
1. Download official Python Windows installer from `python.org`.
2. Check **"Add python.exe to PATH"** and install for all users.

### 4.2 Install Dependencies & Playwright
Open Command Prompt as `AirKitchenBot` in `C:\Users\AirKitchenBot\Desktop\Web scrapping`:
```cmd
call cloud-deployment\install_dependencies.bat
```
This runs:
- `pip install -r requirements.txt`
- `pip install playwright flask requests schedule gspread oauth2client`
- `playwright install chromium`

### 4.3 Verify Installation
Run:
```cmd
call cloud-deployment\verify_installation.bat
```
Confirm all checks pass (Python, Playwright Chromium, User32 access).

---

## SECTION 5: Browser Profile & Merchant Session Preparation

1. The 8 persistent profiles in `browser_profiles/` are already configured with your merchant cookies and session storage.
2. In the VM RDP session, launch the test inspection or start the application to inspect the browser windows:
   ```cmd
   python web_app.py
   ```
3. Observe all 8 Chromium windows launch and snap into their designated grid positions on the 1080p desktop.
4. **Session Verification:** Check if GrabFood and Foodpanda merchant portals load directly into the active dashboard or if any 2FA/SMS prompt appears due to the new IP address.
5. If a store prompts for 2FA/SMS code, complete the one-time authentication manually in that window. Chromium will save the persistent session token in `browser_profiles/`.

---

## SECTION 6: Unattended Setup: AutoLogon & RDP Disconnection

### 6.1 Configure Microsoft Sysinternals AutoLogon
To allow the VM to resume automatically after a host restart:
1. Download `Autologon.exe` from official Microsoft Sysinternals.
2. Run `Autologon.exe` as Administrator.
3. Enter username: `AirKitchenBot`, domain: VM Computer Name, password: user password.
4. Click **Enable**.
*(Windows now encrypts credentials in LSA secrets and will automatically log into the interactive desktop upon boot).*

### 6.2 Configure Task Scheduler for Auto-Start
1. Open Task Scheduler (`taskschd.msc`).
2. Click **Create Task** (not Basic Task):
   - **General:** Name = `AirKitchen_AutoStart`; User = `AirKitchenBot`; Select **"Run only when user is logged on"** (CRITICAL: Do NOT select "Run whether user is logged on or not", as that forces Session 0).
   - **Triggers:** At log on of `AirKitchenBot` (set 30-second delay).
   - **Actions:** Start a program -> `cmd.exe /c "C:\Users\AirKitchenBot\Desktop\Web scrapping\start_app.bat"`.
   - **Conditions:** Uncheck "Stop if computer ceases to be idle"; uncheck "Stop if running longer than...".
   - **Settings:** Allow task to be run on demand; If task fails, restart every 5 minutes.

### 6.3 Disconnecting RDP Without Locking the Session (`tscon`)
**DO NOT close RDP by clicking the top "X" bar.**

Instead, use the included disconnect script on the VM desktop:
```cmd
call cloud-deployment\disconnect_rdp.bat
```
*(This transfers the active GUI session to the virtual console using `tscon.exe %sessionname% /dest:console`. Your RDP client disconnects, while the VM desktop remains 100% active, rendered, and unlocked).*

---

## SECTION 7: Cloudflare Tunnel & Remote Client Access

1. Open Command Prompt on the VM and start the Cloudflare live tunnel:
   ```cmd
   call start_public_live_tunnel.bat
   ```
2. Note the generated public URL (e.g., `https://xxxx.trycloudflare.com` or your custom domain if configured).
3. Open the URL on your phone or local PC:
   - Verify the sales dashboard displays live store data.
   - Confirm Google Sheets updates are received.
4. To secure the public dashboard so only your client can access it, enable **Cloudflare Access (Zero Trust)** with email OTP pin codes.

---

## SECTION 8: Validation & Verification Tests

### Test 1: Hourly Scrape Verification
Leave the scraper running and disconnect via `disconnect_rdp.bat`. Wait 65 minutes.
- Check Google Sheets on your phone: Are new sales records added on the hour?
- Check the Cloudflare dashboard URL: Has the "Last Updated" timestamp advanced?

### Test 2: RDP Disconnection Test
1. Reconnect via RDP.
2. Verify all 8 browser windows are still alive and healthy in Task Manager.
3. Disconnect again using `disconnect_rdp.bat`.

### Test 3: VM Reboot Recovery Test
1. In RDP, open PowerShell as Administrator and run `Restart-Computer -Force`.
2. Wait 3 minutes.
3. Check the Cloudflare Tunnel URL from your local PC.
4. If the dashboard comes online and sales sync resumes automatically without logging in via RDP, **unattended reboot recovery is 100% operational**.

---

## SECTION 9: Rollback Procedure (If Migration is Paused)

If any unexpected obstacle occurs during cloud testing:
1. Simply close the VM or shut it down.
2. Turn your personal PC back on.
3. Double-click `start_app.bat` and `start_public_live_tunnel.bat` on your local PC.
4. Your existing scraper resumes normal operation immediately with zero data loss or profile drift.
