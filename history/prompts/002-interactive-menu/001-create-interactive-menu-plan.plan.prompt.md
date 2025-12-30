---
id: "001"
title: "Create interactive menu plan"
stage: "plan"
date: "2025-12-29"
surface: "agent"
model: "sonnet-4-5"
feature: "002-interactive-menu"
branch: "002-interactive-menu"
user: "Claude Code User"
command: "/sp.plan"
labels: [plan,interactive-menu,cli]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - "specs/002-interactive-menu/plan.md"
  - "specs/002-interactive-menu/data-model.md"
  - "specs/002-interactive-menu/quickstart.md"
tests: []
---

## Prompt

Generate implementation plan for updated spec: 001-phase1-basic-todo

Changes required: Add interactive CLI menu interface

Plan should cover:

1. Analysis Phase:
   - Review current main.py structure
   - Identify where to add menu logic
   - Determine mode detection (args vs no args)

2. Design Phase:
   - Design menu display function
   - Design input collection functions
   - Design menu loop structure
   - Plan integration with existing MainAgent

3. Implementation Phase:
   - Create show_menu() function
   - Create get_user_choice() function
   - Create get_task_input() for add/update
   - Create get_task_id() for delete/complete operations
   - Create wait_for_enter() for pause functionality
   - Add menu loop with switch/case for choices
   - Integrate with existing command-line argument mode
   - Add mode detection at entry point

4. Refinement Phase:
   - Improve UX (clear messages, formatting)
   - Add input validation
   - Handle edge cases (invalid menu choices)

## Response snapshot

Created implementation plan for interactive CLI menu (002-interactive-menu) with:

**Technical Decisions:**
- Mode detection via argparse (args.command is None when no args)
- Input handling via built-in input() (no external dependencies)
- Menu loop with while True and try/except for clean Ctrl+C exit

**New Files to Create:**
- src/cli/menu.py - Interactive menu implementation
- tests/unit/test_menu.py - Menu unit tests
- tests/integration/test_menu.py - Menu integration tests

**Modified Files:**
- src/cli/parser.py - Update main() for mode detection

**Architecture:**
- Menu logic separated into src/cli/menu.py
- Reuses existing TaskService and validation functions
- Maintains backward compatibility with CLI arguments

## Outcome

- ✅ Impact: Created detailed implementation plan for interactive menu
- 🧪 Tests: Plan specifies TDD approach with tests first
- 📁 Files: 3 created (plan.md, data-model.md, quickstart.md)
- 🔁 Next prompts: /sp.tasks to generate implementation tasks
- 🧠 Reflection: Feature integrates well with existing codebase. Mode detection is clean - when no arguments provided, argparse.command is None which naturally triggers menu mode.

## Evaluation notes (flywheel)

- Failure modes observed: N/A
- Graders run and results (PASS/FAIL): Constitution check - all 6 principles pass
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): N/A
