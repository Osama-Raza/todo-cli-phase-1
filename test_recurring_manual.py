#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Manual test script for daily recurring tasks functionality."""

import datetime
import sys
import io

# Set UTF-8 encoding for stdout to handle emoji
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from src.services.task_service import TaskService
from src.models.task import RecurrencePattern

def test_daily_recurring_task():
    """Test complete workflow for daily recurring tasks."""
    print("=" * 70)
    print("TESTING DAILY RECURRING TASKS - END TO END")
    print("=" * 70)

    # Create service
    service = TaskService()

    # Test 1: Create a daily recurring task
    print("\n[TEST 1] Creating daily recurring task...")
    task_id = service.create_task(
        title="Daily standup",
        description="Team sync meeting",
        priority="high"
    )
    print(f"✓ Created task ID: {task_id}")

    # Set recurrence pattern
    pattern = RecurrencePattern(type="daily", interval=1)
    service.update_task(task_id,
                       title="Daily standup",
                       description="Team sync meeting",
                       recurrence_pattern=pattern)
    print(f"✓ Set daily recurrence (every 1 day)")

    # View task details
    task = service.get_task(task_id)
    print(f"\nTask Details:")
    print(f"  ID: {task.id}")
    print(f"  Title: {task.title}")
    print(f"  Description: {task.description}")
    print(f"  Priority: {task.priority}")
    print(f"  Completed: {task.completed}")
    print(f"  Recurrence: {task.recurrence_pattern.type if task.recurrence_pattern else 'None'}")
    print(f"  Next Occurrence: {task.next_occurrence}")

    # Test 2: Complete the task
    print("\n[TEST 2] Completing task to trigger auto-generation...")
    initial_count = service.task_count
    print(f"Tasks before completion: {initial_count}")

    completed_task = service.complete_task(task_id)
    print(f"✓ Task {task_id} marked complete")

    # Check if new instance was created
    final_count = service.task_count
    print(f"Tasks after completion: {final_count}")

    if final_count == initial_count + 1:
        print("✓ SUCCESS: New instance auto-generated!")
    else:
        print("✗ FAILED: New instance was NOT created")
        return False

    # Test 3: Verify new instance details
    print("\n[TEST 3] Verifying new instance...")
    all_tasks = service.list_tasks()

    # Find the new uncompleted task
    new_task = None
    for t in all_tasks:
        if not t.completed and t.title == "Daily standup":
            new_task = t
            break

    if new_task is None:
        print("✗ FAILED: Could not find new uncompleted instance")
        return False

    print(f"New Task Details:")
    print(f"  ID: {new_task.id}")
    print(f"  Title: {new_task.title}")
    print(f"  Description: {new_task.description}")
    print(f"  Priority: {new_task.priority}")
    print(f"  Completed: {new_task.completed}")
    print(f"  Recurrence: {new_task.recurrence_pattern.type if new_task.recurrence_pattern else 'None'}")
    print(f"  Next Occurrence: {new_task.next_occurrence}")
    print(f"  Parent Task ID: {new_task.parent_task_id}")

    # Verify properties
    checks = []
    checks.append(("Title matches", new_task.title == "Daily standup"))
    checks.append(("Description matches", new_task.description == "Team sync meeting"))
    checks.append(("Priority matches", new_task.priority == "high"))
    checks.append(("Not completed", not new_task.completed))
    checks.append(("Has recurrence pattern", new_task.recurrence_pattern is not None))
    checks.append(("Parent task ID set", new_task.parent_task_id == task_id))

    # Check next_occurrence is in the future
    if new_task.next_occurrence:
        next_date = datetime.date.fromisoformat(new_task.next_occurrence[:10])
        today = datetime.date.today()
        tomorrow = today + datetime.timedelta(days=1)
        checks.append(("Next occurrence is tomorrow", next_date == tomorrow))

    print("\n[VERIFICATION CHECKS]")
    all_passed = True
    for check_name, passed in checks:
        status = "✓" if passed else "✗"
        print(f"  {status} {check_name}")
        if not passed:
            all_passed = False

    # Test 4: View task list display
    print("\n[TEST 4] Task List Display")
    print("-" * 70)
    print(f"{'ID':<3} | {'':<2} | {'Status':<8} | {'Priority':<8} | {'Next Due':<10} | Title")
    print("---+----+----------+----------+------------+------")

    for task in all_tasks:
        status = "[✓]" if task.completed else "[ ]"
        recur_indicator = "🔄" if task.recurrence_pattern and task.recurrence_pattern.type != "none" else "  "
        next_due = task.next_occurrence[:10] if task.next_occurrence else "-"
        print(f"{task.id:<3} | {recur_indicator} | {status:<8} | {task.priority:<8} | {next_due:<10} | {task.title}")

    print("-" * 70)

    # Test 5: Complete the new instance to verify chain continues
    print("\n[TEST 5] Testing recurrence chain...")
    print(f"Completing task {new_task.id} to verify chain continues...")
    service.complete_task(new_task.id)

    third_count = service.task_count
    if third_count == final_count + 1:
        print("✓ SUCCESS: Recurrence chain continues! Third instance created.")
    else:
        print("✗ FAILED: Recurrence chain broken")
        return False

    # Final summary
    print("\n" + "=" * 70)
    if all_passed:
        print("🎉 ALL TESTS PASSED! Daily recurring tasks are fully functional!")
        print("=" * 70)
        print("\nSummary:")
        print(f"  • Created 1 recurring task")
        print(f"  • Completed it 2 times")
        print(f"  • Auto-generated 2 new instances")
        print(f"  • Total tasks in system: {service.task_count}")
        print(f"  • Recurrence chain verified ✓")
        return True
    else:
        print("⚠️  SOME TESTS FAILED")
        print("=" * 70)
        return False

if __name__ == "__main__":
    success = test_daily_recurring_task()
    exit(0 if success else 1)
