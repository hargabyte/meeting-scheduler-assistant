#!/usr/bin/env python3
"""
Availability Analysis - Find Optimal Meeting Times Across Timezones

Implements timezone-aware scheduling logic to find times that work
for all participants in their local time zones.
"""

from datetime import datetime, timedelta
from typing import List, Dict
import random


def find_optimal_time(
    participants: List[str],
    duration_hours: float,
    start_date: datetime,
    end_date: datetime,
    earliest_hour: int = 9,
    latest_hour: int = 17
) -> datetime:
    """
    Find best meeting time across timezones.
    
    Args:
        participants: List of usernames or emails
        duration_hours: Meeting duration in hours
        start_date: Start of search window
        end_date: End of search window
        earliest_hour: Earliest acceptable hour in local time (default 9 AM)
        latest_hour: Latest acceptable hour in local time (default 5 PM)
    
    Returns:
        datetime object in UTC for optimal meeting time
    
    Raises:
        NoAvailabilityError: If no common free time found
    """
    
    # Mock implementation: Find slots during business hours
    # Production would fetch actual calendar events via calendar_api
    
    free_slots = []
    
    # Generate potential slots (every hour during business hours)
    current = start_date.replace(hour=earliest_hour, minute=0, second=0, microsecond=0)
    
    while current < end_date:
        # Skip weekends (Saturday=5, Sunday=6)
        if current.weekday() < 5:  # Monday=0, Friday=4
            # Check if slot is within business hours
            if earliest_hour <= current.hour < latest_hour:
                free_slots.append(current)
        
        current += timedelta(hours=1)
    
    if not free_slots:
        raise NoAvailabilityError("No common free time found. Try manual scheduling.")
    
    # Score each slot
    scored_slots = []
    for slot in free_slots:
        score = score_meeting_time(slot, participants)
        scored_slots.append((slot, score))
    
    # Sort by score (highest first)
    scored_slots.sort(key=lambda x: x[1], reverse=True)
    
    # Return best slot
    return scored_slots[0][0]


def score_meeting_time(slot: datetime, participants: List[str]) -> float:
    """
    Score a potential meeting time based on timezone preferences.
    
    Scoring criteria:
    - Business hours (9 AM - 5 PM): +25 points per person
    - Early morning (6-9 AM): +10 points per person
    - Late evening (5-8 PM): +10 points per person
    - Very early (<6 AM) or very late (>8 PM): 0 points
    - Mid-week (Tue-Thu): +5 points per person
    
    Args:
        slot: datetime to score
        participants: List of participants (with timezone info if available)
    
    Returns:
        Score 0-100 (higher is better)
    """
    
    # Mock: Assume all participants are in reasonable timezones
    # Production would look up actual timezones from user profiles
    
    score = 0
    hour = slot.hour
    day_of_week = slot.weekday()  # 0=Mon, 6=Sun
    
    for participant in participants:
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
    if len(participants) > 0:
        score = score / len(participants)
    
    return score


def find_common_free_slots(
    availability: Dict[str, List[Dict]],
    duration_hours: float,
    earliest_hour: int,
    latest_hour: int
) -> List[datetime]:
    """
    Find time slots where all participants are free.
    
    Args:
        availability: Dict mapping participant → list of busy times
        duration_hours: Required duration
        earliest_hour: Earliest acceptable hour
        latest_hour: Latest acceptable hour
    
    Returns:
        List of datetime objects representing free slots
    """
    
    # Mock implementation
    # Production would:
    # 1. Get all participants' calendar events
    # 2. Find gaps in everyone's schedules
    # 3. Filter by duration requirement
    
    # For now, return mock slots
    free_slots = []
    
    start = datetime.now().replace(hour=earliest_hour, minute=0, second=0, microsecond=0)
    end = start + timedelta(days=7)
    
    current = start
    while current < end:
        if current.weekday() < 5 and earliest_hour <= current.hour < latest_hour:
            free_slots.append(current)
        current += timedelta(hours=1)
    
    return free_slots


class NoAvailabilityError(Exception):
    """Raised when no common free time can be found."""
    pass
