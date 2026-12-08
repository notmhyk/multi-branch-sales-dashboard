# Cloud Cost Estimate
## Multi-Store Sales Dashboard — AirKitchen

**Currency:** USD per month (approximate, as of late 2026)
**Requirement:** Windows Server x86_64, min 2 vCPU / 8 GB RAM / 40 GB SSD, persistent RDP or background session.

---

## Why Windows Server Is Required

The scraper uses `ctypes.windll.user32` (Win32 API) for window tiling and management.
This means **Linux is not an option** without modifying the existing application code.
Only a Windows Server environment can run the application unchanged.

---

## Option Comparison

### 1. Kamatera (RECOMMENDED — Cheapest)
- Website: https://www.kamatera.com
- Plan: 2 vCPU, 8 GB RAM, 50 GB SSD, Windows Server 2022
- Estimated Cost: **$30–50 USD/month** (billed hourly or monthly)
- Pros: Flexible specs, Windows included, global datacenters, hourly billing
- Cons: Less well-known than AWS/Azure/GCP; support may be slower
- Note: Offers a 30-day free trial

### 2. Hetzner Cloud + Windows License (Budget Option)
- Website: https://www.hetzner.com/cloud
- Plan: CPX31 (4 vCPU, 8 GB RAM, 160 GB SSD)
- Base server cost: ~$13–18 USD/month
- Windows Server license: ~$15–20 USD/month (BYOL or Hetzner Windows option)
- Estimated Total: **$25–40 USD/month**
- Pros: Excellent price-to-performance; reliable European provider
- Cons: Hetzner's Windows offering is limited; may require a separate license key
- Note: Check current Hetzner Windows availability before ordering

### 3. Microsoft Azure (B-Series)
- Plan: B2s — 2 vCPU, 4 GB RAM (minimum, may need B2ms at 8 GB)
- B2ms — 2 vCPU, 8 GB RAM, Windows Server 2022 included
- Estimated Cost: **$70–95 USD/month** (on-demand)
- Reserved 1-year: ~$50–65 USD/month
- Pros: Enterprise support; native Windows; excellent RDP tooling; Azure Bastion available
- Cons: More expensive; complex billing

### 4. Google Cloud Platform (GCP)
- Plan: e2-standard-2 — 2 vCPU, 8 GB RAM, Windows Server included
- Estimated Cost: **$75–100 USD/month** (on-demand)
- 1-year commitment: ~$55–75 USD/month
- Pros: Reliable; global regions; good monitoring tools (Cloud Monitoring)
- Cons: Expensive for Windows; requires billing account with credit card

### 5. Amazon AWS
- Plan: t3.large — 2 vCPU, 8 GB RAM, Windows Server included
- Estimated Cost: **$80–120 USD/month** (on-demand)
- Reserved 1-year: ~$50–70 USD/month
- Pros: Industry standard; mature ecosystem; many tools
- Cons: Expensive for Windows; complex console for beginners

---

## Storage Cost Notes

All estimates above assume the minimum storage for the plan.
Browser profiles are ~1–2 GB each x 8 = ~16 GB total.
App files, logs, CSV records: ~5–10 GB.
Recommended minimum: **40 GB SSD** (included in most plans above).

---

## Bandwidth / Egress Notes

Scraping GrabFood and Foodpanda is HTTPS traffic to external sites.
Google Sheets webhook sends small JSON payloads.
Cloudflare Tunnel egress is handled by Cloudflare (no direct billing).
Most plans include 1–10 TB free egress/month — far more than this app will use.

---

## FINAL RECOMMENDATION

| Provider | Monthly Cost | Recommended? |
|---|---|---|
| **Kamatera** | ~$30–50 | YES — cheapest with Windows included |
| **Hetzner + license** | ~$25–40 | YES — cheapest if you obtain a Windows license |
| Azure | ~$70–95 | Optional — better support, higher cost |
| GCP | ~$75–100 | Optional — familiar console, higher cost |
| AWS | ~$80–120 | Optional — most expensive |

**Start with Kamatera** for the lowest monthly cost while preserving full Windows Server compatibility.

---

## Important: Windows Desktop Session

When running `headless: false` on a cloud VM, you need an active Windows session.
Options:
1. **RDP session left connected** — works but disconnecting may minimize/hide windows.
2. **Console session** — some providers offer a VNC/SPICE console that stays persistent.
3. **Windows Task Scheduler with "Run only when user is logged on"** — maintains a session.
4. **Configure RDP session to not lock/disconnect** via Group Policy.

See `DEPLOYMENT_GUIDE.md` — Section 9 for RDP session persistence instructions.
