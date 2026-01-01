---
id: 013
title: Create spec for multi-criteria sort system
stage: spec
date: 2025-12-30
surface: agent
model: claude-sonnet-4-5-20250929
feature: 005-sort-system
branch: 005-sort-system
user: Osama-Raza
command: /sp.specify
labels: [spec, sorting, multi-criteria, phase2d]
links:
  spec: specs/005-sort-system/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/005-sort-system/spec.md
  - specs/005-sort-system/checklists/requirements.md
tests:
---

## Prompt

Create spec for Phase 2C - Sort System:

Feature: Multi-Criteria Sorting
- Sort tasks by: priority, created_at, updated_at, title, id
- Support ascending and descending order
- Apply sorting to any view (all tasks, filtered results, search results)
- Persist sort preference in interactive menu session

Sort Criteria:
1. Priority: high → medium → low (or reverse)
2. Created Date: oldest → newest (or reverse)
3. Updated Date: least recent → most recent (or reverse)
4. Title: A → Z (or reverse)
5. ID: lowest → highest (or reverse)

Requirements:
1. Default sort: by ID ascending (original behavior)
2. Sort applies to filtered/searched results
3. Sort preference persists until changed
4. Display current sort criteria above task list
5. Support sorting in interactive menu

Integration:
- Extend data_operations_skill with sort() method
- Extend cli_parser_agent for --sort and --order flags
- Update menu with sort options
- Display active sort above task list

Name: 005-phase2d-sort-system

## Response snapshot

I created a comprehensive specification for the Multi-Criteria Task Sorting feature (Phase 2D). Key decisions:

**User Stories (3 prioritized):**
- P1: Basic Sort Selection - Core sorting by any of 5 criteria (priority, dates, title, ID)
- P2: Interactive Menu Sort Persistence - Sort state maintained across menu session
- P3: Sort Direction Control - Ascending/descending toggle for flexibility

**Functional Requirements (10 total):**
- Support for 5 sort criteria with ascending/descending order
- Default ID ascending maintains backward compatibility
- Sorting applies after filtering (pipeline: filter → sort)
- Session-scoped persistence in interactive menu
- Display active sort criteria above task list
- Stable sorting with ID as tiebreaker for equal values

**Key Entities:**
- SortState (new): Tracks sort_by criterion and sort_order direction
- Task (existing): Already has all required fields for sorting

**Success Criteria (6 measurable outcomes):**
- Users can sort by any criterion in both CLI and menu
- Sort persists throughout menu session
- 100% correct ordering for filter+sort combinations
- Clear visibility of active sort criteria
- Backward compatible default behavior
- Graceful handling of all edge cases

**Edge Cases Addressed:**
- Empty task lists
- Equal values (stable sort using ID)
- Missing/None data
- Combined with filters and search
- Invalid sort criteria

## Outcome

- ✅ Impact: Complete, testable spec ready for planning phase.
- 🧪 Tests: N/A (spec stage)
- 📁 Files: Created spec.md and requirements.md checklist (all items PASS).
- 🔁 Next prompts: /sp.plan
- 🧠 Reflection: Clean spec with no clarifications needed. All requirements testable and technology-agnostic.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS - all 20 checklist items pass
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
