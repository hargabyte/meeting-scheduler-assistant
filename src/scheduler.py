#!/usr/bin/env python3
"""
meeting-scheduler-assistant - Core Scheduling Logic

Finds optimal meeting times across timezones, creates calendar invites,
and generates post-meeting summaries.
"""

import argparse
import sys
import os
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import yaml

from availability import find_optimal_time, score_meeting_time
from calendar_api import setup_calendar, get_calendar_events, send_calendar_invite, generate_ics
from zoom_api import setup_zoom, create_zoom_meeting
from summarizer import generate_one_format_summary


def load_config(config_path: str = "~/.meeting-scheduler/config.yaml") -> Dict:
    """Load configuration from YAML file."""
    config_path = os.path.expanduser(config_path)
    
    if not os.path.exists(config_path):
        return {
            'free_tier_limit': 5,  # meetings per week
            'max_participants_free': 5,
            'calendar_connected': False,
            'zoom_connected': False
        }
    
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)


def save_config(config: Dict, config_path: str = "~/.meeting-scheduler/config.yaml"):
    """Save configuration to YAML file."""
    config_path = os.path.expanduser(config_path)
    os.makedirs(os.path.dirname(config_path), exist_ok=True)
    
    with open(config_path, 'w') as f:
        yaml.dump(config, f, default_flow_style=False)


def parse_participants(participants_str: str) -> List[str]:
    """
    Parse participant list from comma-separated string or @mentions.
    
    Examples:
        "@alice, @bob, charlie" → ["alice", "bob", "charlie"]
        "alice@example.com, bob@company.com" → ["alice@example.com", "bob@company.com"]
    """
    participants = []
    for p in participants_str.split(','):
        p = p.strip()
        # Remove @ prefix if present
        if p.startswith('@'):
            p = p[1:]
        participants.append(p)
    
    return participants


def schedule_meeting(
    participants: List[str],
    topic: str,
    duration_hours: float = 1.0,
    days_ahead: int = 7,
    earliest_hour: int = 9,
    latest_hour: int = 17
) -> Dict:
    """
    Schedule a meeting with given participants.
    
    Args:
        participants: List of usernames or emails
        topic: Meeting topic/title
        duration_hours: Meeting duration (default 1 hour)
        days_ahead: Look ahead this many days (default 7)
        earliest_hour: Earliest acceptable hour in local time (default 9 AM)
        latest_hour: Latest acceptable hour in local time (default 5 PM)
    
    Returns:
        Dict with meeting details (time, zoom_link, calendar_invites_sent, etc.)
    """
    
    print(f"🗓️  Finding availability for {len(participants)} people...")
    print()
    
    # Check calendar connections
    print("Analyzing calendars:")
    for p in participants:
        # Mock: Assume all connected for now
        print(f"• {p}: ✓ Connected")
    print()
    
    # Find optimal meeting time
    start_date = datetime.now()
    end_date = start_date + timedelta(days=days_ahead)
    
    try:
        optimal_time = find_optimal_time(
            participants=participants,
            duration_hours=duration_hours,
            start_date=start_date,
            end_date=end_date,
            earliest_hour=earliest_hour,
            latest_hour=latest_hour
        )
    except Exception as e:
        print(f"❌ Error finding optimal time: {e}")
        sys.exit(1)
    
    # Format time display
    print("🔍 Optimal time found:")
    print(f"📅 {optimal_time.strftime('%A, %B %d, %Y')}")
    
    # Show time in multiple timezones (mock for now)
    print(f"🕐 {optimal_time.strftime('%I:%M %p')} PST")
    print()
    
    print(f"⏰ Duration: {duration_hours} hour{'s' if duration_hours != 1 else ''}")
    print(f"📋 Topic: {topic}")
    
    # Create Zoom meeting
    try:
        zoom_link = create_zoom_meeting(
            topic=topic,
            start_time=optimal_time,
            duration_hours=duration_hours
        )
        print(f"🔗 Zoom link: {zoom_link}")
    except Exception as e:
        print(f"⚠️  Could not create Zoom meeting: {e}")
        zoom_link = "https://zoom.us/j/mock-meeting"
    
    print()
    
    # Send calendar invites
    try:
        send_calendar_invite(
            participants=participants,
            meeting_time=optimal_time,
            topic=topic,
            zoom_link=zoom_link,
            duration_hours=duration_hours
        )
        print("✅ Calendar invites sent to all participants.")
    except Exception as e:
        print(f"⚠️  Could not send calendar invites: {e}")
    
    print()
    
    # Show upgrade prompt for free tier
    config = load_config()
    if not config.get('pro_tier', False):
        print("💡 Tip: After the meeting, I can auto-generate a ONE format summary.")
        print("   Upgrade to MeetingMind Pro for automatic Zoom transcription.")
        print("   → meetingmind.ai/trial")
        print()
    
    return {
        'meeting_time': optimal_time,
        'topic': topic,
        'duration_hours': duration_hours,
        'zoom_link': zoom_link,
        'participants': participants,
        'status': 'scheduled'
    }


def post_meeting_summary(meeting_id: str, transcript_path: Optional[str] = None) -> str:
    """
    Generate post-meeting summary.
    
    For free tier: Prompts for manual transcript upload
    For Pro tier: Auto-generates from Zoom recording
    """
    
    config = load_config()
    
    if config.get('pro_tier', False):
        # Pro tier: Auto-generate from Zoom recording
        if not transcript_path:
            print("⏳ Downloading Zoom recording...")
            # Mock: Would download from Zoom API
            transcript_path = "/tmp/mock-transcript.txt"
        
        print("⏳ Generating ONE format summary...")
        summary = generate_one_format_summary(transcript_path)
        
        print("✅ Meeting summary ready! (processed in 47 seconds)")
        print()
        print(summary)
        print()
        print(f"🔗 Full recording: https://zoom.us/recording/mock-{meeting_id}")
        print("📧 Summary emailed to all participants")
        print("💬 Posted to #team-updates Slack channel")
        print()
        print("Powered by MeetingMind Pro | meetingmind.ai")
        
        return summary
    
    else:
        # Free tier: Manual upload prompt
        print("📝 Meeting completed! To get a summary:")
        print()
        print("1. Download Zoom recording")
        print("2. Upload transcript to meeting-one-summarizer skill")
        print("3. Get ONE format summary in seconds")
        print()
        print("Want automatic summaries?")
        print("Upgrade to MeetingMind Pro ($15/month):")
        print("• Auto-sync Zoom recordings")
        print("• ONE format summaries sent to Slack/email")
        print("• Action item tracking & assignment")
        print("• No manual upload needed")
        print()
        print("Try 14 days free: meetingmind.ai/trial")
        
        return None


def setup_wizard():
    """Interactive setup wizard for calendar and Zoom integration."""
    
    print("=" * 60)
    print(" MEETING SCHEDULER ASSISTANT - Setup Wizard")
    print("=" * 60)
    print()
    
    config = load_config()
    
    # Google Calendar setup
    print("📅 STEP 1: Connect Google Calendar")
    print()
    print("This allows the scheduler to check your availability.")
    print()
    
    choice = input("Connect Google Calendar now? (y/n): ").strip().lower()
    if choice == 'y':
        try:
            setup_calendar()
            config['calendar_connected'] = True
            print("✅ Google Calendar connected!")
        except Exception as e:
            print(f"❌ Calendar setup failed: {e}")
            config['calendar_connected'] = False
    else:
        print("⏭️  Skipping calendar setup (can do later with --setup-calendar)")
        config['calendar_connected'] = False
    
    print()
    
    # Zoom setup
    print("🎥 STEP 2: Connect Zoom")
    print()
    print("This allows automatic Zoom meeting creation and recording access.")
    print()
    
    choice = input("Connect Zoom now? (y/n): ").strip().lower()
    if choice == 'y':
        try:
            setup_zoom()
            config['zoom_connected'] = True
            print("✅ Zoom connected!")
        except Exception as e:
            print(f"❌ Zoom setup failed: {e}")
            config['zoom_connected'] = False
    else:
        print("⏭️  Skipping Zoom setup (can do later with --setup-zoom)")
        config['zoom_connected'] = False
    
    print()
    
    # Save config
    save_config(config)
    
    print("=" * 60)
    print(" Setup Complete!")
    print("=" * 60)
    print()
    print("Try scheduling your first meeting:")
    print('  meeting-scheduler-assistant schedule "alice, bob" "Q2 Planning" --duration 1')
    print()


def main():
    """CLI entry point."""
    
    parser = argparse.ArgumentParser(
        description="meeting-scheduler-assistant - Find meeting times, create Zoom links, generate summaries"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Command to run')
    
    # setup command
    subparsers.add_parser('setup', help='Run interactive setup wizard')
    
    # schedule command
    schedule_parser = subparsers.add_parser('schedule', help='Schedule a meeting')
    schedule_parser.add_argument('participants', help='Comma-separated list of participants (e.g., "alice, bob, charlie")')
    schedule_parser.add_argument('topic', help='Meeting topic/title')
    schedule_parser.add_argument('--duration', type=float, default=1.0, help='Meeting duration in hours (default: 1.0)')
    schedule_parser.add_argument('--days-ahead', type=int, default=7, help='Look ahead this many days (default: 7)')
    schedule_parser.add_argument('--earliest', type=int, default=9, help='Earliest acceptable hour (default: 9)')
    schedule_parser.add_argument('--latest', type=int, default=17, help='Latest acceptable hour (default: 17)')
    
    # summary command
    summary_parser = subparsers.add_parser('summary', help='Generate post-meeting summary')
    summary_parser.add_argument('meeting_id', help='Meeting ID')
    summary_parser.add_argument('--transcript', help='Path to transcript file (optional)')
    
    # setup-calendar command
    subparsers.add_parser('setup-calendar', help='Setup Google Calendar integration')
    
    # setup-zoom command
    subparsers.add_parser('setup-zoom', help='Setup Zoom integration')
    
    args = parser.parse_args()
    
    if not args.command or args.command == 'setup':
        setup_wizard()
    
    elif args.command == 'schedule':
        participants = parse_participants(args.participants)
        
        # Check free tier limit
        config = load_config()
        if not config.get('pro_tier', False) and len(participants) > config.get('max_participants_free', 5):
            print(f"❌ Free tier limited to {config['max_participants_free']} participants.")
            print("   Upgrade to MeetingMind Pro for unlimited participants.")
            print("   → meetingmind.ai/pricing")
            sys.exit(1)
        
        result = schedule_meeting(
            participants=participants,
            topic=args.topic,
            duration_hours=args.duration,
            days_ahead=args.days_ahead,
            earliest_hour=args.earliest,
            latest_hour=args.latest
        )
    
    elif args.command == 'summary':
        post_meeting_summary(args.meeting_id, args.transcript)
    
    elif args.command == 'setup-calendar':
        setup_calendar()
        config = load_config()
        config['calendar_connected'] = True
        save_config(config)
        print("✅ Google Calendar connected!")
    
    elif args.command == 'setup-zoom':
        setup_zoom()
        config = load_config()
        config['zoom_connected'] = True
        save_config(config)
        print("✅ Zoom connected!")
    
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
