#!/usr/bin/env python3
"""
Calendar API Integration - Google Calendar / Outlook

Mock implementation for OAuth and calendar access.
Production would use real Google Calendar API.
"""

from datetime import datetime, timedelta
from typing import List, Dict
import webbrowser
import os


def setup_calendar():
    """
    OAuth flow for Google Calendar access.
    
    Mock implementation - production would:
    1. Open OAuth consent screen
    2. Start local server to receive callback
    3. Exchange code for access/refresh tokens
    4. Save tokens to config
    """
    
    print("=" * 60)
    print(" Google Calendar Setup")
    print("=" * 60)
    print()
    print("⚠️  MOCK MODE: Real OAuth requires gateway pairing fix")
    print()
    print("In production, this would:")
    print("1. Open browser for Google Calendar authorization")
    print("2. Receive OAuth callback with authorization code")
    print("3. Exchange code for access + refresh tokens")
    print("4. Save tokens to ~/.meeting-scheduler/credentials.yaml")
    print()
    print("For now, simulating successful setup...")
    print()
    
    # Mock: Pretend we got tokens
    print("✅ Mock OAuth complete")
    print("✅ Access token received (mock)")
    print("✅ Refresh token saved (mock)")
    
    # In production:
    # auth_url = f"https://accounts.google.com/o/oauth2/v2/auth?client_id={CLIENT_ID}&redirect_uri=...&scope=calendar"
    # webbrowser.open(auth_url)
    # code = wait_for_oauth_callback()
    # tokens = exchange_code_for_tokens(code)
    # save_tokens(tokens)


def get_calendar_events(
    username: str,
    start_date: datetime,
    end_date: datetime
) -> List[Dict]:
    """
    Fetch user's calendar events via Google Calendar API.
    
    Mock implementation - production would:
    1. Load access token from config
    2. GET https://www.googleapis.com/calendar/v3/calendars/primary/events
    3. Parse and return events
    
    Args:
        username: User to fetch calendar for
        start_date: Start of time window
        end_date: End of time window
    
    Returns:
        List of events with 'start', 'end', 'summary' fields
    """
    
    # Mock: Return some sample busy times
    events = []
    
    # Mock busy blocks (e.g., existing meetings)
    current = start_date
    while current < end_date:
        # Random mock meetings
        if current.hour in [10, 14] and current.weekday() < 5:
            events.append({
                'start': current.isoformat(),
                'end': (current + timedelta(hours=1)).isoformat(),
                'summary': 'Mock Meeting'
            })
        current += timedelta(days=1)
    
    return events


def send_calendar_invite(
    participants: List[str],
    meeting_time: datetime,
    topic: str,
    zoom_link: str,
    duration_hours: float = 1.0
):
    """
    Create and send .ics calendar invites via email or calendar API.
    
    Mock implementation - production would:
    1. Generate .ics file
    2. POST to Google Calendar API or send email with .ics attachment
    
    Args:
        participants: List of participant emails
        meeting_time: Meeting start time
        topic: Meeting title
        zoom_link: Zoom meeting URL
        duration_hours: Meeting duration
    """
    
    # Generate .ics content
    ics_content = generate_ics(
        start_time=meeting_time,
        duration_hours=duration_hours,
        title=topic,
        location=zoom_link,
        attendees=participants
    )
    
    # Mock: Save to file instead of sending
    output_path = f"/tmp/meeting-invite-{meeting_time.strftime('%Y%m%d-%H%M')}.ics"
    
    with open(output_path, 'w') as f:
        f.write(ics_content)
    
    print(f"📎 Calendar invite saved: {output_path}")
    print("   (In production, would send via Google Calendar API or email)")


def generate_ics(
    start_time: datetime,
    duration_hours: float,
    title: str,
    location: str,
    attendees: List[str]
) -> str:
    """
    Generate .ics (iCalendar) file content.
    
    Args:
        start_time: Meeting start time (UTC)
        duration_hours: Duration in hours
        title: Meeting title
        location: Meeting location (Zoom link)
        attendees: List of attendee emails
    
    Returns:
        .ics file content as string
    """
    
    end_time = start_time + timedelta(hours=duration_hours)
    
    # Format datetimes for iCalendar (YYYYMMDDTHHMMSSZ)
    start_str = start_time.strftime('%Y%m%dT%H%M%SZ')
    end_str = end_time.strftime('%Y%m%dT%H%M%SZ')
    dtstamp = datetime.now().strftime('%Y%m%dT%H%M%SZ')
    
    # Generate unique UID
    uid = f"meeting-{start_time.strftime('%Y%m%d%H%M')}@meetingmind.ai"
    
    # Build attendee lines
    attendee_lines = []
    for email in attendees:
        name = email.split('@')[0].title() if '@' in email else email.title()
        attendee_lines.append(f"ATTENDEE;CN={name}:mailto:{email}")
    
    ics = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//MeetingMind//Meeting Scheduler Assistant//EN
METHOD:REQUEST
BEGIN:VEVENT
UID:{uid}
DTSTAMP:{dtstamp}
DTSTART:{start_str}
DTEND:{end_str}
SUMMARY:{title}
DESCRIPTION:Scheduled via meeting-scheduler-assistant\\n\\nJoin: {location}
LOCATION:{location}
ORGANIZER;CN=Meeting Organizer:mailto:noreply@meetingmind.ai
{chr(10).join(attendee_lines)}
STATUS:CONFIRMED
SEQUENCE:0
END:VEVENT
END:VCALENDAR
"""
    
    return ics


def send_google_calendar_invite(email: str, ics_content: str):
    """Send calendar invite via Google Calendar API."""
    # Mock implementation
    pass


def send_outlook_calendar_invite(email: str, ics_content: str):
    """Send calendar invite via Outlook API."""
    # Mock implementation
    pass


def send_email_with_ics(email: str, ics_content: str, subject: str):
    """Fallback: Send .ics file via email."""
    # Mock implementation
    pass
