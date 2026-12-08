# AirKitchen V3 — GitHub Actions Authentication & Security Risk Analysis

**Subject:** Deep-Dive Investigation into Stateful Merchant Session Persistence on Ephemeral CI Runners  
**Target Portals:** GrabFood Merchant Portal (`merchant.grab.com`) & Foodpanda Partner Portal (`partner.foodpanda.com`)  
**Risk Level:** **HIGH** (The Single Greatest Operational Challenge of GitHub Actions Automation)  

---

## 1. The Core Conflict: Ephemeral Runners vs. Stateful Security

Modern food delivery merchant portals employ rigorous financial security and anti-fraud systems designed to protect restaurant payouts and merchant banking information.

GitHub-hosted runners operate on the exact opposite principle:

| Dimension | Food Delivery Portal Expectations | GitHub Actions Linux Runner Reality |
|---|---|---|
| **IP Address Continuity** | Consistent ISP / static IP from the store's geographic region (Philippines). | **Rotates every single run.** IPs belong to Microsoft Azure cloud datacenters across US/EU. |
| **Hardware Fingerprinting** | Consistent WebGL renderer, canvas hashes, CPU cores, device ID. | **Virtual CPU IDs change** dynamically across hypervisor hosts. |
| **Filesystem Persistence** | Persistent IndexedDB, LocalStorage, and Cookies on physical disk. | **Filesystem is destroyed** and wiped clean the instant the workflow finishes. |
| **Interactive Challenges** | Ability to complete SMS OTP, email pin, or CAPTCHA puzzle. | **Non-interactive headless environment.** Any human prompt results in immediate timeout. |

---

## 2. Analysis of Session State Restoration Options

### Option 1: Playwright `storage_state` (JSON File)
* **What it does:** Playwright can export cookies and localStorage origins to a JSON file via `context.storage_state(path="state.json")`.
* **The Limitation:**
  - `storage_state` **only** serializes HTTP cookies and LocalStorage key-value pairs.
  - **It does NOT serialize IndexedDB.** Modern single-page applications (especially Grab's React/Ant-Design merchant portal) store active device keys, crypto tokens, and offline state in **IndexedDB**.
  - Without IndexedDB state, the merchant frontend often detects an incomplete session and redirects the browser back to `/login`.

### Option 2: Encrypted Tarball of `browser_profiles/`
* **What it does:** Compress the entire Chromium user data directory (including IndexedDB, Service Workers, and Cache), encrypt it with AES-256 via GPG, and store it as a GitHub Secret or private artifact.
* **The Limitation:**
  - While this restores the full filesystem state, **it does not solve the IP address shift**.
  - When the restored session makes its first HTTP request to GrabFood or Foodpanda from a newly assigned Microsoft Azure IP, the merchant's risk engine triggers:
    > *"New device or location detected. An SMS verification code has been sent to your registered mobile number."*
  - Because GitHub Actions is completely unattended, the script waits for an element that never appears, hits the 40-second timeout, and fails.

---

## 3. Security & Compliance Risks of Storing Sessions in CI

| Threat Vector | Severity | Vulnerability Mechanism | Mitigation |
|---|---|---|---|
| **CI Secret Leakage** | Critical | If a workflow script has a bug (e.g. `set -x` or verbose logging), active merchant session tokens or cookies can be printed to public/private workflow logs. | Strict `.gitignore`, never print environment variables, mask sensitive keys. |
| **Cache Poisoning** | High | Using `@actions/cache` to store browser session data stores credentials in GitHub's shared cache infrastructure. Any contributor with write access can read cache contents. | Do NOT store unencrypted session profiles in GitHub Actions cache. |
| **Merchant Account Flagging** | Medium | Rapid successive logins originating from dozens of distinct Azure cloud datacenters in different countries can trigger automated security lockouts or temporary account suspensions by Grab or Foodpanda fraud systems. | Bound scraping intervals and route traffic through a static proxy if possible. |

---

## 4. Architectural Workarounds & Mitigations

If you choose to operate the scraper on GitHub Actions, you have two engineering options to overcome the IP churn blocker:

### Mitigation A: Fixed Static Residential / Datacenter Proxy (Recommended for GitHub Actions)
* Configure Playwright in `run_scheduled_scrape.py` to route all browser traffic through a **static IP proxy** located in Southeast Asia / Philippines:
  ```python
  browser = p.chromium.launch(
      headless=True,
      proxy={
          "server": "http://ph-static.proxyprovider.com:8080",
          "username": os.getenv("PROXY_USER"),
          "password": os.getenv("PROXY_PASS")
      }
  )
  ```
* **Why this works:** Every GitHub Actions runner—regardless of which Azure VM it runs on—exits to GrabFood and Foodpanda through the exact same static Philippines IP address. Session tokens remain valid, and 2FA triggers are minimized.

### Mitigation B: Self-Hosted Runner on a Low-Cost VPS
* Instead of using GitHub-hosted runners, connect a small $3.50/mo Linux VPS (or your home PC) as a **GitHub Self-Hosted Runner**.
* **Why this works:** The workflow is triggered and managed by GitHub Actions, but the code executes on your private server with a static IP and persistent `browser_profiles/`.

---

## 5. Authentication Risk Verdict

**VERDICT: CONDITIONAL GO (WITH PROXY OR STATIC RUNNER)**

* Attempting to run unattended merchant scraping on raw GitHub-hosted runners **without a static proxy** will experience frequent session dropouts whenever GrabFood or Foodpanda enforce IP-bound session security.
* If a static proxy or self-hosted runner is used, session persistence is robust and reliable.
