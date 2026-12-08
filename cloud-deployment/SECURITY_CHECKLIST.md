# Security Checklist
## Multi-Store Sales Dashboard — AirKitchen Cloud Deployment

---

## VM Security

- [ ] Use a strong Administrator password (16+ characters, mixed case + numbers + symbols).
- [ ] Store the password in a password manager (Bitwarden, 1Password, etc.). NEVER in a text file.
- [ ] Enable Windows Firewall on the VM. Allow inbound on port 3389 (RDP) only.
- [ ] Block all other inbound ports unless specifically required.
- [ ] Consider restricting RDP access to your home IP address only:
      Windows Firewall > Inbound Rules > Remote Desktop > Scope > Remote IP: [your home IP]
- [ ] Keep Windows Server updated (Windows Update > Check for updates).
- [ ] Disable the Guest account if it exists.
- [ ] Do not leave the RDP session unlocked and unattended (use a screen lock timeout).

---

## Application Security

- [ ] The Flask server binds to 0.0.0.0:5000 — this is exposed on the VM's LAN but tunneled via Cloudflare.
      Do NOT open port 5000 in the VM's external firewall/security group.
      All public access should flow through the Cloudflare Tunnel only.
- [ ] Verify the `is_external_visitor()` check works: try accessing the tunnel URL at `/` — you should see viewer.html, not index.html.
- [ ] Verify POST requests are blocked externally: send a POST to the tunnel URL — you should receive a 403 response.
- [ ] Never share the admin dashboard URL (http://localhost:5000) — only share the /viewer Cloudflare URL.

---

## Browser Profile Security

- [ ] Browser profiles contain active merchant session cookies. Treat them like passwords.
- [ ] Transfer browser_profiles/ only via RDP drive share or encrypted archive — never via email or public cloud.
- [ ] DELETE the ZIP archive immediately after extraction on the VM. Do not leave it on the VM.
- [ ] Do NOT commit browser_profiles/ to any Git repository (already excluded in .gitignore — verify this).
- [ ] Do NOT upload browser_profiles/ to Google Drive, Dropbox, or any public link.

---

## Credential Security

- [ ] The Google Apps Script webhook URL in config.json is a private URL. Do not share it publicly.
- [ ] config.json does not contain usernames or passwords — only the webhook URL and CSS selectors.
- [ ] If a google_credentials.json file exists (for gspread fallback), treat it as a secret. Do NOT commit to git.
- [ ] Check .gitignore — it should exclude browser_profiles/ (already confirmed).

---

## Cloudflare Tunnel Security

- [ ] The Cloudflare temporary tunnel URL (trycloudflare.com) is publicly accessible.
      Only share the /viewer path with the client — not the root /.
- [ ] The application's is_external_visitor() function blocks admin controls from external access.
      This is the primary security layer for the viewer dashboard.
- [ ] For a more secure setup, upgrade to a named Cloudflare Tunnel with:
      - Zero Trust Access policy requiring email verification
      - Fixed subdomain (e.g., dashboard.yourdomain.com)
      - Access only granted to specific email addresses (your client)

---

## What NOT to Do

- DO NOT open port 5000 in the cloud VM's security group or firewall.
- DO NOT share the VM's public IP address with clients.
- DO NOT put the Administrator password in any project file.
- DO NOT commit browser_profiles/, config.json webhook URL, or credentials to GitHub.
- DO NOT enable "Run whether user is logged on or not" in Task Scheduler for this app.
  (This would run in a hidden session where browser windows cannot appear.)
- DO NOT store real merchant passwords in any file accessible from the cloud.

---

## Monitoring for Unauthorized Access

- Check Windows Event Viewer > Security logs for failed RDP login attempts.
- If you see repeated failed login attempts, restrict RDP to your home IP only.
- Check the Flask web_app.py console log for any unexpected POST attempts from external IPs.

---

## Data Not to Include in Any Cloud Upload

The following MUST remain on your local PC only and must never be uploaded to public services:
- `browser_profiles/` (session cookies and tokens for GrabFood and Foodpanda)
- Any google_credentials.json (service account key)
- Real merchant account usernames and passwords
- Any screenshots showing merchant sales data with personal identifiers
