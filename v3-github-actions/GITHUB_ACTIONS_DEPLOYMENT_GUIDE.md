# AirKitchen V3 — GitHub Actions Deployment & Operations Guide

**System:** AirKitchen Multi-Store Sales Dashboard V3 (GitHub Actions Edition)  
**Execution Target:** GitHub-Hosted Linux Runners (`ubuntu-latest`)  
**Dashboard Target:** Cloudflare Pages (Static Serverless Edge Hosting)  
**Author:** Senior DevOps & Automation Specialist  
**Date:** 2026-10-16  

---

## 1. Prerequisites & Account Setup

1. **GitHub Account:** A standard GitHub account with a **Private Repository** (e.g., `airkitchen-v3-automation`).
2. **Cloudflare Account:** Free account on `cloudflare.com` for Cloudflare Pages dashboard hosting.
3. **Google Sheets Webhook URL:** The existing Google Apps Script execution URL.

---

## 2. Setting Up GitHub Secrets

In your private GitHub repository, navigate to:
**Settings ──► Secrets and variables ──► Actions ──► New repository secret**

| Secret Name | Purpose | Example Value |
|---|---|---|
| `TEST_WEBHOOK_URL` | Used for safe pre-production testing | `https://script.google.com/macros/s/TEST.../exec` |
| `PRODUCTION_WEBHOOK_URL` | Live Google Sheets webhook | `https://script.google.com/macros/s/LIVE.../exec` |
| `STATIC_PROXY_URL` | (Optional) Fixed IP proxy to prevent 2FA challenges | `http://user:pass@proxy.provider.com:8080` |

---

## 3. Step-by-Step Deployment Procedure

### Step 1: Initialize Git Repository
In the `v3-github-actions/` directory:
```bash
git init
git add .
git commit -m "feat: AirKitchen V3 GitHub Actions Scraper"
git branch -M main
git remote add origin https://github.com/<YOUR_USERNAME>/airkitchen-v3-automation.git
git push -u origin main
```
*(Verify `.gitignore` is active; confirm no `browser_profiles/` or `.env` files are pushed).*

---

### Step 2: Perform Manual Test Dispatch (Mock Mode)
1. Go to the **Actions** tab in your GitHub repository.
2. Select **AirKitchen Scheduled Scraper** in the left sidebar.
3. Click **Run workflow**:
   - `dry_run`: **true**
   - `eod`: **false**
   - `mock_mode`: **true**
4. Click **Run workflow**.
5. Once complete (~60–80 seconds), click into the run and download the **`run-summary`** artifact.
6. Verify that `run_summary.json` shows status `success` and correctly calculated branch figures.

---

### Step 3: Deploy Dashboard to Cloudflare Pages (₱0/month)
1. Log in to your Cloudflare Dashboard.
2. Navigate to **Workers & Pages ──► Create Application ──► Pages ──► Connect to Git**.
3. Select your private `airkitchen-v3-automation` repository.
4. Configure build settings:
   - **Framework preset:** `None`
   - **Build command:** *(leave empty)*
   - **Build output directory:** `web`
5. Click **Save and Deploy**.
6. Cloudflare will assign a permanent public HTTPS URL (e.g., `https://airkitchen-sales.pages.dev`).
7. Protect the URL with **Cloudflare Access** (Zero Trust) to restrict access to your client's email via OTP.

---

### Step 4: Enabling Scheduled Automation (When Approved)
Open `.github/workflows/airkitchen-scheduled-scrape.yml` and uncomment the `schedule:` block:

```yaml
on:
  workflow_dispatch:
  schedule:
    # Runs hourly during store hours: 9:00 AM to 10:00 PM Manila Time (1:00 to 14:00 UTC)
    - cron: '0 1-14 * * *'
```

Commit and push the change:
```bash
git commit -am "chore: enable scheduled store hours scraping"
git push origin main
```
GitHub Actions will now execute the scraper automatically every hour during business hours without your PC running!

---

## 4. Emergency Disabling & Rollback Runbook

If any portal challenge occurs or you wish to revert to local operation:

### To Pause GitHub Actions Automation:
1. Navigate to the **Actions** tab in your GitHub repository.
2. Click **AirKitchen Scheduled Scraper** in the sidebar.
3. Click the **`...`** (three dots) button in the upper right.
4. Select **Disable workflow**.
*(Automation halts instantly with zero lingering processes).*

### To Resume Version 1 (Local PC):
1. Turn on your personal Windows PC.
2. Double-click `start_app.bat` and `start_public_live_tunnel.bat`.
3. Your original Windows scraper resumes immediately with 100% data integrity.
