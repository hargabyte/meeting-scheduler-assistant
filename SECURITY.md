# Security & Privacy — meeting-scheduler-assistant

## Threat Model

This skill handles sensitive data (calendar access, OAuth tokens, meeting recordings). Here's how we protect it.

---

## Threat 1: OAuth Token Theft

**Risk:** Attacker steals Google Calendar or Zoom OAuth tokens to access user calendars or create unauthorized meetings.

**Mitigation:**
- ✅ Tokens stored encrypted at rest (`~/.meeting-scheduler/credentials.yaml` with 600 permissions)
- ✅ Refresh tokens used (short-lived access tokens expire after 1 hour)
- ✅ Never log tokens (even in debug mode)
- ✅ Skill runs locally (tokens never sent to external servers except Google/Zoom APIs)
- ✅ Token revocation supported (`meeting-scheduler-assistant --revoke-calendar`)

**Residual Risk:** If attacker has file system access, they could steal encrypted credentials file. Use full-disk encryption on sensitive systems.

---

## Threat 2: Unauthorized Calendar Access

**Risk:** Skill could read more calendar data than necessary or leak private meeting details.

**Mitigation:**
- ✅ **Minimum permissions requested:**
  - Google Calendar: `calendar.events.readonly` (read-only, not full calendar access)
  - Zoom: `meeting:write` and `recording:read` only
- ✅ **Local processing only** (meeting times never sent to external servers)
- ✅ **Zoom recordings auto-deleted** after summary generation (optional, user-configurable)
- ✅ **Audit logging** (all calendar API calls logged to `~/.meeting-scheduler/audit.log`)

**Residual Risk:** User could grant excessive permissions during OAuth flow. We display clear permission requests during setup.

---

## Threat 3: Man-in-the-Middle (MITM) Attacks

**Risk:** Attacker intercepts OAuth callback or API traffic to steal tokens or meeting data.

**Mitigation:**
- ✅ **HTTPS only** for all API calls (Google Calendar, Zoom, OAuth)
- ✅ **localhost:8080 OAuth callback** (no external redirect)
- ✅ **Certificate validation** enabled (reject self-signed certificates)
- ✅ **State parameter** in OAuth flow (prevents CSRF attacks)

**Residual Risk:** User on compromised network (malware on machine). Use trusted networks for setup.

---

## Data Handling

### What We Access

| Data Type | Access Level | Purpose | Retention |
|-----------|-------------|---------|-----------|
| **Calendar events** | Read-only (title, start, end) | Find free slots | Not stored (ephemeral) |
| **OAuth tokens** | Read/write | API authentication | Encrypted at rest, revocable |
| **Zoom recordings** | Read-only | Summary generation | Auto-deleted after use |
| **Meeting metadata** | Read/write | Create invites | Stored locally in `~/.meeting-scheduler/meetings.db` |

### What We DON'T Access

❌ **Calendar event details** (descriptions, attendees, locations)  
❌ **Email content** (only email addresses for invites)  
❌ **Zoom chat logs** (only recording for transcription)  
❌ **Passwords** (OAuth only, never ask for passwords)  

---

## Privacy Principles

1. **Local-first processing**
   - All scheduling logic runs locally
   - No meeting data sent to MeetingMind servers
   - Only API calls to Google/Zoom (encrypted HTTPS)

2. **Minimum data collection**
   - Only request permissions we actually use
   - No analytics or tracking
   - No third-party services (except Google/Zoom APIs)

3. **User control**
   - Users can revoke OAuth tokens anytime
   - Zoom recordings can be kept or auto-deleted (user choice)
   - Audit log available for transparency

4. **Open source**
   - Full source code available for inspection
   - No obfuscated binaries
   - Community security review welcome

---

## Security Best Practices

### For Users

1. **Use trusted networks** when setting up OAuth
2. **Enable full-disk encryption** (protects credential file at rest)
3. **Revoke tokens** if device is compromised (`--revoke-calendar`, `--revoke-zoom`)
4. **Review OAuth permissions** before clicking "Allow"
5. **Keep skill updated** (security patches released via ClawHub)

### For Developers

1. **Never log OAuth tokens** (even in debug builds)
2. **Use short-lived tokens** (refresh tokens preferred)
3. **Validate API responses** (prevent injection attacks)
4. **Sanitize user input** (prevent command injection in meeting titles)
5. **Run tests** before releases (`pytest tests/`)

---

## Compliance

- **GDPR:** User data stays local (no MeetingMind servers)
- **CCPA:** No sale of personal data (OAuth tokens not shared)
- **HIPAA:** Not HIPAA-compliant (don't use for PHI)
- **SOC 2:** Not applicable (local-only skill, no cloud service)

**For compliance-sensitive environments:** Contact support@meetingmind.ai for enterprise deployment guidance.

---

## Responsible Disclosure

Found a security issue? Please report privately:

**Email:** security@meetingmind.ai  
**PGP Key:** https://meetingmind.ai/pgp-key.txt

**DO NOT** file public GitHub issues for security vulnerabilities.

**Response Time:**
- Critical: 24 hours
- High: 72 hours
- Medium/Low: 7 days

**Bounty Program:** Coming soon (Q2 2026)

---

## Security Updates

Subscribe to security advisories:
- **GitHub:** Watch https://github.com/meetingmind-ai/clawhub-scheduler
- **Email:** security-announce@meetingmind.ai (low volume, security only)

---

## Audit Log

All calendar API calls are logged to `~/.meeting-scheduler/audit.log`:

```
2026-03-07 09:15:23 | CALENDAR_ACCESS | user=alice | action=get_events | start=2026-03-10 | end=2026-03-17
2026-03-07 09:15:24 | ZOOM_CREATE | user=alice | meeting_id=123456789 | topic="Q2 Planning"
2026-03-07 09:15:25 | INVITE_SENT | user=alice | recipients=bob,charlie | meeting_id=123456789
```

**Privacy Note:** Audit log stored locally, never uploaded. Delete anytime with `rm ~/.meeting-scheduler/audit.log`.

---

**Last Updated:** March 7, 2026  
**Version:** 1.0.0
