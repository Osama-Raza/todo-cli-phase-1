<!--
Version change: 1.0.0 → 1.1.0
List of modified principles:
- VI. Technology Stack Compliance: Added created_at, updated_at to model requirements.
Added sections:
- Additional Constraints > Data Model Requirements (Phase II)
- Additional Constraints > Search & Filtering Capabilities
- Additional Constraints > Sorting Capabilities
Templates requiring updates:
- ✅ updated: .specify/templates/plan-template.md
- ✅ updated: .specify/templates/spec-template.md
- ✅ updated: .specify/templates/tasks-template.md
Follow-up TODOs: None.
-->
# Todo-Evolution Constitution

## Core Principles

### I. AI-First Development
All code MUST be generated exclusively through Claude Code. Manual coding is prohibited.
Rationale: Ensures consistency, enforces project standards, and leverages AI capabilities
for quality code generation. Every change must flow through the specified agent workflow.

### II. Clean Architecture
All code MUST follow clean architecture principles with clear separation of concerns:
Models, services, and CLI components MUST be independently testable and documented.
Rationale: Enables maintainability, testability, and extensibility of the codebase.

### III. Type Safety and Documentation
All Python code MUST include type hints and docstrings for all public functions, classes,
and modules. Rationale: Improves code clarity, enables static analysis, and supports
IDE assistance for development.

### IV. Test-First Development (NON-NEGOTIABLE)
Every feature MUST have corresponding tests. TDD cycle MUST be followed: tests written
→ user approved → tests fail → implement → tests pass → refactor. Rationale: Ensures
code correctness and enables safe refactoring.

### V. Reusable Intelligence Strategy
The project MUST leverage reusable intelligence components:
- **Subagents**: validation-agent, cli-parser-agent, test-generator-agent
- **Skills**: error-handling-skill, data-operations-skill
Rationale: Accelerates development through reusable patterns and consistent implementations.

### VI. Technology Stack Compliance
Project MUST use:
- Python 3.13+ with type hints
- UV package manager for dependency management
- In-memory storage for data persistence
- Models MUST include metadata: `priority`, `tags`, `created_at`, `updated_at`
Rationale: Ensures consistency across the codebase and aligns with Stage II intermediate goals.

## Additional Constraints

### Technology Stack Requirements
- **Language**: Python 3.13 or higher
- **Package Manager**: UV (must be used for all dependency management)
- **Storage**: In-memory data structures (no external databases)
- **CLI Framework**: Must support text-based I/O protocol
- **Backward Compatibility**: Phase II features MUST maintain full backward compatibility with Phase I logic.

### Data Model Requirements (Phase II)
- **Task Model**: MUST be enhanced with `priority` (Enum/Int), `tags` (List of strings), `created_at` (ISO timestamp), and `updated_at` (ISO timestamp).
- **Invariants**: Existing tasks from Phase I MUST be migratable or compatible with the new schema (e.g., default values for new fields).

### Search & Filtering Capabilities
- System MUST support filtering by `priority`, `status`, and `tags`.
- System MUST support substring search across titles and descriptions.

### Sorting Capabilities
- System MUST support sorting by `created_at`, `updated_at`, and `priority`.
- Default sort order MUST be documented per view.

### Code Quality Standards
- All public APIs MUST have docstrings following Google style
- Type hints MUST be present for all function signatures
- Functions MUST NOT exceed 50 lines unless functionally necessary
- Classes MUST have single responsibility

### Development Workflow
- All changes MUST flow through Claude Code agents
- Each feature MUST have corresponding test coverage
- Commits MUST reference associated user stories
- Pull requests MUST include verification of test coverage

## Development Workflow

### Agent Execution Model
All development tasks MUST be executed through the specified agent workflow:
1. **validation-agent**: Validates input data and business rules
2. **cli-parser-agent**: Handles command-line argument parsing
3. **test-generator-agent**: Generates tests for implemented features

### Skill Reusability
Reusable skills MUST be created for cross-cutting concerns:
1. **error-handling-skill**: Consistent error handling across all components
2. **data-operations-skill**: Standardized CRUD operations for in-memory storage (updated for search/filter/sort)

### Code Review Requirements
- All PRs MUST verify compliance with constitution principles
- Test coverage MUST not decrease below 80%
- Type checking MUST pass without warnings
- Documentation MUST be updated for API changes

## Governance

This constitution supersedes all other development practices. Amendments require:
- Documentation of the proposed change
- Review and approval from project stakeholders
- Migration plan for existing code (if applicable)

**Version**: 1.1.0 | **Ratified**: 2025-12-29 | **Last Amended**: 2025-12-30
