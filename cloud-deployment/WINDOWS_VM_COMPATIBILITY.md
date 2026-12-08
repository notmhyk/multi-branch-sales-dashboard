# Windows VM Compatibility Assessment
## Multi-Store Sales Dashboard — AirKitchen
### Based on READ-ONLY Source Code Analysis of scraper_engine.py

**Assessment Date:** 2026-10-16
**Source Inspected:** scraper_engine.py (2,540 lines), web_app.py (922 lines), config.json

---

## 1. Win32 API Dependency Verification

The following Win32 API calls were confirmed in scraper_engine.py:

| API Call | Line(s) | Called During | Windows Server 2022 Support |
|---|---|---|---|
| `ctypes.windll.user32.SystemParametersInfoW(0x0030,...)` | 31 | Browser launch (get screen area) | YES |
| `ctypes.windll.user32.EnumWindows(EnumProc, 0)` | 177 | Window snap (find HWND) | YES |
| `ctypes.windll.user32.SetWindowPos(hwnd,...)` | 184 | Window snap (position/resize) | YES |
| `ctypes.windll.user32.IsWindow(hwnd)` | 155, 182 | Window validation | YES |
| `ctypes.wintypes.RECT()` | 30 | Screen area structure | YES |
| `ctypes.windll.user32.GetWindowTextLengthW(h)` | 167 | Window title enumeration | YES |
| `ctypes.windll.user32.GetWindowTextW(h, buff, ...)` | 169 | Window title read | YES |

### Conclusion: All Win32 APIs Are Supported on Windows Server 2022

Windows Server 2022 ships with the full User32 DLL. Every API call made by the scraper is a standard User32 function that has existed since Windows XP and is fully supported on all Windows Server editions including 2019 and 2022.

**No Win32 compatibility issues exist between your local Windows 11/10 environment and Windows Server 2022.**

---

## 2. Critical Discovery: Win32 APIs Are NOT Called During Automated Scraping

This is a major finding that significantly impacts the deployment architecture.

### Win32 API Usage Map:

| Operation | Win32 APIs Used? | Called Automatically? |
|---|---|---|
| **Browser launch** (`launch_profile_browser`) | YES — SetWindowPos, EnumWindows | Only when launching browsers |
| **Window tiling** (`snap_window`, `snap_all_windows`) | YES — SetWindowPos, EnumWindows | Only on browser launch/retile |
| **Hourly automated scraping** (`scrape_store`, `scrape_all`) | NO — Pure DOM/CSS selectors | YES — runs every hour |
| **EOD automated scraping** | NO — Pure DOM/CSS selectors | YES — runs at midnight/1AM |
| **Google Sheets sync** | NO | YES — runs after every scrape |
| **Cloudflare dashboard serving** | NO | YES — continuous |

### What This Means:
- The Win32 APIs are called ONCE at startup when the 8 browsers are first launched and positioned.
- After browsers are launched and positioned, all subsequent hourly scraping uses ONLY Playwright DOM APIs.
- The `snap_window()` function is called with `ctypes.windll.user32.SetWindowPos` — this requires an active Windows desktop session where windows are visible.
- However, once browsers are launched and positioned, a disconnected (but not logged-out) RDP session preserves the browser windows in the session. Scraping continues.

---

## 3. Playwright Persistent Context Compatibility

| Feature | Requirement | Windows Server 2022 Status |
|---|---|---|
| `launch_persistent_context()` | Playwright Chromium | SUPPORTED |
| `user_data_dir` (profile path) | Windows file path format | SUPPORTED |
| `headless: false` | Visible desktop session | REQUIRES active session |
| `--window-position` and `--window-size` args | Chromium launch args | SUPPORTED |
| `--disable-blink-features=AutomationControlled` | Chromium flag | SUPPORTED |
| `ignore_default_args: ["--enable-automation"]` | Playwright option | SUPPORTED |
| `no_viewport: True` | Playwright option | SUPPORTED |
| `viewport: None` | Playwright option | SUPPORTED |

### Playwright on Windows Server 2022:
Playwright officially supports Windows Server 2022. Chromium can be installed via `playwright install chromium` on Windows Server 2022 without issues. All 8 persistent contexts can be launched simultaneously.

---

## 4. Browser Profile Transfer Compatibility

| Aspect | Assessment |
|---|---|
| Profile format | Windows Chromium user data directory format |
| Target format | Windows Chromium (same format) |
| Cross-platform transfer | NOT needed — Windows to Windows |
| Cookie/session compatibility | Same OS, same Chromium version — sessions should transfer cleanly |
| Risk of session expiry | Moderate — GrabFood and Foodpanda may invalidate sessions after inactivity or on new IP detection |

### Profile Transfer Verdict:
Since both source (your local PC) and destination (Windows Server VM) run the same Windows OS and the same Playwright Chromium, the browser profile directories will be 100% compatible in terms of format. The risk is that the **merchant platforms may invalidate sessions** when they detect a new IP address. Plan for possible re-login after transfer.

**Profile sizes measured from live system:**
- grab_1: 113.68 MB
- grab_2: 107.50 MB
- grab_3: 103.08 MB
- grab_4: 77.58 MB
- panda_1: 385.17 MB
- panda_2: 372.33 MB
- panda_3: 375.69 MB
- panda_4: 373.01 MB
- **TOTAL: ~1.91 GB**

---

## 5. Desktop Resolution and DPI Dependencies

### Source Code Analysis:
The scraper calculates window positions via `get_dynamic_quadrants()` using `get_screen_work_area()`.

```python
def get_screen_work_area() -> dict:
    """Returns usable screen area excluding the Windows taskbar."""
    try:
        rect = ctypes.wintypes.RECT()
        if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(rect), 0):
            w = rect.right - rect.left
            h = rect.bottom - rect.top
            if w > 400 and h > 300:
                return {"x": rect.left, "y": rect.top, "width": w, "height": h}
    except Exception:
        pass
    return {"x": 0, "y": 0, "width": 1280, "height": 680}  # Fallback
```

### Finding:
- The window layout ADAPTS to whatever screen resolution the VM provides.
- Hardcoded fallback is 1280x680 if the API fails.
- The scraper does NOT require any specific resolution.
- It does NOT use hardcoded pixel coordinates for clicking — all interactions are CSS selector-based.
- DPI scaling does NOT affect CSS selector-based scraping.

**Verdict: No resolution or DPI dependency. Works on any Windows Server display configuration.**

---

## 6. Interactive Session Dependency

### Source Code Analysis:
`headless: false` in config.json means browser windows are created as visible Windows UI windows.

The `snap_window()` function uses `ctypes.windll.user32.SetWindowPos()` to position windows on screen.
The `ctypes.windll.user32.EnumWindows()` callback iterates over existing desktop windows to find each Chromium window by title.

### Requirements:
- **Browser LAUNCH**: Requires an interactive Windows desktop session where windows can be created and moved.
- **Automated SCRAPING**: Does NOT require the session to be active or focused — `page.reload()`, `page.evaluate()`, `page.locator()` work on backgrounded Playwright pages even without a focused window.
- **Window SNAP on relaunch**: If browsers crash and need to be relaunched, an interactive session is needed.

**Bottom line: The interactive session is required at startup time and for browser re-launch. The scraping itself can continue in a disconnected (but not logged-out) RDP session.**

---

## 7. Windows Server Licensing and Browser Installation

| Item | Status |
|---|---|
| Windows Server 2022 Standard Edition | Available on major cloud providers |
| Playwright Chromium download | Works on Windows Server 2022 (`playwright install chromium`) |
| No separate Chrome/Edge installation needed | Playwright bundles its own Chromium |
| PyQt5 on Windows Server | Requires Desktop Experience role (included in most cloud VMs) |
| Python 3.x | Available for free download, works on Windows Server 2022 |

---

## 8. Summary Compatibility Matrix

| Requirement | Compatible with Windows Server 2022? | Notes |
|---|---|---|
| Win32 User32 APIs | YES | All APIs fully present |
| Playwright Chromium | YES | Official support |
| 8 persistent browser contexts | YES | No limitation |
| headless: false (visible windows) | YES | Requires active desktop session |
| Browser profile format | YES | Same format, Windows to Windows |
| CSS selector scraping | YES | No OS dependency |
| Flask web server | YES | Pure Python |
| Google Sheets webhook | YES | Standard HTTPS |
| Cloudflare Tunnel | YES | Windows binary included |
| Python threading scheduler | YES | No OS dependency |
| Task Scheduler auto-restart | YES | Native Windows Server feature |

**Overall Compatibility Assessment: FULLY COMPATIBLE with Windows Server 2022 x86_64**
