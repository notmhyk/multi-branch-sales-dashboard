# Cloud Provider Comparison & Sizing Analysis
## Multi-Store Sales Dashboard — AirKitchen
### Objective Pricing, Licensing, and Architecture Evaluation for Windows Server 2022 Hosting

**Date:** 2026-10-16  
**Target Specification:** 4 vCPU, 8 GB to 16 GB RAM, 80 GB SSD, Windows Server 2022  
**Purpose:** Unattended hosting of 8 persistent Chromium profiles, Playwright automation, and Flask dashboard  

---

## 1. Provider Comparison Matrix

*Note: All prices are standard public pricing estimates as of 2025/2026 for Windows Server instances with Microsoft licensing included.*

| Provider | Instance Tier / Plan | Specs (vCPU / RAM / SSD) | Windows Server License | Estimated Monthly Cost | Bandwidth Included | Free Trial / Credit | Verdict & Suitability |
|---|---|---|---|---|---|---|---|
| **Kamatera** | Customized Cloud VPS | **4 vCPU / 8 GB RAM / 80 GB SSD** | Included (~$15/mo in price) | **~$45 – $52 / mo** | 5 TB / mo (5000 GB) | 30-Day Free Trial ($100 credit) | **TOP PICK (Value & Flexibility):** Per-minute billing, 30-day trial, instant RAM scaling, datacenter in Hong Kong/Singapore for low latency to Philippines. |
| **Kamatera** | Customized Cloud VPS | **4 vCPU / 16 GB RAM / 100 GB SSD** | Included | **~$68 – $76 / mo** | 5 TB / mo | 30-Day Free Trial ($100 credit) | **RECOMMENDED FOR 24/7 PRODUCTION:** Generous RAM ensures no tab crashes. |
| **Vultr** | Cloud Compute (General Purpose) | 4 vCPU / 16 GB RAM / 160 GB NVMe | Included (+$16/mo Windows fee) | **~$76 – $84 / mo** | 5 TB / mo | $100 credit promotions common | **STRONG CONTENDER:** High-speed NVMe, Singapore datacenter, native custom ISO support, easy snapshotting. |
| **Hetzner Cloud** | CPX41 + Custom Windows ISO | 8 vCPU (shared) / 16 GB RAM / 240 GB SSD | BYOL (Bring Your Own License) | **~$35 – $42 / mo** | 20 TB / mo | No formal trial | **BUDGET OPTION (Requires BYOL):** Hetzner does not resell Windows Server on cloud instances; requires custom Windows install/license key. Excellent raw hardware value. |
| **Amazon Web Services (AWS)** | EC2 `t3.xlarge` (Windows) | 4 vCPU / 16 GB RAM / 100 GB gp3 | Included in hourly rate | **~$135 – $155 / mo** | 100 GB free egress; $0.09/GB after | AWS Free Tier (12 mo on t2.micro, but insufficient specs) | **EXPENSIVE:** High egress data costs and CPU burst credit management (`t3` throttling risks under continuous scraping). |
| **Microsoft Azure** | Virtual Machine `B4ms` / `D4s_v5` | 4 vCPU / 16 GB RAM / 128 GB Premium SSD | Included in PAYG rate | **~$120 – $145 / mo** | 100 GB free egress | $200 free credit (30 days) | **SOLID ENTERPRISE, BUT PRICEY:** First-class native Windows Server support, excellent portal console, but ongoing compute cost is 2x Kamatera/Vultr. |
| **Google Cloud (GCP)** | Compute Engine `e2-standard-4` | 4 vCPU / 16 GB RAM / 100 GB Balanced SSD | Windows Server license fee added | **~$130 – $150 / mo** | 100 GB free egress; $0.12/GB after | $300 credit (90 days) | **EXPENSIVE:** Ongoing operational costs remain high once promotional credits expire. |

---

## 2. In-Depth Provider Evaluation

### A. Kamatera (Recommended Choice)
* **Strengths:**
  1. **30-Day Free Trial ($100 credit):** Allows full end-to-end testing of the 8 browser contexts and Cloudflare Tunnel without spending any money upfront.
  2. **Custom Resource Sliders:** You are not locked into predefined rigid instance tiers. You can allocate 4 vCPUs and 8 GB RAM, and if memory utilization crosses 80%, dial it up to 16 GB RAM with a simple reboot.
  3. **Southeast Asia Presence:** Datacenters in Hong Kong and Singapore provide <40ms ping times to Manila (GrabFood/Foodpanda merchant portals).
  4. **Official Windows Licensing:** Microsoft SPLA Windows Server 2022 licenses are fully compliant and integrated into the monthly price.
* **Weaknesses:**
  - UI is utilitarian compared to AWS/Azure, but clean and fast.

### B. Vultr
* **Strengths:**
  - One-click Windows Server 2022 deployment.
  - Very fast NVMe storage ensures rapid profile read/write cycles.
  - Transparent monthly pricing with high bandwidth quotas.
* **Weaknesses:**
  - Slightly higher entry cost than Kamatera for custom granular sizing.

### C. Big 3 Hyperscalers (AWS, Azure, GCP)
* **Analysis:**
  While AWS and Azure offer world-class reliability, their pricing models are prohibitive for this specific workload:
  - An instance with 4 vCPU, 16 GB RAM, and Windows Server licensing costs **$120 – $155 per month**.
  - Additionally, outbound bandwidth (egress) is metered at $0.09 – $0.12 per GB.
  - For an independent sales scraper and dashboard, paying $1,500+ annually is unnecessary when equivalent virtualized hardware costs $500 – $700 annually on specialized cloud VPS providers.

---

## 3. Decision Framework & Strategic Recommendations

### Recommendation 1: The Zero-Cost Proof of Concept (PoC)
1. Sign up for the **Kamatera 30-day Free Trial** (or Vultr promotional credit).
2. Deploy a **Windows Server 2022 Datacenter** instance with **4 vCPU and 16 GB RAM** in the Singapore or Hong Kong datacenter.
3. Test all 8 browser profiles and automated runs without spending personal funds.

### Recommendation 2: Production Sizing & Target Budget
* **Target Spec:** 4 vCPU / 16 GB RAM / 80 GB SSD
* **Expected Real Monthly Cost:** **$68 to $76 / month** (all-inclusive: CPU, RAM, NVMe storage, 5 TB bandwidth, and official Microsoft Windows Server 2022 license).
* **If scaling down to save budget:** 4 vCPU / 8 GB RAM at **~$48 / month**, provided an 8 GB pagefile is active.
