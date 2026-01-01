---
id: 014
title: Generate plan for sort system
stage: plan
date: 2025-12-30
surface: agent
model: claude-sonnet-4-5-20250929
feature: 005-sort-system
branch: 005-sort-system
user: Osama-Raza
command: /sp.plan
labels: [plan, sorting, multi-criteria, implementation-strategy]
links:
  spec: specs/005-sort-system/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/005-sort-system/plan.md
  - specs/005-sort-system/research.md
  - specs/005-sort-system/data-model.md
tests:
---

## Prompt

Generate plan for spec: 005-phase2d-sort-system

Include:
1. Add sort() method to data_operations_skill
2. Support multiple sort keys (priority, created_at, title, id)
3. Support ascending/descending order
4. Extend cli_parser_agent for --sort and --order flags
5. Create handle_set_sort() for menu
6. Update handle_view_tasks() to apply sorting
7. Add sort state management (like filters)
8. Display active sort above results
9. Generate tests for all sort criteria
10. Update documentation

## Response snapshot

I generated the implementation plan for multi-criteria task sorting. Key decisions:

**Research findings:**
- Use Python's built-in sorted() with custom key functions (stable, efficient Timsort)
- Extend FilterState from Phase 2B rather than create separate SortState
- Apply sorting as final step in pipeline: filter → search → sort
- Map priority to numeric values (high=3, medium=2, low=1) for logical ordering
- ISO 8601 timestamp strings sort correctly lexicographically
- Stable sort uses ID as automatic tiebreaker

**Data Model:**
- Extended FilterState dataclass with sort_by and sort_order fields
- sort_by options: priority, created_at, updated_at, title, id, None (default)
- sort_order: "asc" (default) or "desc"
- Session-scoped for interactive menu, command-scoped for CLI

**Implementation Strategy:**
- Phase 1: Extend FilterState and add TaskStorage.sort() method
- Phase 2: Interactive menu integration (handle_set_sort, menu options)
- Phase 3: CLI integration (--sort and --order flags)
- Phase 4: Edge case handling and polish

**Key Integration Points:**
- Reuses FilterState pattern from Phase 2B (combined filter+sort state)
- Extends handle_view_tasks() to apply sorting after filters
- Uses same sort() method for both CLI and menu (consistency)
- Maintains backward compatibility (default ID ascending)

## Outcome

- ✅ Impact: Clear technical roadmap for sorting with minimal architectural changes.
- 🧪 Tests: Integration tests planned for all sort criteria and combinations.
- 📁 Files: Created plan.md, research.md, and data-model.md.
- 🔁 Next prompts: /sp.tasks
- 🧠 Reflection: Smart design - extending FilterState instead of new class reduces complexity and maintains consistency with existing patterns.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): PASS
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
