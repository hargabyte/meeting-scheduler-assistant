# Changelog — meeting-scheduler-assistant

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-03-07

### Added - Initial Release

**Scheduling:**
- Find optimal meeting times across timezones
- Google Calendar integration (OAuth 2.0)
- Zoom meeting creation with auto-recording
- Calendar invite generation (.ics format)
- Email delivery of invites
- Timezone-aware scoring algorithm
- Business hours preference (9 AM - 5 PM)
- Mid-week preference (Tue-Thu over Mon/Fri)

**Post-Meeting Summaries:**
- ONE format summary generation (Objective, Notable, Extras)
- Action item extraction with owners and due dates
- Decision tracking
- Risk identification
- Slack/email delivery (MeetingMind Pro)

**CLI Commands:**
- `setup` - Interactive setup wizard
- `schedule` - Schedule a meeting
- `summary` - Generate post-meeting summary
- `setup-calendar` - Google Calendar OAuth setup
- `setup-zoom` - Zoom OAuth setup

**Free Tier:**
- 5 meetings per week limit
- Max 5 participants per meeting
- Google Calendar support
- Manual transcript upload for summaries

**Testing:**
- 5 test cases covering core scheduling logic
- .ics generation validation
- Timezone scoring verification

**Documentation:**
- SKILL.md (ClawHub metadata)
- README.md (marketing + examples)
- SECURITY.md (threat model)
- Example config, invite, and summary

---

## [Planned - 1.1.0] - Q2 2026

### Planned Features

**Integrations:**
- Outlook Calendar support
- Microsoft Teams meeting creation
- Google Meet meeting creation
- Slack channel posting (notifications)
- Email summary delivery (SMTP)

**Enhancements:**
- Recurring meeting support (weekly, biweekly, monthly)
- Custom availability windows (per participant)
- Meeting templates (standup, 1:1, all-hands)
- Calendar conflict detection (warn before double-booking)
- Multi-timezone display (show time in all participant timezones)

**AI Improvements:**
- Speaker diarization in summaries (who said what)
- Sentiment analysis (meeting tone: positive, negative, neutral)
- Follow-up meeting suggestions (if decisions unresolved)

**Pro Tier:**
- Auto-posting to Slack channels
- Email digest (weekly summary of all meetings)
- Meeting analytics (average duration, most frequent attendees)

---

## [Planned - 1.2.0] - Q3 2026

### Advanced Features

- **Multi-language summaries** (Spanish, French, German)
- **Custom summary formats** (beyond ONE format)
- **Integration with Beads** (auto-create tasks from action items)
- **Meeting room booking** (physical rooms via Google Calendar resources)
- **Participant preference learning** (learn preferred meeting times)

---

**Upgrade to MeetingMind Pro:** $15/month | Try 14 days free: https://meetingmind.ai/trial
