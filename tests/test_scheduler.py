#!/usr/bin/env python3
"""
Test Suite for meeting-scheduler-assistant

Tests core scheduling logic, availability finding, and calendar integration.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from datetime import datetime, timedelta, timezone
from availability import find_optimal_time, score_meeting_time, NoAvailabilityError
from calendar_api import generate_ics
from scheduler import parse_participants


def test_parse_participants():
    """Test participant parsing from comma-separated string."""
    
    # Test with @mentions
    result = parse_participants("@alice, @bob, @charlie")
    assert result == ["alice", "bob", "charlie"], f"Expected alice, bob, charlie but got {result}"
    
    # Test with emails
    result = parse_participants("alice@example.com, bob@company.com")
    assert len(result) == 2
    assert "alice@example.com" in result
    
    # Test mixed
    result = parse_participants("@alice, bob@example.com, charlie")
    assert len(result) == 3
    
    print("✓ test_parse_participants passed")


def test_find_optimal_time():
    """Test finding optimal meeting time across timezones."""
    
    participants = ["alice", "bob", "charlie"]
    
    start_date = datetime(2026, 3, 10, 0, 0, 0)  # Monday
    end_date = start_date + timedelta(days=7)
    
    optimal_time = find_optimal_time(
        participants=participants,
        duration_hours=1.0,
        start_date=start_date,
        end_date=end_date,
        earliest_hour=9,
        latest_hour=17
    )
    
    # Verify result is a datetime
    assert isinstance(optimal_time, datetime), f"Expected datetime but got {type(optimal_time)}"
    
    # Verify it's within the search window
    assert start_date <= optimal_time < end_date, f"Time {optimal_time} outside window {start_date} - {end_date}"
    
    # Verify it's during business hours
    assert 9 <= optimal_time.hour < 17, f"Time {optimal_time.hour} outside business hours 9-17"
    
    # Verify it's not a weekend
    assert optimal_time.weekday() < 5, f"Time {optimal_time.strftime('%A')} is a weekend"
    
    print("✓ test_find_optimal_time passed")


def test_score_meeting_time():
    """Test meeting time scoring logic."""
    
    # Test 1: Business hours (10 AM) should score high
    slot = datetime(2026, 3, 12, 10, 0, 0)  # Wednesday 10 AM
    participants = ["alice", "bob", "charlie"]
    
    score = score_meeting_time(slot, participants)
    assert score > 20, f"Business hours should score high, got {score}"
    
    # Test 2: Mid-week (Wednesday) should score higher than Monday
    wed_slot = datetime(2026, 3, 12, 10, 0, 0)  # Wednesday 10 AM (day 2)
    mon_slot = datetime(2026, 3, 10, 10, 0, 0)  # Monday 10 AM (day 0)
    
    wed_score = score_meeting_time(wed_slot, participants)
    mon_score = score_meeting_time(mon_slot, participants)
    
    # Wednesday should get +5 per participant for mid-week bonus
    # 3 participants × +5 = +15 total (normalized to +5 per capita avg)
    # So wed_score should be ~5 points higher than mon_score
    assert wed_score >= mon_score, f"Wednesday should score >= Monday: {wed_score} vs {mon_score}"
    
    print("✓ test_score_meeting_time passed")


def test_ics_generation():
    """Test .ics calendar invite generation."""
    
    start_time = datetime(2026, 3, 12, 18, 0, 0, tzinfo=timezone.utc)
    duration_hours = 1.0
    title = "Q2 Planning"
    location = "https://zoom.us/j/123456789"
    attendees = ["alice@example.com", "bob@example.com"]
    
    ics = generate_ics(
        start_time=start_time,
        duration_hours=duration_hours,
        title=title,
        location=location,
        attendees=attendees
    )
    
    # Verify .ics structure
    assert 'BEGIN:VCALENDAR' in ics
    assert 'END:VCALENDAR' in ics
    assert 'BEGIN:VEVENT' in ics
    assert 'END:VEVENT' in ics
    
    # Verify meeting details
    assert 'SUMMARY:Q2 Planning' in ics
    assert 'LOCATION:https://zoom.us/j/123456789' in ics
    
    # Verify attendees
    assert 'ATTENDEE;CN=Alice:mailto:alice@example.com' in ics
    assert 'ATTENDEE;CN=Bob:mailto:bob@example.com' in ics
    
    # Verify time format (UTC)
    assert 'DTSTART:20260312T180000Z' in ics
    assert 'DTEND:20260312T190000Z' in ics  # 1 hour later
    
    print("✓ test_ics_generation passed")


def test_no_availability_error():
    """Test handling when no common free time exists."""
    
    # Search window with no business hours (weekend only)
    participants = ["alice", "bob"]
    start_date = datetime(2026, 3, 7, 0, 0, 0)  # Saturday
    end_date = datetime(2026, 3, 8, 23, 59, 59)  # Sunday
    
    try:
        # This should raise NoAvailabilityError
        optimal_time = find_optimal_time(
            participants=participants,
            duration_hours=1.0,
            start_date=start_date,
            end_date=end_date,
            earliest_hour=9,
            latest_hour=17
        )
        
        # If we get here, test failed (should have raised exception)
        assert False, "Should have raised NoAvailabilityError for weekend-only search"
    
    except NoAvailabilityError as e:
        # Expected - test passes
        print("✓ test_no_availability_error passed")


def run_all_tests():
    """Run all test cases."""
    
    print("=" * 60)
    print(" Running meeting-scheduler-assistant Tests")
    print("=" * 60)
    print()
    
    test_parse_participants()
    test_find_optimal_time()
    test_score_meeting_time()
    test_ics_generation()
    test_no_availability_error()
    
    print()
    print("=" * 60)
    print(" ✅ All 5 tests passed!")
    print("=" * 60)


if __name__ == '__main__':
    run_all_tests()
