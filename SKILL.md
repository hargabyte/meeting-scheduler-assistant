---
name: meeting-scheduler-assistant
version: 1.0.0
category: Productivity
tags:
  - meetings
  - scheduling
  - calendar
  - zoom
  - productivity
  - time-management
author: MeetingMind Team
license: MIT
repository: https://github.com/meetingmind-ai/clawhub-scheduler
homepage: https://meetingmind.ai
support: support@meetingmind.ai
min_openclaw_version: 0.5.0
---

# meeting-scheduler-assistant

Find optimal meeting times across timezones, create Zoom links, send calendar invites, and auto-generate ONE format summaries after meetings.

## Quick Start

```bash
# Install skill
clawhub install meeting-scheduler-assistant

# Setup (one-time)
meeting-scheduler-assistant setup

# Schedule a meeting
meeting-scheduler-assistant schedule "alice, bob, charlie" "Q2 Planning" --duration 1

# Generate post-meeting summary (MeetingMind Pro)
meeting-scheduler-assistant summary meeting-123
```

## Commands

### `setup`
Interactive setup wizard for Google Calendar and Zoom integration.

```bash
meeting-scheduler-assistant setup
```

### `schedule`
Find optimal time and schedule a meeting.

```bash
meeting-scheduler-assistant schedule PARTICIPANTS TOPIC [OPTIONS]

# Required:
#   PARTICIPANTS    Comma-separated list (e.g., "alice, bob, charlie")
#   TOPIC           Meeting title

# Optional:
#   --duration HOURS      Meeting duration (default: 1.0)
#   --days-ahead DAYS     Look ahead window (default: 7)
#   --earliest HOUR       Earliest acceptable hour (default: 9)
#   --latest HOUR         Latest acceptable hour (default: 17)

# Examples:
meeting-scheduler-assistant schedule "alice, bob" "1:1 Sync" --duration 0.5
meeting-scheduler-assistant schedule "team@company.com" "All Hands" --duration 2 --days-ahead 14
```

### `summary`
Generate ONE format summary after meeting (requires MeetingMind Pro).

```bash
meeting-scheduler-assistant summary MEETING_ID [--transcript PATH]

# Free tier: Prompts for manual transcript upload
# Pro tier: Auto-downloads from Zoom and generates summary
```

### `setup-calendar`
Setup Google Calendar OAuth integration.

```bash
meeting-scheduler-assistant setup-calendar
```

### `setup-zoom`
Setup Zoom Server-to-Server OAuth integration.

```bash
meeting-scheduler-assistant setup-zoom
```

## Configuration

Config file: `~/.meeting-scheduler/config.yaml`

```yaml
# Free tier settings
free_tier_limit: 5  # meetings per week
max_participants_free: 5

# Calendar integration
calendar_connected: true
calendar_provider: google  # or 'outlook'

# Zoom integration
zoom_connected: true

# MeetingMind Pro (for auto-summaries)
pro_tier: false  # Set to true for automatic summary generation

# Meeting preferences
default_duration_hours: 1.0
default_days_ahead: 7
earliest_hour: 9
latest_hour: 17
```

## Free Tier Limits

- **5 meetings scheduled per week**
- **Max 5 participants per meeting**
- **Manual transcript upload for summaries**
- **Google Calendar support only** (no Outlook)

## Upgrade to MeetingMind Pro

**$15/month** unlocks:
- ✅ Automatic Zoom recording download
- ✅ ONE format summaries in <60 seconds
- ✅ Action item tracking & assignment
- ✅ Slack/email notifications
- ✅ Unlimited meeting scheduling
- ✅ Unlimited participants
- ✅ Outlook Calendar support

**Try 14 days free:** https://meetingmind.ai/trial

## Requirements

- OpenClaw 0.5.0+
- Python 3.8+
- Google Calendar account (or Outlook)
- Zoom account (for meeting creation)

## Security

- OAuth tokens stored encrypted locally
- No data sent to external servers (except Google/Zoom APIs)
- Calendar access is read-only for availability checking
- Zoom recordings auto-deleted after summary generation

See [SECURITY.md](SECURITY.md) for full threat model.

## Support

- Email: support@meetingmind.ai
- Documentation: https://meetingmind.ai/docs
- Issues: https://github.com/meetingmind-ai/clawhub-scheduler/issues
