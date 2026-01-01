# Quickstart: Task Due Dates and Notification Reminders

## Overview
Quick setup guide for implementing and using the due date and reminder functionality in the task management system.

## Prerequisites
- Python 3.13+ installed
- UV package manager installed
- System notifications enabled on your platform

## Dependencies Installation
```bash
uv pip install python-dateutil plyer pytz
```

## Core Components

### 1. Enhanced Task Model
The Task model now includes:
- `due_date`: Optional datetime field for task deadlines
- `reminders`: List of reminder configurations
- `reminder_sent`: List of sent reminder timestamps

### 2. Date Parser Utilities
Located in `src/lib/date_parser.py`, provides:
- Natural language date parsing
- Timezone conversion utilities
- Relative time calculations
- Due date formatting

### 3. Reminder Service
Located in `src/services/reminder_service.py`, provides:
- Reminder scheduling and notification
- Duplicate prevention
- Predefined reminder options

## Usage Examples

### Adding a Task with Due Date
```bash
python cli.py add "Submit report" "Complete quarterly report" --due "tomorrow 2pm"
```

### Adding a Task with Reminders
```bash
python cli.py add "Meeting prep" "Prepare presentation" --due "next Monday" --remind 60
```

### Viewing Tasks with Due Date Indicators
```bash
python cli.py list
```
- Red indicators for overdue tasks
- Yellow indicators for upcoming tasks (due within 24 hours)
- Green indicators for future tasks

### Filtering by Due Date Status
```bash
python cli.py list --filter-overdue
python cli.py list --filter-upcoming
```

### Sorting by Due Date
```bash
python cli.py list --sort due_date
```

## Menu Integration
- Enhanced menu options for setting due dates during task creation
- Reminder configuration options in task update workflow
- Visual indicators for due dates in task display

## Configuration Options

### Predefined Reminder Times
- 5 minutes before
- 15 minutes before
- 30 minutes before
- 1 hour before
- 2 hours before
- 1 day before
- 3 days before

### Custom Reminders
- Specify any number of minutes before due date
- Multiple reminders allowed per task

## Development Setup

### Running Tests
```bash
python -m pytest tests/unit/test_reminder_service.py
python -m pytest tests/unit/test_date_parser.py
python -m pytest tests/unit/test_task_service.py
```

### Testing Due Date Functionality
```bash
# Test date parsing
python -c "from src.lib.date_parser import parse_date; print(parse_date('tomorrow'))"

# Test reminder service
python -c "from src.services.reminder_service import ReminderService; rs = ReminderService()"
```

## Troubleshooting

### Notifications Not Working
- Check if system notifications are enabled on your platform
- Verify plyer library is properly installed
- On Linux, ensure notification-daemon is running

### Date Parsing Issues
- Natural language dates: "tomorrow", "next Monday", "in 2 hours"
- Standard formats: "YYYY-MM-DD", "MM/DD/YYYY", "YYYY-MM-DD HH:MM"
- If parsing fails, use standard date formats

### Timezone Considerations
- All due dates are stored in UTC
- Display shows local time conversion
- Reminders are scheduled based on local time

## Performance Considerations
- Reminder checks run efficiently with O(n) complexity
- Date calculations optimized for large task lists
- Caching implemented for repeated status calculations