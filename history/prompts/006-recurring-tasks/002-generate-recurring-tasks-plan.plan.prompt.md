---
id: 017
title: Generate plan for recurring tasks
stage: plan
date: 2025-12-31
surface: agent
model: claude-sonnet-4-5-20250929
feature: 006-recurring-tasks
branch: 006-recurring-tasks
user: Osama-Raza
command: /sp.plan
labels: [plan, recurring-tasks, automation, date-calculation]
links:
  spec: specs/006-recurring-tasks/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/006-recurring-tasks/plan.md
  - specs/006-recurring-tasks/research.md
  - specs/006-recurring-tasks/data-model.md
tests:
---

## Prompt

Generate implementation plan for spec: 006-phase3a-recurring-tasks

Break down into logical phases:

Phase 1: Data Model & Storage
- Update Task model with recurrence fields
- Update data_operations_skill to handle new fields
- Migration strategy for existing tasks (add default values)

Phase 2: Recurrence Calculation Engine
- Create recurrence_engine.py utility module
- Implement calculate_next_occurrence() for each type
- Handle edge cases (month-end, February, leap years)
- Add unit tests for calculation logic

Phase 3: Task Generation on Completion
- Modify complete_task() in task service
- Check if task is_recurring
- Calculate next_occurrence
- Clone task with new due date
- Link tasks (optional: parent-child relationship)

Phase 4: Validation
- Extend validation_agent with validate_recurrence()
- Validate recurrence_type values
- Validate interval (positive integer)
- Validate days/dates based on recurrence_type
- Add validation tests

Phase 5: Interactive Menu Updates
- Add recurrence prompts to handle_add_task()
- Add recurrence prompts to handle_update_task()
- Create handle_stop_recurrence() menu option
- Update handle_complete_task() for auto-generation
- Display recurring indicator in handle_view_tasks()

Phase 6: Display & Filtering
- Add recurring indicator (🔄) to task display
- Show next_occurrence date in task list
- Add filter for recurring tasks only
- Add sort by next_occurrence

## Response snapshot

I generated the implementation plan for recurring tasks system following the user's suggested 6-phase structure. Key decisions:

**Research findings:**
- Use RecurrencePattern dataclass nested within Task model
- Use python-dateutil.relativedelta for robust month/year arithmetic
- Generate next instance synchronously on task completion (no background workers)
- Store weekdays as integers (0=Mon, 6=Sun) following ISO 8601
- Use smart month-end handling (Jan 31 + 1 month → Feb 28/29)
- Validate patterns at creation time (fail fast)

**Data Model:**
- RecurrencePattern dataclass: type, interval, weekdays, day_of_month, month, day_of_year
- Task extended with: recurrence_pattern (None default), next_occurrence, parent_task_id
- Backward compatible: all existing tasks get None defaults

**Implementation Strategy (6 Phases):**
1. Data Model & Storage: Extend Task, update TaskStorage CRUD
2. Recurrence Engine: New recurrence_engine.py with calculate_next_occurrence()
3. Validation: Add validate_recurrence_pattern() with type-specific rules
4. Task Generation: Modify complete_task() to clone and create next instance
5. Interactive Menu: Add recurrence prompts, stop recurrence, display indicator
6. Display & Filtering: Show 🔄 indicator, next_occurrence column, filter by recurring

**Key Technical Choices:**
- python-dateutil dependency for edge case handling (justified in Complexity Tracking)
- Synchronous generation (instant feedback, no complexity)
- Nested dataclass (type-safe, clear validation)
- Clone-and-modify strategy for new instances

**Edge Cases Covered:**
- Month-end dates (min(day, last_day_of_month))
- Leap years (Feb 29 → Feb 28 in non-leap)
- Multiple weekdays (find nearest future day)
- Invalid patterns (validation before storage)

## Outcome

- ✅ Impact: Clear technical roadmap for recurring tasks with comprehensive edge case handling.
- 🧪 Tests: Unit tests planned for recurrence_engine, validation, and task generation.
- 📁 Files: Created plan.md, research.md, and data-model.md.
- 🔁 Next prompts: /sp.tasks
- 🧠 Reflection: User's phase breakdown was excellent - followed it closely. Added python-dateutil dependency with justification for robust date handling.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
