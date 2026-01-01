"""Reminder service for sending notifications before task due dates."""

import datetime
from typing import List, Dict
from plyer import notification
from src.models.task import Task


class ReminderService:
    """Service class for managing task reminders and sending notifications."""

    def __init__(self) -> None:
        """Initialize the reminder service."""
        pass

    def check_reminders_for_task(self, task: Task) -> List[str]:
        """Check if any reminders should be sent for a given task.

        Args:
            task: The task to check for reminders.

        Returns:
            List of timestamps for which reminders have been sent.
        """
        if not task.due_date or not task.reminders or task.completed:
            # No due date, no reminders set, or task is completed - no reminders to send
            return []

        # Parse the due date
        try:
            due_datetime = datetime.datetime.fromisoformat(task.due_date.replace('Z', '+00:00'))
        except ValueError:
            # Invalid due date format
            return []

        now = datetime.datetime.now()
        time_until_due = due_datetime - now

        # Track which reminders have been sent
        sent_reminders = []

        for reminder_config in task.reminders:
            if not isinstance(reminder_config, dict) or "time_before" not in reminder_config:
                continue

            time_before_minutes = reminder_config["time_before"]

            # Calculate when the reminder should be sent
            reminder_time = due_datetime - datetime.timedelta(minutes=time_before_minutes)

            # Check if it's time to send the reminder and if it hasn't been sent yet
            if now >= reminder_time and reminder_config.get("sent", False) is False:
                # Send the notification
                self.send_notification(
                    title=f"Task Reminder: {task.title}",
                    message=f"Your task '{task.title}' is due in {time_before_minutes} minutes!",
                    timeout=10
                )

                # Add to sent reminders
                sent_reminders.append(reminder_time.isoformat())

                # Update the reminder config to mark it as sent
                reminder_config["sent"] = True
                reminder_config["sent_at"] = now.isoformat()

        return sent_reminders

    def send_notification(self, title: str, message: str, timeout: int = 10) -> bool:
        """Send a system notification.

        Args:
            title: The notification title.
            message: The notification message.
            timeout: Timeout for the notification in seconds.

        Returns:
            True if notification was sent successfully, False otherwise.
        """
        try:
            notification.notify(
                title=title,
                message=message,
                timeout=timeout
            )
            return True
        except Exception:
            # If notification fails, we don't want to crash the application
            return False

    def check_and_send_reminders(self, tasks: List[Task]) -> dict:
        """Check all tasks for pending reminders and send notifications.

        Args:
            tasks: List of tasks to check for reminders.

        Returns:
            Dictionary with statistics about reminder processing.
        """
        stats = {
            "checked_tasks": 0,
            "sent_reminders": 0,
            "errors": 0
        }

        for task in tasks:
            stats["checked_tasks"] += 1

            try:
                sent_reminders = self.check_reminders_for_task(task)
                stats["sent_reminders"] += len(sent_reminders)
            except Exception:
                stats["errors"] += 1

        return stats

    def add_reminder_to_task(self, task: Task, time_before: int, reminder_type: str = "custom") -> bool:
        """Add a reminder to a task.

        Args:
            task: The task to add the reminder to.
            time_before: Number of minutes before due date to send reminder.
            reminder_type: Type of reminder ('predefined' or 'custom').

        Returns:
            True if reminder was added successfully, False otherwise.
        """
        if time_before <= 0:
            return False

        if not hasattr(task, 'reminders'):
            task.reminders = []

        # Create reminder configuration
        reminder_config = {
            "time_before": time_before,
            "type": reminder_type,
            "sent": False,
            "created_at": datetime.datetime.now().isoformat()
        }

        task.reminders.append(reminder_config)
        return True

    def get_predefined_reminder_options(self) -> List[Dict[str, any]]:
        """Get predefined reminder time options.

        Returns:
            List of predefined reminder options with time_before values in minutes.
        """
        return [
            {"label": "5 minutes before", "time_before": 5},
            {"label": "15 minutes before", "time_before": 15},
            {"label": "30 minutes before", "time_before": 30},
            {"label": "1 hour before", "time_before": 60},
            {"label": "2 hours before", "time_before": 120},
            {"label": "1 day before", "time_before": 1440},  # 24 * 60 minutes
            {"label": "3 days before", "time_before": 4320},  # 3 * 24 * 60 minutes
        ]

    def prevent_duplicate_reminders(self, task: Task, reminder_time: str) -> bool:
        """Check if a reminder has already been sent for a specific time.

        Args:
            task: The task to check.
            reminder_time: The time of the reminder to check.

        Returns:
            True if reminder has already been sent, False otherwise.
        """
        if not hasattr(task, 'reminder_sent') or not task.reminder_sent:
            return False

        return reminder_time in task.reminder_sent

    def track_sent_reminder(self, task: Task, reminder_time: str) -> bool:
        """Track that a reminder has been sent for a task.

        Args:
            task: The task for which reminder was sent.
            reminder_time: The time when the reminder was sent.

        Returns:
            True if tracking was successful, False otherwise.
        """
        if not hasattr(task, 'reminder_sent'):
            task.reminder_sent = []

        if reminder_time not in task.reminder_sent:
            task.reminder_sent.append(reminder_time)
            return True

        return False