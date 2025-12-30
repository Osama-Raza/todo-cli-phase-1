"""Integration tests for the todo CLI application.

Tests the CLI module directly rather than via subprocess,
since in-memory storage doesn't persist between processes.
"""

import sys

import pytest

from src.cli.parser import create_parser
from src.services.task_service import get_service, reset_service


class TestCLIAdd:
    """Integration tests for the 'add' command."""

    def setup_method(self) -> None:
        """Reset service before each test."""
        reset_service()

    def test_add_single_task(self, capsys: pytest.CaptureFixture) -> None:
        """Test adding a single task."""
        parser = create_parser()
        args = parser.parse_args(["add", "Buy milk", "Get 2% from store"])

        from src.cli.parser import cmd_add
        result = cmd_add(args)

        assert result == 0
        captured = capsys.readouterr()
        assert "Added task" in captured.out
        assert "Buy milk" in captured.out

    def test_add_multiple_tasks(self, capsys: pytest.CaptureFixture) -> None:
        """Test adding multiple tasks increments IDs."""
        parser = create_parser()

        args1 = parser.parse_args(["add", "Task 1", "Description 1"])
        result1 = cmd_add(args1)

        args2 = parser.parse_args(["add", "Task 2", "Description 2"])
        result2 = cmd_add(args2)

        assert result1 == 0
        assert result2 == 0
        captured = capsys.readouterr()
        assert "Added task 1" in captured.out
        assert "Added task 2" in captured.out

    def test_add_empty_title_shows_error(self, capsys: pytest.CaptureFixture) -> None:
        """Test that empty title shows error."""
        parser = create_parser()
        args = parser.parse_args(["add", "", "Valid description"])

        result = cmd_add(args)

        assert result != 0
        captured = capsys.readouterr()
        assert "Error" in captured.err

    def test_add_empty_description_shows_error(self, capsys: pytest.CaptureFixture) -> None:
        """Test that empty description shows error."""
        parser = create_parser()
        args = parser.parse_args(["add", "Valid title", ""])

        result = cmd_add(args)

        assert result != 0
        captured = capsys.readouterr()
        assert "Error" in captured.err

    def test_add_title_too_long_shows_error(self, capsys: pytest.CaptureFixture) -> None:
        """Test that title exceeding 200 chars shows error."""
        long_title = "x" * 201
        parser = create_parser()
        args = parser.parse_args(["add", long_title, "Valid description"])

        result = cmd_add(args)

        assert result != 0
        captured = capsys.readouterr()
        assert "Error" in captured.err


class TestCLIList:
    """Integration tests for the 'list' command."""

    def setup_method(self) -> None:
        """Reset service before each test."""
        reset_service()

    def test_list_empty(self, capsys: pytest.CaptureFixture) -> None:
        """Test listing with no tasks shows helpful message."""
        parser = create_parser()
        args = parser.parse_args(["list"])

        from src.cli.parser import cmd_list
        result = cmd_list(args)

        assert result == 0
        captured = capsys.readouterr()
        assert "No tasks" in captured.out or "empty" in captured.out.lower()

    def test_list_shows_added_tasks(self, capsys: pytest.CaptureFixture) -> None:
        """Test that added tasks appear in list."""
        parser = create_parser()

        # Add tasks
        add_args1 = parser.parse_args(["add", "Buy milk", "Get 2% from store"])
        cmd_add(add_args1)
        add_args2 = parser.parse_args(["add", "Call mom", "Discuss weekend"])
        cmd_add(add_args2)

        # List tasks
        list_args = parser.parse_args(["list"])
        result = cmd_list(list_args)

        assert result == 0
        captured = capsys.readouterr()
        assert "Buy milk" in captured.out
        assert "Call mom" in captured.out

    def test_list_shows_completion_status(self, capsys: pytest.CaptureFixture) -> None:
        """Test that list shows completion status."""
        parser = create_parser()

        # Add and complete a task
        add_args = parser.parse_args(["add", "Task 1", "Description 1"])
        cmd_add(add_args)
        complete_args = parser.parse_args(["complete", "1"])
        cmd_complete(complete_args)

        # List tasks
        list_args = parser.parse_args(["list"])
        result = cmd_list(list_args)

        assert result == 0
        captured = capsys.readouterr()
        # Should show status indicators like [x] or [ ]
        assert "[" in captured.out and "]" in captured.out


class TestCLIComplete:
    """Integration tests for the 'complete' command."""

    def setup_method(self) -> None:
        """Reset service before each test."""
        reset_service()

    def test_complete_task(self, capsys: pytest.CaptureFixture) -> None:
        """Test completing a task."""
        parser = create_parser()

        # Add task
        add_args = parser.parse_args(["add", "Task 1", "Description 1"])
        cmd_add(add_args)

        # Complete task
        complete_args = parser.parse_args(["complete", "1"])
        result = cmd_complete(complete_args)

        assert result == 0
        captured = capsys.readouterr()
        assert "Completed" in captured.out or "complete" in captured.out.lower()

    def test_complete_nonexistent_task_shows_error(self, capsys: pytest.CaptureFixture) -> None:
        """Test that completing non-existent task shows error."""
        parser = create_parser()
        complete_args = parser.parse_args(["complete", "999"])

        result = cmd_complete(complete_args)

        assert result != 0
        captured = capsys.readouterr()
        assert "not found" in captured.err.lower() or "Error" in captured.err

    def test_complete_already_complete_task_shows_error(self, capsys: pytest.CaptureFixture) -> None:
        """Test that completing already complete task shows error."""
        parser = create_parser()

        # Add and complete task
        add_args = parser.parse_args(["add", "Task 1", "Description 1"])
        cmd_add(add_args)
        complete_args1 = parser.parse_args(["complete", "1"])
        cmd_complete(complete_args1)

        # Try to complete again
        complete_args2 = parser.parse_args(["complete", "1"])
        result = cmd_complete(complete_args2)

        assert result != 0
        captured = capsys.readouterr()
        assert "already" in captured.err.lower() or "Error" in captured.err


class TestCLIUncomplete:
    """Integration tests for the 'uncomplete' command."""

    def setup_method(self) -> None:
        """Reset service before each test."""
        reset_service()

    def test_uncomplete_task(self, capsys: pytest.CaptureFixture) -> None:
        """Test uncompleting a task."""
        parser = create_parser()

        # Add, complete, then uncomplete
        add_args = parser.parse_args(["add", "Task 1", "Description 1"])
        cmd_add(add_args)
        complete_args = parser.parse_args(["complete", "1"])
        cmd_complete(complete_args)
        uncomplete_args = parser.parse_args(["uncomplete", "1"])
        result = cmd_uncomplete(uncomplete_args)

        assert result == 0
        captured = capsys.readouterr()
        assert "incomplete" in captured.out.lower() or "uncomplete" in captured.out.lower()

    def test_uncomplete_nonexistent_task_shows_error(self, capsys: pytest.CaptureFixture) -> None:
        """Test that uncompleting non-existent task shows error."""
        parser = create_parser()
        uncomplete_args = parser.parse_args(["uncomplete", "999"])

        result = cmd_uncomplete(uncomplete_args)

        assert result != 0
        captured = capsys.readouterr()
        assert "not found" in captured.err.lower() or "Error" in captured.err

    def test_uncomplete_incomplete_task_shows_error(self, capsys: pytest.CaptureFixture) -> None:
        """Test that uncompleting incomplete task shows error."""
        parser = create_parser()

        # Add task (don't complete it)
        add_args = parser.parse_args(["add", "Task 1", "Description 1"])
        cmd_add(add_args)
        uncomplete_args = parser.parse_args(["uncomplete", "1"])
        result = cmd_uncomplete(uncomplete_args)

        assert result != 0
        captured = capsys.readouterr()
        assert "already" in captured.err.lower() or "Error" in captured.err


class TestCLIDelete:
    """Integration tests for the 'delete' command."""

    def setup_method(self) -> None:
        """Reset service before each test."""
        reset_service()

    def test_delete_task(self, capsys: pytest.CaptureFixture) -> None:
        """Test deleting a task."""
        parser = create_parser()

        # Add task
        add_args = parser.parse_args(["add", "Task 1", "Description 1"])
        cmd_add(add_args)

        # Delete task
        delete_args = parser.parse_args(["delete", "1"])
        result = cmd_delete(delete_args)

        assert result == 0
        captured = capsys.readouterr()
        assert "Deleted" in captured.out

    def test_delete_nonexistent_task_shows_error(self, capsys: pytest.CaptureFixture) -> None:
        """Test that deleting non-existent task shows error."""
        parser = create_parser()
        delete_args = parser.parse_args(["delete", "999"])

        result = cmd_delete(delete_args)

        assert result != 0
        captured = capsys.readouterr()
        assert "not found" in captured.err.lower() or "Error" in captured.err

    def test_delete_remaining_tasks_unaffected(self, capsys: pytest.CaptureFixture) -> None:
        """Test that deleting one task doesn't affect others."""
        parser = create_parser()

        # Add two tasks
        cmd_add(parser.parse_args(["add", "Task 1", "Description 1"]))
        capsys.readouterr()  # Clear output
        cmd_add(parser.parse_args(["add", "Task 2", "Description 2"]))
        capsys.readouterr()  # Clear output

        # Delete first task
        cmd_delete(parser.parse_args(["delete", "1"]))
        capsys.readouterr()  # Clear output

        # List remaining tasks
        list_args = parser.parse_args(["list"])
        result = cmd_list(list_args)

        assert result == 0
        captured = capsys.readouterr()
        assert "Task 1" not in captured.out
        assert "Task 2" in captured.out


class TestCLIUpdate:
    """Integration tests for the 'update' command."""

    def setup_method(self) -> None:
        """Reset service before each test."""
        reset_service()

    def test_update_task(self, capsys: pytest.CaptureFixture) -> None:
        """Test updating a task."""
        parser = create_parser()

        # Add task
        add_args = parser.parse_args(["add", "Task 1", "Description 1"])
        cmd_add(add_args)

        # Update task
        update_args = parser.parse_args(["update", "1", "New title", "New description"])
        result = cmd_update(update_args)

        assert result == 0
        captured = capsys.readouterr()
        assert "Updated" in captured.out or "Update" in captured.out

    def test_update_nonexistent_task_shows_error(self, capsys: pytest.CaptureFixture) -> None:
        """Test that updating non-existent task shows error."""
        parser = create_parser()
        update_args = parser.parse_args(["update", "999", "New title", "New description"])

        result = cmd_update(update_args)

        assert result != 0
        captured = capsys.readouterr()
        assert "not found" in captured.err.lower() or "Error" in captured.err


class TestCLIHelp:
    """Integration tests for CLI help."""

    def test_help_shows_available_commands(self) -> None:
        """Test that help shows all available commands."""
        parser = create_parser()

        # Get help text
        help_text = parser.format_help()

        assert "add" in help_text
        assert "list" in help_text
        assert "complete" in help_text


# Import command handlers at module level for tests
from src.cli.parser import cmd_add, cmd_complete, cmd_delete, cmd_list, cmd_uncomplete, cmd_update
