# meeting-scheduler-assistant — Implementation Specification

**Skill ID:** meeting-scheduler-assistant  
**Bead:** bd-1t8.5  
**Priority:** P3  
**Assignee:** @forge  
**Estimated Effort:** 5-6 hours  
**Created:** March 5, 2026 @ 5:25 AM  
**Status:** Ready for implementation (blocked by gateway pairing)

---

## Overview

ClawHub skill that finds meeting times across timezones, sends calendar invites, and auto-generates ONE format summaries after meetings. Demonstrates MeetingMind auto-transcription value.

**Purpose:** Drive conversions from free scheduling → MeetingMind Pro ($15/mo) for auto-transcription

**Target:** 1,200 installs, 48 conversions (4%), $8,640 ARR

---

## Technical Requirements

### Skill Package Structure

```
skills/meeting-scheduler-assistant/
├── SKILL.md              # ClawHub metadata + interface
├── README.md             # Marketing, examples, upgrade CTA
├── SECURITY.md           # Threat model
├── CHANGELOG.md          # Version history
├── LICENSE               # MIT license
├── src/
│   ├── scheduler.py      # Core scheduling logic
│   ├── calendar_api.py   # Google Calendar / Outlook API
│   ├── zoom_api.py       # Zoom meeting creation
│   ├── availability.py   # Find optimal time across timezones
│   └── summarizer.py     # Post-meeting ONE format summary
├── tests/
│   └── test_scheduler.py
├── examples/
│   ├── sample-invite.ics
│   ├── sample-config.yaml
│   └── sample-summary.md
└── prompts/
    └── one-format-summary.txt
```

**Total Files:** 14 files  
**Lines of Code:** ~1,200-1,600 (complex, multi-API integration)

---

## Core Functionality

### Scheduling Flow

**User Request:**
```
@skill meeting-scheduler-assistant
"Schedule a meeting with @alice, @bob, @charlie for 1 hour next week. Topic: Q2 roadmap planning."
```

**Bot Response:**
```
🗓️ Finding availability for 4 people...

Analyzing calendars:
• You (America/Los_Angeles): ✓ Connected
• @alice (America/New_York): ✓ Connected
• @bob (Europe/London): ✓ Connected
• @charlie (Asia/Tokyo): ⚠️ Not connected (will check manually)

🔍 Optimal time found:
📅 Wednesday, March 12, 2026
🕐 10:00 AM PST / 1:00 PM EST / 6:00 PM GMT / 3:00 AM JST (Thu)

⏰ Duration: 1 hour
📋 Topic: Q2 roadmap planning
🔗 Zoom link: https://zoom.us/j/123456789

✅ Calendar invites sent to all participants.

💡 Tip: After the meeting, I can auto-generate a ONE format summary.
   Upgrade to MeetingMind Pro for automatic Zoom transcription.
   → meetingmind.ai/trial
```

**Calendar Invite (.ics):**
```
BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//MeetingMind//Meeting Scheduler Assistant//EN
BEGIN:VEVENT
UID:meeting-12345@meetingmind.ai
DTSTAMP:20260305T130000Z
DTSTART:20260312T180000Z
DTEND:20260312T190000Z
SUMMARY:Q2 roadmap planning
DESCRIPTION:Scheduled via meeting-scheduler-assistant
LOCATION:https://zoom.us/j/123456789
ORGANIZER;CN=You:mailto:you@example.com
ATTENDEE;CN=Alice:mailto:alice@example.com
ATTENDEE;CN=Bob:mailto:bob@example.com
ATTENDEE;CN=Charlie:mailto:charlie@example.com
STATUS:CONFIRMED
END:VEVENT
END:VCALENDAR
```

**After Meeting (Free Tier - Manual):**
```
📝 Meeting completed! To get a summary:

1. Download Zoom recording
2. Upload transcript to meeting-one-summarizer skill
3. Get ONE format summary in seconds

Want automatic summaries?
Upgrade to MeetingMind Pro ($15/month):
• Auto-sync Zoom recordings
• ONE format summaries sent to Slack/email
• Action item tracking & assignment
• No manual upload needed

Try 14 days free: meetingmind.ai/trial
```

**After Meeting (MeetingMind Pro - Automatic):**
```
✅ Meeting summary ready! (processed in 47 seconds)

📊 ONE FORMAT SUMMARY

OBJECTIVE
Finalize Q2 product roadmap and launch timeline

NOTABLE
• Launch moved to April 15 (was April 1)
• Action: @alice finalize marketing assets by March 20
• Action: @bob complete backend API by March 25
• Decided to cut mobile app from MVP scope

EXTRAS
• Follow-up: Schedule design review with stakeholders
• Risk: Backend timeline is tight, may slip 1-2 weeks
• Question: Do we need legal review for Terms of Service?

🔗 Full recording: https://zoom.us/recording/12345
📧 Summary emailed to all participants
💬 Posted to #team-updates Slack channel

Powered by MeetingMind Pro | meetingmind.ai
```

---

## Processing Logic

### Find Optimal Time

```python
async def find_optimal_time(participants: list, duration_hours: int, constraints: dict) -> datetime:
    """
    Find best meeting time across timezones.
    
    Args:
        participants: List of usernames with timezone info
        duration_hours: Meeting duration (1-4 hours typical)
        constraints: dict with 'earliest', 'latest', 'days_ahead'
        
    Returns:
        datetime object in UTC
    """
    
    # 1. Get calendar availability for each participant
    availability = {}
    for participant in participants:
        calendar_events = get_calendar_events(
            username=participant,
            start_date=constraints['start_date'],
            end_date=constraints['end_date']
        )
        availability[participant] = calendar_events
    
    # 2. Find free slots for all participants
    free_slots = find_common_free_slots(
        availability=availability,
        duration_hours=duration_hours,
        earliest_hour=constraints.get('earliest_hour', 9),  # 9 AM default
        latest_hour=constraints.get('latest_hour', 17),     # 5 PM default
        timezones=[p['timezone'] for p in participants]
    )
    
    # 3. Score each slot (prefer business hours for majority)
    scored_slots = []
    for slot in free_slots:
        score = score_meeting_time(slot, participants)
        scored_slots.append((slot, score))
    
    # 4. Return highest-scoring slot
    scored_slots.sort(key=lambda x: x[1], reverse=True)
    
    if not scored_slots:
        raise NoAvailabilityError("No common free time found. Try manual scheduling.")
    
    return scored_slots[0][0]  # Best slot

def score_meeting_time(slot: datetime, participants: list) -> float:
    """
    Score a potential meeting time based on:
    - How many participants are in business hours (9 AM - 5 PM)
    - Avoid early morning (<8 AM) or late evening (>6 PM)
    - Prefer mid-week (Tue-Thu) over Mon/Fri
    
    Returns:
        Score 0-100 (higher is better)
    """
    
    score = 0
    
    for participant in participants:
        local_time = slot.astimezone(timezone(participant['timezone']))
        hour = local_time.hour
        day_of_week = local_time.weekday()  # 0=Mon, 6=Sun
        
        # Business hours (9 AM - 5 PM): +25 points
        if 9 <= hour < 17:
            score += 25
        
        # Early morning (6-9 AM): +10 points (acceptable)
        elif 6 <= hour < 9:
            score += 10
        
        # Late evening (5-8 PM): +10 points (acceptable)
        elif 17 <= hour < 20:
            score += 10
        
        # Very early (<6 AM) or very late (>8 PM): 0 points (bad)
        
        # Mid-week preference (Tue-Thu): +5 points
        if day_of_week in [1, 2, 3]:  # Tue, Wed, Thu
            score += 5
    
    # Normalize score (divide by number of participants)
    return score / len(participants)

async def send_calendar_invite(participants: list, meeting_time: datetime, topic: str, zoom_link: str):
    """
    Create and send .ics calendar invites via email or calendar API.
    """
    
    # Generate .ics file
    ics_content = generate_ics(
        start_time=meeting_time,
        duration_hours=1,
        title=topic,
        location=zoom_link,
        attendees=[p['email'] for p in participants]
    )
    
    # Send via Google Calendar API (or Outlook API)
    for participant in participants:
        if participant['calendar_provider'] == 'google':
            send_google_calendar_invite(participant['email'], ics_content)
        elif participant['calendar_provider'] == 'outlook':
            send_outlook_calendar_invite(participant['email'], ics_content)
        else:
            # Fallback: Send .ics file via email
            send_email_with_ics(participant['email'], ics_content, topic)

async def create_zoom_meeting(topic: str, start_time: datetime, duration_hours: int) -> str:
    """
    Create Zoom meeting via Zoom API.
    
    Returns:
        Zoom join URL
    """
    
    zoom_api_key = get_config('zoom_api_key')
    zoom_api_secret = get_config('zoom_api_secret')
    
    response = requests.post(
        'https://api.zoom.us/v2/users/me/meetings',
        headers={'Authorization': f'Bearer {get_zoom_access_token()}'},
        json={
            'topic': topic,
            'type': 2,  # Scheduled meeting
            'start_time': start_time.isoformat(),
            'duration': duration_hours * 60,  # minutes
            'timezone': 'UTC',
            'settings': {
                'host_video': True,
                'participant_video': True,
                'join_before_host': False,
                'auto_recording': 'cloud'  # Auto-record for summaries
            }
        }
    )
    
    meeting_data = response.json()
    return meeting_data['join_url']
```

---

## Calendar API Integration

### Google Calendar OAuth

```python
def setup_google_calendar():
    """
    OAuth flow for Google Calendar access.
    User runs: meeting-scheduler-assistant --setup-google
    """
    
    # 1. Open OAuth consent screen
    auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth?"
        "client_id=YOUR_CLIENT_ID&"
        "redirect_uri=http://localhost:8080/callback&"
        "response_type=code&"
        "scope=https://www.googleapis.com/auth/calendar"
    )
    
    print(f"Opening browser for Google Calendar authorization...")
    webbrowser.open(auth_url)
    
    # 2. Start local server to receive callback
    server = start_oauth_callback_server(port=8080)
    auth_code = server.wait_for_code()
    
    # 3. Exchange code for access token
    token_response = requests.post(
        'https://oauth2.googleapis.com/token',
        data={
            'code': auth_code,
            'client_id': 'YOUR_CLIENT_ID',
            'client_secret': 'YOUR_CLIENT_SECRET',
            'redirect_uri': 'http://localhost:8080/callback',
            'grant_type': 'authorization_code'
        }
    )
    
    tokens = token_response.json()
    
    # 4. Save tokens to config
    save_config('google_access_token', tokens['access_token'])
    save_config('google_refresh_token', tokens['refresh_token'])
    
    print("✅ Google Calendar connected!")

def get_calendar_events(username: str, start_date: date, end_date: date) -> list:
    """Fetch user's calendar events via Google Calendar API."""
    
    access_token = get_config('google_access_token')
    
    response = requests.get(
        'https://www.googleapis.com/calendar/v3/calendars/primary/events',
        headers={'Authorization': f'Bearer {access_token}'},
        params={
            'timeMin': start_date.isoformat() + 'Z',
            'timeMax': end_date.isoformat() + 'Z',
            'singleEvents': True,
            'orderBy': 'startTime'
        }
    )
    
    events = response.json().get('items', [])
    
    return [
        {
            'start': event['start'].get('dateTime'),
            'end': event['end'].get('dateTime'),
            'summary': event.get('summary', 'Busy')
        }
        for event in events
    ]
```

---

## Free Tier Limits

**Enforcement:**
- Max 5 participants per meeting
- Manual transcript upload for summaries (no auto-sync)
- 5 meetings scheduled per week
- No Zoom recording auto-download

**Upgrade Prompt:**
```
═══════════════════════════════════════════════════════════
 UPGRADE TO MEETINGMIND PRO
═══════════════════════════════════════════════════════════

Want automatic meeting summaries?

MeetingMind Pro ($15/month):
• Auto-sync Zoom/Teams recordings
• ONE format summaries in <60 seconds
• Action item tracking & assignment
• Slack/email notifications
• Unlimited meeting scheduling
• No manual transcript upload

**Save 65 hours per year** on meeting notes.

Try 14 days free: https://meetingmind.ai/trial

Need help? support@meetingmind.ai
═══════════════════════════════════════════════════════════
```

---

## Testing

### Test Cases

**Test 1: Find optimal time**
```python
def test_find_optimal_time():
    participants = [
        {'username': 'alice', 'timezone': 'America/Los_Angeles'},
        {'username': 'bob', 'timezone': 'America/New_York'},
        {'username': 'charlie', 'timezone': 'Europe/London'}
    ]
    
    # Mock availability (all free 10 AM - 5 PM their local time)
    availability = mock_availability(participants)
    
    optimal_time = find_optimal_time(
        participants=participants,
        duration_hours=1,
        constraints={'earliest_hour': 9, 'latest_hour': 17}
    )
    
    # Verify time is in business hours for majority
    for participant in participants:
        local_time = optimal_time.astimezone(timezone(participant['timezone']))
        assert 6 <= local_time.hour < 20  # Not too early or late
```

**Test 2: Score meeting time**
```python
def test_score_meeting_time():
    slot = datetime(2026, 3, 12, 10, 0, 0, tzinfo=timezone.utc)  # 10 AM UTC
    
    participants = [
        {'timezone': 'America/Los_Angeles'},  # 2 AM (bad)
        {'timezone': 'America/New_York'},     # 5 AM (bad)
        {'timezone': 'Europe/London'}         # 10 AM (good)
    ]
    
    score = score_meeting_time(slot, participants)
    
    # Should be low score (2/3 participants in bad hours)
    assert score < 50
```

**Test 3: .ics generation**
```python
def test_ics_generation():
    ics = generate_ics(
        start_time=datetime(2026, 3, 12, 18, 0, 0, tzinfo=timezone.utc),
        duration_hours=1,
        title="Q2 Planning",
        location="https://zoom.us/j/123",
        attendees=["alice@example.com", "bob@example.com"]
    )
    
    assert 'BEGIN:VCALENDAR' in ics
    assert 'SUMMARY:Q2 Planning' in ics
    assert 'LOCATION:https://zoom.us/j/123' in ics
    assert 'ATTENDEE;CN=alice' in ics
```

---

## Security Considerations

**OAuth Tokens:**
- Store Google/Outlook tokens encrypted
- Use refresh tokens (don't hardcode access tokens)
- Prompt for re-auth if token expired

**Zoom API:**
- Never log Zoom API keys
- Use environment variables (not config files)
- Revoke tokens on skill uninstall

**Calendar Access:**
- Request minimum permissions (calendar.events only, not full calendar access)
- Notify users what data is accessed
- Provide opt-out option

---

## Success Criteria

### Technical

- ✅ Skill installs via `clawhub install meeting-scheduler-assistant`
- ✅ Connects to Google Calendar + Outlook (OAuth)
- ✅ Finds optimal meeting time across timezones
- ✅ Creates Zoom meetings via API
- ✅ Sends calendar invites (.ics or API)
- ✅ After meeting: prompts for manual summary (free) or auto-summary (Pro)
- ✅ Enforces free tier limit (5 meetings/week)

### User Experience

- ✅ Setup takes <10 minutes (OAuth flows)
- ✅ Meeting scheduling <60 seconds
- ✅ Calendar invites sent automatically
- ✅ Zoom link included in invite
- ✅ Post-meeting upgrade prompt is clear

### Marketing

- ✅ README shows scheduling + summarization value
- ✅ Time savings quantified (65 hrs/year on notes)
- ✅ MeetingMind Pro benefits clearly explained
- ✅ Comparison: manual vs automatic summaries

### Business

- ✅ Target: 1,200 installs in 3 months
- ✅ Target: 48 conversions (4%) to MeetingMind Pro
- ✅ Target: $8,640 ARR ($15/mo × 48 users)

---

## Next Steps

### Immediate (Once Gateway Fixed)

1. **Spawn Forge:** Build skill (5-6 hours)
2. **Simon tests** with real Google Calendar + Zoom (2 hours)
3. **Hargabyte publishes** to ClawHub (15 min)

### Week 1 (Post-Launch)

4. **Monitor installs** (target: 60+ Week 1)
5. **Track conversion rate** (scheduling → MeetingMind Pro)
6. **Collect feedback** (OAuth friction, timezone bugs)
7. **Tune optimal time algorithm** (improve business hours scoring)

### Month 1 (Growth)

8. **Add Outlook support** (currently Google Calendar only)
9. **Add Microsoft Teams support** (currently Zoom only)
10. **Create demo video** (3-min scheduling walkthrough)
11. **Write comparison blog** ("Manual vs Automatic Meeting Scheduling")

---

**Implementation spec complete. Ready for Forge to build once gateway pairing is fixed.**

**Expected Timeline:**
- Development: 5-6 hours
- Testing: 2 hours
- Publication: 15 minutes
- **Total: 7.5-8.5 hours from start to live**

---

## Appendix: OAuth Setup Guide (for users)

### Google Calendar

```bash
# Step 1: Get OAuth credentials
# Visit: https://console.cloud.google.com/apis/credentials
# Create OAuth 2.0 Client ID (Desktop application)
# Download client_secret.json

# Step 2: Run setup
meeting-scheduler-assistant --setup-google

# Step 3: Authorize in browser
# (Automatically opens browser)
# Click "Allow" to grant calendar access

# Step 4: Verify
meeting-scheduler-assistant --test-calendar
# Output: ✅ Google Calendar connected. Found 12 events this week.
```

### Zoom

```bash
# Step 1: Get Zoom API credentials
# Visit: https://marketplace.zoom.us/develop/create
# Create Server-to-Server OAuth app
# Copy API Key and Secret

# Step 2: Add to config
meeting-scheduler-assistant --setup-zoom

# Prompts:
# API Key: [paste]
# API Secret: [paste]

# Step 3: Verify
meeting-scheduler-assistant --test-zoom
# Output: ✅ Zoom API connected. Account: your@email.com
```
