# Quickstart: Basic Todo CLI

## Prerequisites

- Python 3.13 or higher
- UV package manager

## Installation

```bash
# Initialize UV project
uv init todo-cli --python 3.13

# Enter project directory
cd todo-cli

# Add project structure
mkdir -p src/models src/services src/cli src/lib tests/unit tests/integration
```

## Development Setup

```bash
# Install development dependencies
uv add --dev pytest pytest-cov

# Verify installation
python -m pytest --version
```

## Project Structure

```
todo-cli/
├── src/
│   ├── models/
│   │   └── task.py          # Task entity
│   ├── services/
│   │   ├── task_service.py  # CRUD operations
│   │   └── validation.py    # Input validation
│   ├── cli/
│   │   └── parser.py        # CLI argument parsing
│   └── lib/
│       └── errors.py        # Error handling
├── tests/
│   ├── unit/
│   └── integration/
├── pyproject.toml
└── README.md
```

## Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src --cov-report=term-missing

# Run specific test file
uv run pytest tests/unit/test_task.py
```

## Building the CLI

```bash
# Make main module executable
# Add to pyproject.toml:
# [project.scripts]
# todo = "src.cli.parser:main"

uv run todo --help
```

## Common Tasks

```bash
# Add a task
uv run todo add "Buy milk" "Get 2% from store"

# List tasks
uv run todo list

# Complete a task
uv run todo complete 1

# Update a task
uv run todo update 1 "Buy eggs" "Get free-range"

# Delete a task
uv run todo delete 1

# Uncomplete a task
uv run todo uncomplete 1
```
