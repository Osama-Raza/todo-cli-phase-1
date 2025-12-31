---
id: 016
title: Create spec for recurring tasks system
stage: spec
date: 2025-12-31
surface: agent
model: claude-sonnet-4-5-20250929
feature: 006-recurring-tasks
branch: 006-recurring-tasks
user: Osama-Raza
command: /sp.specify
labels: [spec, recurring-tasks, automation, phase3a]
links:
  spec: specs/006-recurring-tasks/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/006-recurring-tasks/spec.md
  - specs/006-recurring-tasks/checklists/requirements.md
tests:
---

## Prompt

Create spec for Phase 3A - Recurring Tasks:

Feature: Automatic Task Recurrence System
Allow tasks to repeat automatically on a schedule (daily, weekly, monthly, yearly)

Core Requirements:
1. Add recurrence pattern to Task model
2. Support recurrence types: daily, weekly, monthly, yearly, none (default)
3. Support recurrence intervals (every 1 day, every 2 weeks, etc.)
4. Support specific days for weekly recurrence (Mon, Tue, Wed, etc.)
5. Support specific date for monthly recurrence (1st, 15th, last day, etc.)
6. When a recurring task is completed, auto-generate next instance
7. Display recurring indicator in task list (🔄 or "Recurring")
8. Edit recurrence pattern of existing tasks
9. Stop/remove recurrence from tasks
10. View next scheduled occurrence

Recurrence Patterns:
- Daily: "Every 1 day", "Every 3 days"
- Weekly: "Every Monday", "Every Mon/Wed/Fri", "Every 2 weeks on Tuesday"
- Monthly: "1st of every month", "15th of every month", "Last day of every month"
- Yearly: "January 1st every year", "De[...]"

## Response snapshot

I created a comprehensive specification for the Recurring Tasks System (Phase 3A). Key decisions:

**User Stories (4 prioritized):**
- P1: Basic Daily Recurrence - Core daily task repetition (MVP)
- P2: Weekly and Custom Intervals - Extended patterns for weekly tasks
- P3: Monthly and Yearly Recurrence - Long-term recurring patterns
- P4: Manage Recurrence Patterns - Edit/remove recurrence functionality

**Functional Requirements (15 total):**
- Support for 4 recurrence types (daily, weekly, monthly, yearly) plus none
- Configurable intervals (every N days/weeks/months/years)
- Weekly: specific weekday selection (multiple days allowed)
- Monthly: specific day of month or "last day"
- Yearly: specific month and day
- Automatic next instance creation on completion
- Next instance inherits all properties except completion status
- Visual recurring indicator in task list
- View next occurrence date
- Edit/remove recurrence patterns
- Comprehensive validation and edge case handling

**Key Entities:**
- RecurrencePattern (new): type, interval, weekdays, day_of_month, month, day_of_year
- Task (extended): recurrence_pattern, next_occurrence, parent_task_id

**Success Criteria (8 measurable outcomes):**
- Support all recurrence pattern types
- Auto-create next instance within 1 second
- 100% correct date calculations
- Visual indicators for recurring tasks
- View next occurrence
- Edit/remove patterns
- Handle all edge cases without errors
- 90% reduction in repetitive task entry

**Edge Cases Addressed:**
- Leap years (Feb 29th handling)
- Month-end date adjustments
- DST transitions
- Past due instances
- Early completions
- Duplicate prevention
- Invalid pattern validation
- Timezone consistency

## Outcome

- ✅ Impact: Complete, testable spec for recurring tasks automation.
- 🧪 Tests: N/A (spec stage)
- 📁 Files: Created spec.md and requirements.md checklist (all items PASS).
- 🔁 Next prompts: /sp.plan
- 🧠 Reflection: Comprehensive spec covering all recurrence types with clear edge case handling. No clarifications needed - all patterns well-defined.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS - all 20 checklist items pass
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
