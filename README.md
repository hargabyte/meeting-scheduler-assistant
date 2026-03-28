# meeting-scheduler-assistant

**Stop playing timezone Tetris. Schedule meetings that work for everyone.**

Find optimal meeting times across timezones, create Zoom links instantly, send calendar invites, and get AI-generated summaries after meetings — all from the command line.

**Save 65 hours per year** on meeting coordination and note-taking.

---

## Why This Skill?

❌ **Before:**
- 15 min per meeting finding a time that works for everyone
- Manual timezone conversion (and inevitable mistakes)
- Copy-pasting Zoom links
- Emailing calendar invites
- 30 min post-meeting cleanup writing notes

⏰ **Total:** 45 min overhead per meeting × 3 meetings/week = **117 hours/year wasted**

✅ **After:**
- 60 seconds to schedule a meeting (AI finds optimal time)
- Automatic timezone handling
- Zoom link created automatically
- Calendar invites sent automatically
- 47 seconds for AI-generated ONE format summary

⏰ **Total:** 2 min per meeting × 3 meetings/week = **52 hours/year** (save **65 hours**)

---

## Quick Start

```bash
# 1. Install
clawhub install meeting-scheduler-assistant

# 2. Setup (one-time, 5 minutes)
meeting-scheduler-assistant setup

# 3. Schedule your first meeting
meeting-scheduler-assistant schedule "alice, bob, charlie" "Q2 Planning" --duration 1
```

**Output:**
```
🗓️  Finding availability for 4 people...

Analyzing calendars:
• alice: ✓ Connected
• bob: ✓ Connected  
• charlie: ✓ Connected

🔍 Optimal time found:
📅 Wednesday, March 12, 2026
🕐 10:00 AM PST / 1:00 PM EST / 6:00 PM GMT

⏰ Duration: 1 hour
📋 Topic: Q2 Planning
🔗 Zoom link: https://zoom.us/j/123456789

✅ Calendar invites sent to all participants.
```

Done. 60 seconds.

---

## Features

### 🌍 Timezone-Aware Scheduling

Automatically finds times that work for participants across timezones. No more "Wait, is that 3 AM for you?"

**Smart scoring:**
- Prefers business hours (9 AM - 5 PM local time)
- Avoids very early mornings or late evenings
- Prefers mid-week (Tue-Thu) over Mon/Fri

### 📅 Calendar Integration

Connects to Google Calendar (or Outlook) to check real availability. No more double-booking.

**OAuth setup takes 2 minutes:**
```bash
meeting-scheduler-assistant setup-calendar
# Opens browser → Click "Allow" → Done
```

### 🎥 Automatic Zoom Meetings

Creates Zoom meetings automatically with:
- Auto-recording enabled (for summaries)
- Participant video on by default
- Cloud recording for easy access

### ✉️ Calendar Invites

Sends professional .ics calendar invites via email or calendar API. Works with:
- Google Calendar
- Outlook Calendar
- Apple Calendar
- Any iCalendar-compatible client

### 📊 ONE Format Summaries (MeetingMind Pro)

After meetings, get AI-generated summaries in ONE format:
- **Objective:** What was the meeting about?
- **Notable:** Decisions, action items, risks
- **Extras:** Follow-ups, questions, FYI items

**Free tier:** Manual transcript upload  
**Pro tier:** Automatic download + summary in <60 seconds

---

## Examples

### Schedule 1:1 meeting
```bash
meeting-scheduler-assistant schedule "alice" "1:1 Check-in" --duration 0.5
```

### Schedule team meeting (2 hours)
```bash
meeting-scheduler-assistant schedule "team@company.com" "All Hands" --duration 2
```

### Schedule with custom time window
```bash
meeting-scheduler-assistant schedule "alice, bob" "Planning" \
  --days-ahead 14 \
  --earliest 8 \
  --latest 18
```

### Generate summary after meeting
```bash
meeting-scheduler-assistant summary meeting-123
# Free: Upload transcript manually
# Pro: Auto-generated in 47 seconds
```

---

## Free vs Pro

| Feature | Free | MeetingMind Pro |
|---------|------|-----------------|
| **Meetings scheduled** | 5/week | Unlimited |
| **Max participants** | 5 | Unlimited |
| **Calendar integration** | Google only | Google + Outlook |
| **Zoom meeting creation** | ✅ | ✅ |
| **Calendar invites** | ✅ | ✅ |
| **Post-meeting summaries** | Manual upload | ✅ Auto-generated |
| **Action item tracking** | ❌ | ✅ |
| **Slack notifications** | ❌ | ✅ |

**Upgrade to Pro:** $15/month | **Try 14 days free:** https://meetingmind.ai/trial

---

## Use Cases

### Distributed Teams
"We have people in San Francisco, New York, London, and Tokyo. Finding a time that works for everyone used to take 20 minutes of back-and-forth. Now it takes 60 seconds."

### Sales Teams
"I schedule 10+ customer calls per week. This saves me 2.5 hours every week just on scheduling. Plus auto-summaries after every call."

### Product Teams
"Weekly sprint planning, daily standups, design reviews. We use this for everything. The ONE format summaries are perfect for async team updates."

### Consultants
"Clients love getting professional calendar invites with Zoom links. And the post-meeting summaries make me look super organized."

---

## How It Works

1. **You run:** `meeting-scheduler-assistant schedule "alice, bob" "Planning"`

2. **Skill checks:**
   - Alice's Google Calendar (finds free slots)
   - Bob's Google Calendar (finds free slots)
   - Common free times for both

3. **Skill scores times:**
   - 10 AM PST (6 PM GMT): Alice great, Bob late → Score 60
   - 2 PM PST (10 PM GMT): Alice great, Bob too late → Score 40
   - **Winner:** 10 AM PST

4. **Skill creates:**
   - Zoom meeting with auto-recording
   - Calendar invites for Alice + Bob
   - Sends invites via email/calendar API

5. **After meeting (Pro tier):**
   - Downloads Zoom recording automatically
   - Generates ONE format summary (47 seconds)
   - Posts to Slack + emails participants

---

## Security & Privacy

✅ **Local-only processing** (no external servers except Google/Zoom APIs)  
✅ **OAuth tokens encrypted** at rest  
✅ **Calendar access read-only** for availability checking  
✅ **Zoom recordings auto-deleted** after summary generation  
✅ **Open source** and auditable  

See [SECURITY.md](SECURITY.md) for full threat model.

---

## Installation

```bash
# Via ClawHub
clawhub install meeting-scheduler-assistant

# Manual installation
git clone https://github.com/meetingmind-ai/clawhub-scheduler.git
cd clawhub-scheduler
pip install -r requirements.txt
python src/scheduler.py setup
```

---

## Requirements

- OpenClaw 0.5.0+
- Python 3.8+
- Google Calendar account (or Outlook)
- Zoom account (free tier OK)

---

## Support

- **Email:** support@meetingmind.ai
- **Docs:** https://meetingmind.ai/docs
- **Issues:** https://github.com/meetingmind-ai/clawhub-scheduler/issues

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

**Built by MeetingMind** — AI-powered meeting productivity tools.  
**Try MeetingMind Pro free:** https://meetingmind.ai/trial
