# Windows VM Requirements & Resource Sizing Analysis
## Multi-Store Sales Dashboard — AirKitchen
### Based on Empirical Non-Disruptive Measurements on Active Windows Production Machine

**Date:** 2026-10-16  
**Methodology:** Live `Get-Process`, `Get-CimInstance`, and disk analysis on active host running 8 browser contexts.  

---

## 1. Live Empirical Measurements (Current Windows PC)

The following metrics were captured directly from the running host without interrupting active scraping:

| Resource Component | Measured Footprint | Observations & Process Count |
|---|---|---|
| **Active Chromium Processes** | **5,412 MB (~5.41 GB)** | **68 active processes** across 8 persistent profiles (GPU process, renderer processes, network service, utility workers) |
| **Python Runtimes (`python.exe`)** | **~180 MB** | Flask web app, scraper engine loop, Google Sheets sync thread, sheets watcher |
| **Cloudflare Tunnel (`cloudflared.exe`)** | **~45 MB** | Outbound lightweight QUIC/TLS tunnel |
| **Browser Profiles Disk Footprint** | **1,940 MB (~1.94 GB)** | 8 profile directories under `browser_profiles/` (IndexedDB, cookies, cache, local storage) |
| **Application & Log Files** | **~120 MB** | Python scripts, CSV data, EOD JSON snapshots, historical log files |
| **Windows OS Baseline Overhead** | **~2,000 MB (~2.0 GB)** | Typical Windows Server 2022 idle footprint (services, kernel, DWM, LSASS) |

### Aggregate Active RAM Footprint
$$\text{Total Active RAM} = \text{OS}(2.0\,\text{GB}) + \text{Chromium}(5.41\,\text{GB}) + \text{Python/Tunnel}(0.23\,\text{GB}) = \mathbf{7.64\,\text{GB}}$$

---

## 2. Evaluation of VM Sizing Tiers

### Tier 1: 2 vCPU / 8 GB RAM
* **Cost:** Lowest ($25 – $40/mo depending on provider)
* **CPU Evaluation:** 2 vCPU will experience spikes to 100% utilization when the hourly scraper triggers and sweeps across 8 stores in parallel or rapid succession.
* **RAM Evaluation:** With 7.64 GB active memory required, 8 GB leaves less than 360 MB of free physical RAM.
* **Risks:** 
  - Windows paging thrashing (constant pagefile swapping to disk).
  - High risk of Chromium tabs crashing with `STATUS_BREAKPOINT` or `Out of Memory` during large report DOM extraction.
* **Verdict:** **NOT RECOMMENDED** for production reliability.

### Tier 2: 4 vCPU / 8 GB RAM
* **Cost:** Moderate ($45 – $65/mo)
* **CPU Evaluation:** 4 vCPU provides ample compute to manage 68 Chromium sub-processes, DOM parsing, and Flask requests concurrently.
* **RAM Evaluation:** Same critical memory bottleneck as Tier 1 (only ~360 MB headroom).
* **Verdict:** Marginal; could function with aggressive Windows swapfile on NVMe, but prone to memory-pressure instability over multi-day unattended runs.

### Tier 3: 4 vCPU / 16 GB RAM
* **Cost:** Standard Cloud Production ($60 – $95/mo)
* **CPU Evaluation:** Excellent; headroom for 8 browser contexts running simultaneously while serving client dashboard requests.
* **RAM Evaluation:** 7.64 GB active footprint against 16 GB leaves **~8.3 GB of uncommitted RAM**. This accommodates Chromium heap growth, image caches, Windows OS file cache, and background Google Sheets serialization without any paging degradation.
* **Verdict:** **RECOMMENDED CONFIGURATION FOR GUARANTEED 24/7 STABILITY.**

---

## 3. Comprehensive Resource Requirements Summary

| Resource | Minimum Acceptable | Recommended (Production 24/7) | Rationale |
|---|---|---|---|
| **Operating System** | Windows Server 2022 Datacenter / Standard (x64) | Windows Server 2022 Standard (x64) | Full User32 Win32 API support, Long-Term Servicing Channel (LTSC), modern Chromium compatibility |
| **vCPU** | 2 vCPU (Dedicated or high burst) | **4 vCPU** | Prevents GUI stutter and timeout errors during parallel store DOM scraping |
| **System RAM** | 8 GB (with 8 GB pagefile) | **16 GB** | Measured 8-profile footprint is ~5.4 GB; 16 GB prevents tab OOM crashes |
| **Disk Storage** | 60 GB SSD | **80 GB – 100 GB NVMe SSD** | OS requires ~32 GB; Profiles require ~2 GB; Pagefile requires 8-16 GB; Logs & backups require 5 GB |
| **Network Egress** | 100 GB / month | **500 GB – 1 TB / month** | 8 store portals refreshing hourly + client dashboard traffic consumes ~15–30 GB/month |
| **Network Speed** | 50 Mbps | **100+ Mbps** | Smooth RDP session management and quick portal page loads |

---

## 4. Disk Partitioning & Layout Plan

```
C:\ (System Drive - 80 GB+)
├── Windows/                     (32 GB - OS & updates)
├── pagefile.sys                 (8-16 GB - Virtual memory buffer)
└── Users\
    └── AirKitchenBot\
        └── Desktop\
            └── Web scrapping\   (Application directory)
                ├── browser_profiles/  (2 GB - 8 merchant profile caches)
                ├── cloud-deployment/  (Deployment scripts & documentation)
                ├── logs/              (Rotating execution logs)
                └── [source scripts]   (Read-only untouched application files)
```

---

## 5. Cost-Optimization Recommendation

If budget is strictly limited:
1. Start with a **4 vCPU / 8 GB RAM** instance only if the provider supports **instant 1-click vertical scaling to 16 GB RAM** (e.g., Kamatera, Hetzner, or Vultr).
2. Configure a dedicated 8 GB Windows Pagefile on NVMe storage.
3. If any Chromium memory allocation errors appear in the logs during the first 48 hours, scale the RAM to 16 GB immediately.
