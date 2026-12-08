# AirKitchen Sales Dashboard V2 — Cloud Deployment Guide
## Complete Cloud-Native Operator Runbook for Oracle Always Free ARM64 & Linux VPS

**Project Version:** 2.0 Cloud Edition  
**Target Environments:**
1. **Primary (₱0/mo):** Oracle Cloud Always Free (Ampere A1 ARM64, 4 OCPU, 24 GB RAM, Ubuntu 22.04 LTS)
2. **Alternative (<₱500/mo):** Low-cost x86_64 Linux VPS (Hetzner, RackNerd, DigitalOcean, Vultr)

---

## 1. Cloud Architecture Overview

```
┌────────────────────────────────────────────────────────────────────────┐
│                        LINUX CLOUD SERVER                              │
│                                                                        │
│   ┌──────────────────────────────────────────────────────────────┐     │
│   │  systemd / Docker Container (airkitchen-sales-v2)             │     │
│   │                                                              │     │
│   │   ┌──────────────────────┐        ┌──────────────────────┐   │     │
│   │   │ Playwright Headless  │        │ Flask Dashboard      │   │     │
│   │   │ Chromium Engine      │◄───────┤ (web_app.py :5000)   │   │     │
│   │   └──────────┬───────────┘        └──────────┬───────────┘   │     │
│   │              │                               │               │     │
│   │              ▼                               │               │     │
│   │   ┌──────────────────────┐                   │               │     │
│   │   │ Persistent Profiles  │                   │               │     │
│   │   │ (browser_profiles/)  │                   │               │     │
│   │   └──────────────────────┘                   │               │     │
│   └──────────────────────────────────────────────┼───────────────┘     │
│                                                  │                     │
│                                                  ▼                     │
│                                      ┌──────────────────────┐          │
│                                      │  cloudflared tunnel  │          │
│                                      └───────────┬──────────┘          │
└──────────────────────────────────────────────────┼─────────────────────┘
                                                   │ (Encrypted Outbound TLS)
                                                   ▼
                                       ┌──────────────────────┐
                                       │ Cloudflare Edge Net  │
                                       │ (Zero Open In Ports) │
                                       └───────────┬──────────┘
                                                   │
                                                   ▼
                                       ┌──────────────────────┐
                                       │ Client Mobile / Web  │
                                       │   24/7 Live Access   │
                                       └──────────────────────┘
```

---

## 2. Option A: Docker Deployment (Recommended for Speed & Portability)

### Step 1: Install Docker & Docker Compose on Linux
```bash
# Update system packages
sudo apt-get update && sudo apt-get upgrade -y
sudo apt-get install -y curl git ufw

# Install Docker via official script
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
newgrp docker

# Verify Docker installation
docker --version
docker compose version
```

### Step 2: Transfer V2 Files to the Server
From your development workstation:
```bash
# Example using rsync / scp
scp -r v2-cloud-edition/ ubuntu@<YOUR_SERVER_IP>:/opt/airkitchen-v2
```

### Step 3: Configure Environment Variables
```bash
cd /opt/airkitchen-v2
cp .env.example .env
nano .env
```
Ensure:
```ini
HOST=0.0.0.0
PORT=5000
HEADLESS=true
DRY_RUN=true       # Keep true until verified!
NO_BROWSER=true
TZ=Asia/Manila
```

### Step 4: Build and Start Container
```bash
docker compose up -d --build
```

### Step 5: Verify Container Health
```bash
docker compose ps
docker compose logs -f
curl http://localhost:5000/api/health
```

---

## 3. Option B: Native systemd Deployment (Without Docker)

### Step 1: System Package Prerequisites
```bash
sudo apt-get update
sudo apt-get install -y python3 python3-pip python3-venv tzdata curl

# Set server timezone to Asia/Manila
sudo timedatectl set-timezone Asia/Manila
```

### Step 2: Setup Application Directory and Virtualenv
```bash
sudo mkdir -p /opt/airkitchen-v2
sudo chown -R $USER:$USER /opt/airkitchen-v2
cp -r v2-cloud-edition/* /opt/airkitchen-v2/

cd /opt/airkitchen-v2
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Install Playwright Chromium with system dependencies
playwright install-deps chromium
playwright install chromium
```

### Step 3: Install systemd Service
```bash
sudo cp systemd/airkitchen.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable airkitchen.service
sudo systemctl start airkitchen.service
```

### Step 4: Monitor Service
```bash
sudo systemctl status airkitchen.service
journalctl -u airkitchen.service -f
```

---

## 4. Merchant Session & Profile Initialization

GrabFood and Foodpanda sessions depend on the persistent profiles in `browser_profiles/`.

### Recommended Session Transfer Workflow:
1. **Archive Local Profiles:**
   On your local machine, zip the existing working profile folders from V1:
   ```powershell
   Compress-Archive -Path "browser_profiles\*" -DestinationPath "profiles_transfer.zip"
   ```
2. **Transfer to Cloud Server:**
   ```bash
   scp profiles_transfer.zip ubuntu@<SERVER_IP>:/opt/airkitchen-v2/
   unzip profiles_transfer.zip -d /opt/airkitchen-v2/browser_profiles/
   ```
3. **One-Time Headed Inspection (If 2FA is Triggered):**
   If GrabFood or Foodpanda detects the new datacenter IP and prompts for SMS/email 2FA:
   - Temporarily start Xvfb with VNC or SSH X11 forwarding:
     ```bash
     ssh -X ubuntu@<SERVER_IP>
     HEADLESS=false python web_app.py
     ```
   - Complete the one-time SMS verification. Cookies and tokens are saved in `browser_profiles/` and persist across all subsequent headless runs.

---

## 5. Cloudflare Tunnel Integration (Secure 24/7 Client Access)

To allow your client to view the dashboard without opening public firewall ports on your VM:

1. **Install `cloudflared` on Linux:**
   ```bash
   curl -L --output cloudflared.deb https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb
   # (For ARM64, use cloudflared-linux-arm64.deb)
   sudo dpkg -i cloudflared.deb
   ```
2. **Run Quick Tunnel:**
   ```bash
   cloudflared tunnel --url http://localhost:5000
   ```
3. **Or Run Named Tunnel as a System Service:**
   ```bash
   sudo cloudflared service install <YOUR_TUNNEL_TOKEN>
   sudo systemctl start cloudflared
   ```
4. **Access Control:** Enable **Cloudflare Zero Trust** with email OTP authentication to ensure only authorized client emails can access the URL.

---

## 6. Pre-Production Validation & Production Cutover Plan

### Verification Phase:
1. Verify `/api/health` returns HTTP 200:
   ```bash
   curl -s http://localhost:5000/api/health | jq .
   ```
2. Run an on-demand test scrape:
   ```bash
   curl -X POST http://localhost:5000/api/scrape_all
   ```
3. Verify that logs display:
   `[Google Sheets DRY-RUN] Validated payload for [X:00 PM]. Live sync bypassed (dry_run=True).`
4. Confirm sales figures match your expectation on the web dashboard.

### Production Cutover Phase:
1. Turn off the scraper on your local Windows PC (`stop_all.bat`).
2. In `/opt/airkitchen-v2/.env`, change:
   ```ini
   DRY_RUN=false
   ```
3. Restart the V2 service:
   ```bash
   # If using systemd:
   sudo systemctl restart airkitchen.service

   # If using Docker:
   docker compose restart
   ```
4. Check Google Sheets on the next hour: confirm that live sales rows update automatically.
5. Your personal PC can now be completely shut down!
