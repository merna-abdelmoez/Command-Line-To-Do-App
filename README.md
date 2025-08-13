# Command-Line To-Do App

A simple yet powerful command-line to-do list application built with Python. Manage your tasks efficiently with features like priorities, tags, due dates, and more.

## Features

- ✅ Add, edit, and delete tasks
- 🎯 Set task priorities (low, normal, high, urgent)
- 🏷️ Organize tasks with tags
- 📅 Set due dates for tasks
- ✔️ Mark tasks as done/completed
- 🔍 Search tasks by keyword or tag
- 📊 Export tasks to CSV or JSON format
- ↩️ Undo last action
- 🎨 Color-coded output for better visibility

## Installation

1. Clone or download this repository
2. Install required dependencies:
   ```bash
   pip install termcolor
   ```

## Usage

The application uses a command-line interface with various subcommands. Here are the available commands:

### Adding Tasks

```bash
python todo.py add "Task title"
python todo.py add "Important task" --priority high
python todo.py add "Work task" --tags work,urgent --due 2025-12-31
```

Options:
- `--priority`: Set priority (low, normal, high, urgent)
- `--tags`: Add comma-separated tags
- `--due`: Set due date (YYYY-MM-DD format)

### Listing Tasks

```bash
python todo.py list                    
python todo.py list --pending          
python todo.py list --done            
python todo.py list --sort priority    
python todo.py list --sort due        
```

### Marking Tasks as Done

```bash
python todo.py done "Task title"       
python todo.py done <task-id>          
```

### Editing Tasks

```bash
python todo.py edit <identifier> --title "New title"
python todo.py edit <identifier> --priority urgent
python todo.py edit <identifier> --tags work,personal
python todo.py edit <identifier> --due 2025-12-25
```

### Deleting Tasks

```bash
python todo.py delete "Task title"     
python todo.py delete <task-id>       
```

### Searching Tasks

```bash
python todo.py search --keyword "meeting"
python todo.py search --tag work
```

### Exporting Tasks

```bash
python todo.py export                  
python todo.py export --format json   
python todo.py export --pending       
python todo.py export --done         
```

### Undo Last Action

```bash
python todo.py undo
```

### Get File Path

```bash
python todo.py path                   
```

## Task Properties

Each task has the following properties:

- **ID**: Unique identifier (UUID)
- **Title**: Task description
- **Priority**: low, normal, high, or urgent
- **Tags**: List of tags for organization
- **Status**: Done or pending
- **Created At**: Timestamp when task was created
- **Due Date**: Optional due date

## Priority Color Coding

Tasks are displayed with color coding based on priority:
- 🔴 **Urgent**: Red text
- 🟡 **High**: Yellow text
- ⚪ **Normal**: Default color
- 🔵 **Low**: Blue text

## File Structure

The application creates the following files:

- `todo_cli.json`: Main tasks storage file
- `todo_cli_undo.json`: Backup for undo functionality
- `todo_export.csv` / `todo_export.json`: Export files

## Examples

### Basic Workflow

```bash
# Add some tasks
python todo.py add "Buy groceries" --priority high --tags personal
python todo.py add "Finish project" --priority urgent --tags work --due 2025-08-20
python todo.py add "Call dentist" --tags health

# List all pending tasks
python todo.py list --pending

# Mark a task as done
python todo.py done "Buy groceries"

# Search for work-related tasks
python todo.py search --tag work

# Export pending tasks to JSON
python todo.py export --format json --pending
```

### Advanced Usage

```bash
# Add a task with multiple tags
python todo.py add "Team meeting" --tags work,meeting,weekly --priority normal

# Edit an existing task
python todo.py edit "Team meeting" --priority high --due 2025-08-15

# List tasks sorted by due date
python todo.py list --sort due

# Undo the last action
python todo.py undo
```

## Error Handling

- Duplicate task prevention: Won't add tasks with identical titles if they're still pending
- Task not found: Clear error messages when trying to operate on non-existent tasks
- File handling: Graceful handling of missing or empty task files


