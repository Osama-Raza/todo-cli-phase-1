"""Unit tests for the interactive menu module.
"""

import pytest
from unittest.mock import MagicMock, patch
from src.cli.menu import (
    show_menu,
    handle_keypress,
    MENU_OPTIONS,
    run_interactive_menu,
    handle_add_task,
    handle_view_tasks,
    handle_update_task,
    handle_delete_task,
    handle_complete_task,
    handle_uncomplete_task,
)


@patch("src.cli.menu.get_service")
@patch("src.cli.menu.validate_task_id")
@patch("src.cli.menu.wait_for_enter")
@patch("builtins.input", side_effect=["1", "Updated Title", "Updated Desc", "", ""])
def test_handle_update_task_success(mock_input, mock_wait, mock_validate_id, mock_get_service, capsys):
    """Test handle_update_task success flow."""
    from src.models.task import Task
    mock_service = MagicMock()
    mock_service.get_task.return_value = Task(id=1, title="Old Title", description="Old Desc", priority="medium", tags=[])
    mock_service.update_task.return_value = Task(id=1, title="Updated Title", description="Updated Desc", priority="medium", tags=[])
    mock_get_service.return_value = mock_service

    handle_update_task()

    mock_validate_id.assert_called_once_with(1)
    mock_service.update_task.assert_called_once_with(1, title="Updated Title", description="Updated Desc", priority=None, tags=None)
    captured = capsys.readouterr()
    assert "Success: Updated task 1" in captured.out


@patch("src.cli.menu.get_service")
@patch("src.cli.menu.validate_task_id")
@patch("src.cli.menu.wait_for_enter")
@patch("builtins.input", side_effect=["1", "y"])
def test_handle_delete_task_success(mock_input, mock_wait, mock_validate_id, mock_get_service, capsys):
    """Test handle_delete_task success flow."""
    from src.models.task import Task
    mock_service = MagicMock()
    mock_service.get_task.return_value = Task(id=1, title="Task to delete", description="...")
    mock_get_service.return_value = mock_service

    handle_delete_task()

    mock_validate_id.assert_called_once_with(1)
    mock_service.delete_task.assert_called_once_with(1)
    captured = capsys.readouterr()
    assert "Success: Deleted task 1" in captured.out


@patch("src.cli.menu.get_service")
@patch("src.cli.menu.validate_task_id")
@patch("src.cli.menu.wait_for_enter")
@patch("builtins.input", side_effect=["1"])
def test_handle_complete_task_success(mock_input, mock_wait, mock_validate_id, mock_get_service, capsys):
    """Test handle_complete_task success flow."""
    from src.models.task import Task
    mock_service = MagicMock()
    mock_service.complete_task.return_value = Task(id=1, title="...", description="...", completed=True)
    mock_get_service.return_value = mock_service

    handle_complete_task()

    mock_validate_id.assert_called_once_with(1)
    mock_service.complete_task.assert_called_once_with(1)
    captured = capsys.readouterr()
    assert "Success: Completed task 1" in captured.out



@patch("src.cli.menu.get_service")
@patch("src.cli.menu.wait_for_enter")
def test_handle_view_tasks_empty(mock_wait, mock_get_service, capsys):
    """Test handle_view_tasks with no tasks."""
    mock_service = MagicMock()
    mock_service.list_tasks.return_value = []
    mock_get_service.return_value = mock_service

    handle_view_tasks()

    captured = capsys.readouterr()
    assert "--- YOUR TASKS ---" in captured.out
    assert "No tasks found." in captured.out
    mock_wait.assert_called_once()


@patch("src.cli.menu.get_service")
@patch("src.cli.menu.wait_for_enter")
def test_handle_view_tasks_with_content(mock_wait, mock_get_service, capsys):
    """Test handle_view_tasks with existing tasks."""
    from src.models.task import Task
    mock_service = MagicMock()
    mock_service.list_tasks.return_value = [
        Task(id=1, title="Task 1", description="Desc 1", completed=False, priority="medium", tags=[]),
        Task(id=2, title="Task 2", description="Desc 2", completed=True, priority="high", tags=["work"]),
    ]
    mock_get_service.return_value = mock_service

    handle_view_tasks()

    captured = capsys.readouterr()
    assert "ID" in captured.out
    assert "Status" in captured.out
    assert "Priority" in captured.out
    assert "Tags" in captured.out
    assert "Task 1" in captured.out
    assert "Task 2" in captured.out
    mock_wait.assert_called_once()



@patch("src.cli.menu.get_service")
@patch("src.cli.menu.validate_task_input")
@patch("src.cli.menu.wait_for_enter")
@patch("builtins.input", side_effect=["New Task", "Description", "medium", ""])
def test_handle_add_task_success(mock_input, mock_wait, mock_validate, mock_get_service, capsys):
    """Test handle_add_task success flow."""
    mock_service = MagicMock()
    mock_service.create_task.return_value = 1
    mock_get_service.return_value = mock_service

    handle_add_task()

    mock_validate.assert_called_once_with("New Task", "Description")
    mock_service.create_task.assert_called_once_with("New Task", "Description", priority="medium", tags=[])
    mock_wait.assert_called_once()

    captured = capsys.readouterr()
    assert "Success: Added task 1: New Task" in captured.out


@patch("src.cli.menu.get_service")
@patch("src.cli.menu.validate_task_input")
@patch("src.cli.menu.wait_for_enter")
@patch("builtins.input", side_effect=["", "Description", "medium", ""])
def test_handle_add_task_validation_error(mock_input, mock_wait, mock_validate, mock_get_service, capsys):
    """Test handle_add_task validation error flow."""
    from src.lib.errors import ValidationError
    mock_validate.side_effect = ValidationError("title", "cannot be empty")

    handle_add_task()

    mock_wait.assert_called_once()
    captured = capsys.readouterr()
    assert "Error:" in captured.err
    assert "title: cannot be empty" in captured.err



def test_run_interactive_menu_keyboard_interrupt():
    """Test that run_interactive_menu handles KeyboardInterrupt and returns 0."""
    with patch("src.cli.menu.get_keypress", side_effect=KeyboardInterrupt):
        result = run_interactive_menu()
        assert result == 0


def test_run_interactive_menu_exit_option():
    """Test that selecting Exit option returns 0."""
    with patch("src.cli.menu.get_keypress", side_effect=["\n"]):
        # Mock handle_keypress to simulate Enter on the Exit option which raises SystemExit
        with patch("src.cli.menu.handle_keypress", side_effect=SystemExit(0)):
            with pytest.raises(SystemExit) as excinfo:
                run_interactive_menu()
            assert excinfo.value.code == 0

def test_run_interactive_menu_loop_execution():
    """Test that run_interactive_menu calls helper functions in loop."""
    # We use side_effect to provide a few inputs then break with KeyboardInterrupt
    with patch("src.cli.menu.show_menu") as mock_show:
        with patch("src.cli.menu.get_keypress", side_effect=["DOWN", KeyboardInterrupt]):
            with patch("src.cli.menu.handle_keypress", return_value=(True, 1)) as mock_handle:
                result = run_interactive_menu()
                assert result == 0
                assert mock_show.call_count == 2
                mock_handle.assert_called_with("DOWN", 0, len(MENU_OPTIONS))



def test_show_menu_rendering(capsys):
    """Test that show_menu() renders the menu correctly with an indicator."""
    selected_index = 0
    show_menu(selected_index)

    captured = capsys.readouterr()
    output = captured.out

    assert "TODO APP - MAIN MENU" in output
    assert "-> 1. Add Task" in output
    assert "   2. View All Tasks" in output
    assert "Use arrow keys (up/down) to navigate, Enter to select" in output


def test_show_menu_different_selection(capsys):
    """Test that show_menu() renders a different selection indicator."""
    selected_index = 2  # Search Tasks
    show_menu(selected_index)

    captured = capsys.readouterr()
    output = captured.out

    assert "   1. Add Task" in output
    assert "-> 3. Search Tasks" in output


class TestHandleKeypress:
    """Tests for handle_keypress() logic."""

    @patch("src.cli.menu.readchar")
    def test_navigation_up(self, mock_readchar):
        """Test UP arrow key navigation."""
        mock_readchar.key.UP = "UP"
        mock_readchar.key.DOWN = "DOWN"

        # From index 1 to 0
        handled, new_idx = handle_keypress("UP", 1, len(MENU_OPTIONS))
        assert handled is True
        assert new_idx == 0

        # From index 0 (wrap around to last menu option)
        handled, new_idx = handle_keypress("UP", 0, len(MENU_OPTIONS))
        assert handled is True
        assert new_idx == len(MENU_OPTIONS) - 1

    @patch("src.cli.menu.readchar")
    def test_navigation_down(self, mock_readchar):
        """Test DOWN arrow key navigation."""
        mock_readchar.key.UP = "UP"
        mock_readchar.key.DOWN = "DOWN"

        # From index 0 to 1
        handled, new_idx = handle_keypress("DOWN", 0, len(MENU_OPTIONS))
        assert handled is True
        assert new_idx == 1

        # From last index (wrap around to 0)
        handled, new_idx = handle_keypress("DOWN", len(MENU_OPTIONS) - 1, len(MENU_OPTIONS))
        assert handled is True
        assert new_idx == 0

    @patch("src.cli.menu.readchar")
    def test_unhandled_key(self, mock_readchar):
        """Test that unhandled keys return handled=False."""
        mock_readchar.key.UP = "UP"
        mock_readchar.key.DOWN = "DOWN"
        mock_readchar.key.ENTER = "ENTER"

        handled, new_idx = handle_keypress("x", 0, len(MENU_OPTIONS))
        assert handled is False
        assert new_idx is None

    @patch("src.cli.menu.readchar")
    def test_enter_key_executes_handler(self, mock_readchar):
        """Test that pressing Enter calls the handler."""
        mock_readchar.key.UP = "UP"
        mock_readchar.key.DOWN = "DOWN"
        mock_readchar.key.ENTER = "ENTER"

        # Mock the handler for the first option (Add Task)
        mock_handler = MagicMock()
        with patch.dict(MENU_OPTIONS[0], {"handler": mock_handler}):
            handled, new_idx = handle_keypress("ENTER", 0, len(MENU_OPTIONS))
            assert handled is True
            assert new_idx is None
            mock_handler.assert_called_once()
