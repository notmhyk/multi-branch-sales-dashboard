# Unattended Desktop Operation Assessment
## Multi-Store Sales Dashboard — AirKitchen
### Deep-Dive Engineering Analysis on Windows Server GUI Automation & RDP Session Lifecycles

**Date:** 2026-10-16  
**Status:** Complete Technical Assessment  
**Author:** Senior Windows Cloud & Playwright Deployment Specialist  

---

## Executive Summary

The AirKitchen Sales Scraper relies on:
1. **Visible (headed) Chromium browser contexts** (Playwright `headless=False`).
2. **Win32 User32 APIs** (`EnumWindows`, `SetWindowPos`, `SystemParametersInfoW`) for window management and positioning on launch.
3. **DOM-based Playwright navigation & evaluation** (`page.query_selector`, `page.evaluate`, CSS selectors) for hourly and EOD automated scraping cycles.

Because the automation is headed and invokes desktop window management APIs during browser launch, **it cannot run as a traditional Windows Service in Session 0**. It requires an **interactive Windows Desktop Session (Session 1+)**.

This document analyzes the exact behavior of Windows RDP sessions, desktop locking, VM reboots, and details the supported, secure infrastructure design required to keep the scraper running unattended 24/7 without keeping an RDP client connected on your local PC.

---

## 1. Lifecycle Analysis: What Happens in Windows When...

### A. An RDP Connection is Disconnected (Clicking "X" on RDP Client)
* **What Windows Does:**
  By default, when an administrator closes the RDP client window, the Remote Desktop session enters a "Disconnected" state. The user's processes remain running in memory in their session (e.g., Session 2). However, Windows Server detaches the virtual display driver, suspending the active GUI presentation surface.
* **Impact on Scraper:**
  - **DOM & Background Logic:** Playwright's CDP (Chrome DevTools Protocol) communication with Chromium continues over localhost sockets. Scraping with CSS selectors (`page.query_selector`, `page.evaluate`) continues to function because Chromium renders DOM internally.
  - **Window Repositioning (`snap_window`):** If the scraper or user attempts to launch new browser profiles or reposition windows while detached, Win32 calls like `SetWindowPos` or `GetWindowRect` can fail or report virtual dimensions (e.g., 0x0 or 1024x768 default fallbacks).
  - **Risk:** Some Chromium versions throttle rendering loops (timers, `requestAnimationFrame`) when minimized or headless without an active render surface.

### B. The Windows Desktop is Locked (`Win + L` or Inactivity Timeout)
* **What Windows Does:**
  Windows switches the interactive desktop to the secure desktop (`Winlogon`). The user desktop is preserved in the background, but drawing messages (`WM_PAINT`) and user input APIs (`SendInput`, `mouse_event`) are blocked by the OS security barrier.
* **Impact on Scraper:**
  - Since the automated scraping routine uses **DOM CSS selectors** rather than coordinate mouse clicks or OS keyboard simulation, standard scraping operations proceed.
  - However, if any page relies on canvas rendering or strict active-window visibility checks, scraping may hang or stall.

### C. The Windows User Signs Out (`Logoff`)
* **What Windows Does:**
  Windows systematically terminates all processes running under that session ID (`taskkill` / `WM_CLOSE` -> `WM_QUIT`), purges session memory, and unloads user registry hives.
* **Impact on Scraper:**
  - **FATAL.** Python, all 8 Chromium browsers, Flask, and the Cloudflare Tunnel process are instantly killed.
  - **Requirement:** The administrative user account on the VM must **never be logged off** during normal operation.

### D. The Cloud VM Reboots (Windows Updates, Host Migration, Crash)
* **What Windows Does:**
  All sessions are terminated. The VM boots into Session 0 (Services). It halts at the Windows Logon screen waiting for credentials. No interactive desktop session exists until a user authenticates.
* **Impact on Scraper:**
  - Without automated configuration, the scraper remains completely offline until someone manually connects via RDP and logs in.

---

## 2. Session 0 Isolation: Why Windows Services Cannot Run This Scraper

Since Windows Vista / Windows Server 2008, Microsoft enforces **Session 0 Isolation**:
- Services run exclusively in Session 0.
- Session 0 is strictly non-interactive: it has no display monitor, no graphical shell (`explorer.exe`), and cannot interact with any user desktop.
- If Playwright with `headless=False` is launched from a Windows Service or Task Scheduler configured with *"Run whether user is logged on or not"*, it is pushed to Session 0.
- In Session 0:
  1. `SetWindowPos` and `EnumWindows` fail or behave unpredictably.
  2. Chromium hardware acceleration and profile locks often crash.
  3. Screenshots or visual debugging become impossible.

**Conclusion:** Running the scraper as a standard Windows Service (e.g., via NSSM) in Session 0 is **incompatible** with the existing unmodified application.

---

## 3. The Solution: Unattended Interactive Session Architecture

To run the unmodified scraper 24/7 without an active RDP connection from your personal PC, two key components must be configured:

### Component 1: `tscon` Console Session Transfer (For Disconnecting RDP)
Instead of closing the RDP window with "X" (which leaves the session in a detached graphical state), you execute a single disconnect script that redirects the active RDP session to the VM's physical/virtual console:

```cmd
%windir%\System32\tscon.exe %sessionname% /dest:console
```

#### How it works:
1. `tscon.exe` (Terminal Services Configuration utility, built into all Windows Server versions) detects your current RDP session ID.
2. It transfers the session from the remote RDP virtual display adapter to the local VM console (`Session 1`).
3. The RDP client immediately closes on your personal PC.
4. **On the VM:** The desktop remains fully unlocked, running at full resolution (1920x1080), rendering graphics actively as if a physical monitor were plugged into the server.
5. All 8 browser windows remain visible and positioned on the virtual desktop. Win32 window APIs continue to work without restriction.

### Component 2: Secure AutoLogon + Task Scheduler (For Reboot Recovery)
To guarantee automatic recovery after a server reboot without requiring human intervention:

1. **Sysinternals AutoLogon (`Autologon.exe`):**
   - Developed by Microsoft Sysinternals (official Microsoft tool).
   - Stores encrypted logon credentials in the Local Security Authority (LSA) secrets (not plain text registry).
   - Upon VM boot, Windows Server automatically logs into the dedicated local service user (`AirKitchenBot`), initializing an interactive desktop session (`Session 1`) with `explorer.exe`.
2. **Task Scheduler Configuration:**
   - **Trigger:** "At log on of AirKitchenBot" (with a 30-second delay for network/DNS readiness).
   - **Option:** "Run only when user is logged on" (guarantees execution in the interactive desktop session, NOT Session 0).
   - **Action:** Execute `start_cloud_system.bat` which launches Flask, the scraper engine, and Cloudflare Tunnel.

---

## 4. Operational and Security Implications

| Aspect | Consideration | Recommended Mitigation |
|---|---|---|
| **Console Availability** | Leaving the session attached to console means anyone with direct hypervisor console access (e.g., cloud provider portal VNC) sees the desktop. | Cloud provider portal access must be protected with strong passwords and Multi-Factor Authentication (MFA). |
| **RDP Port Exposure** | Leaving TCP port 3389 open to the public internet attracts brute-force attacks. | **Do NOT open RDP to 0.0.0.0/0.** Connect RDP only via Cloudflare Tunnel (using `cloudflared access rdp`), Tailscale VPN, or strict IP whitelisting in the cloud firewall. |
| **Windows Lockout Policy** | Group Policy or default screen savers may attempt to lock the screen after 15 minutes of inactivity. | Set Power & Sleep to "Never" and disable the screen saver lock timeout on the local user account via standard Windows Settings or local GPO. |
| **Browser Process Leakage** | Long-running Chromium sessions over weeks can experience memory fragmentation. | A daily lightweight health-check script monitors RAM and verifies that all 8 browser profiles respond to heartbeats. |

---

## 5. Compatibility Verification Matrix for Unattended Operation

| Requirement | Scraper Dependency | Unattended Capability | Status |
|---|---|---|---|
| Persistent Profile State | IndexedDB, cookies in `browser_profiles/` | Remains on disk; unharmed by disconnection | **SUPPORTED** |
| Window Snapping (`snap_window`) | Win32 `SetWindowPos`, `EnumWindows` | Operates normally when redirected via `tscon /dest:console` | **SUPPORTED** |
| Hourly Scraping Loop | Python `schedule` / time loop | Operates independently of RDP connection | **SUPPORTED** |
| Google Sheets Sync | REST API over HTTPS | Operates in background Python thread | **SUPPORTED** |
| Cloudflare Tunnel | Outbound TLS connection to Cloudflare edge | Operates continuously in background | **SUPPORTED** |
| Personal PC Off | Completely detached | All operations execute on cloud VM CPU/RAM | **SUPPORTED** |

---

## 6. Phase 2 Verdict

**The existing application CAN reliably run unattended on a Windows Cloud VM without modifying any source code.**

The requirement for an interactive desktop session is completely satisfied using standard, Microsoft-supported Windows Server tools (`tscon.exe` and `Autologon.exe`), preserving 100% of the scraper's existing behavior, browser tiling, and Playwright execution.
