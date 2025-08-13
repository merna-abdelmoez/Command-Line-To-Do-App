import json
import uuid
import argparse
from datetime import datetime
from pathlib import Path
from termcolor import colored
import shutil
import csv

BASE_DIR = Path(__file__).parent
TASKS_FILE = BASE_DIR / "todo_cli.json"
UNDO_FILE = BASE_DIR / "todo_cli_undo.json"

def load_tasks():
    if not TASKS_FILE.exists() or TASKS_FILE.read_text().strip() == "":
        return []  # file doesn't exist or is empty
    return json.loads(TASKS_FILE.read_text())


def save_tasks(tasks):
    TASKS_FILE.write_text(json.dumps(tasks, indent=2))

def save_undo(tasks):
    UNDO_FILE.write_text(json.dumps(tasks, indent=2))

def undo():
    if UNDO_FILE.exists():
        shutil.copy(UNDO_FILE, TASKS_FILE)
        print(colored("Undo successful.", "yellow"))
    else:
        print(colored("No action to undo.", "red"))

def add_task(title, priority="normal", tags=None, due=None):
    tasks = load_tasks()
    for t in tasks:
        if not t["done"] and t["title"].strip().lower() == title.strip().lower():
            print(colored(f"Task '{title}' already exists and is not done yet.", "red"))
            return

    save_undo(tasks)
    
    task = {
        "id": str(uuid.uuid4()),
        "title": title,
        "priority": priority,
        "tags": tags or [],
        "done": False,
        "created_at": str(datetime.now()),
        "due": due,
    }

    tasks.append(task)
    save_tasks(tasks)
    print(colored(f"Task added: {title}", "green"))


def list_tasks(show="all", sort_by=None):
    tasks = load_tasks()
    if show == "pending":
        tasks = [t for t in tasks if not t["done"]]
    elif show == "done":
        tasks = [t for t in tasks if t["done"]]

    if sort_by == "priority":
        priority_order = {"urgent": 0, "high": 1, "normal": 2, "low": 3}
        tasks.sort(key=lambda x: priority_order.get(x["priority"], 2))
    elif sort_by == "due":
        tasks.sort(key=lambda x: x["due"] or "9999-12-31")

    for t in tasks:
        status = colored("✔", "green") if t["done"] else colored("✖", "red")
        title = t["title"]
        if t["priority"] == "urgent":
            title = colored(title, "red")
        elif t["priority"] == "high":
            title = colored(title, "yellow")
        elif t["priority"] == "low":
            title = colored(title, "blue")
        due_str = f" (Due: {t['due']})" if t.get("due") else ""
        tags_str = f" [Tags: {', '.join(t['tags'])}]" if t["tags"] else ""
        print(f"{t['id']} {status} {title}{due_str}{tags_str}")

def find_task(identifier):
    tasks = load_tasks()
    for task in tasks:
        if task['title'] == identifier or task['id'] == identifier:
            return task
    return None


def mark_done(identifier):
    tasks = load_tasks()       
    save_undo(tasks)           

    # find task in the same list
    task = next((t for t in tasks if t["id"] == identifier or t["title"] == identifier), None)

    if task:
        task["done"] = True
        save_tasks(tasks)   
        print(colored(f"Task marked as done: {task['title']}", "green"))
    else:
        print(colored("Task not found.", "red"))


def delete_task(identifier):
    tasks = load_tasks()
    save_undo(tasks)
    task = find_task(identifier)
    if task:
        tasks.remove(task)
        save_tasks(tasks)
        print(colored(f"Task deleted: {task['title']}", "green"))
    else:
        print(colored("Task not found.", "red"))

def edit_task(identifier, title=None, priority=None, tags=None, due=None):
    tasks = load_tasks()
    save_undo(tasks)
    task = find_task(identifier)
    if task:
        if title: task["title"] = title
        if priority: task["priority"] = priority
        if tags is not None: task["tags"] = tags
        if due: task["due"] = due
        save_tasks(tasks)
        print(colored(f"Task updated: {task['title']}", "green"))
    else:
        print(colored("Task not found.", "red"))

def search_tasks(keyword=None, tag=None):
    tasks = load_tasks()
    results = tasks
    if keyword:
        results = [t for t in results if keyword.lower() in t["title"].lower()]
    if tag:
        results = [t for t in results if tag in t["tags"]]
    if not results:
        print(colored("No matching tasks found.", "red"))
    else:
        for t in results:
            status = colored("✔", "green") if t["done"] else colored("✖", "red")
            print(f"{t['id']} {status} {t['title']} [Tags: {', '.join(t['tags'])}]")

def export_tasks(format="csv", show="all"):
    tasks = load_tasks()
    if show == "pending":
        tasks = [t for t in tasks if not t["done"]]
    elif show == "done":
        tasks = [t for t in tasks if t["done"]]

    out_file = BASE_DIR / f"todo_export.{format}"
    
    if format == "json":
        out_file.write_text(json.dumps(tasks, indent=2))
    else:
        with open(out_file, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["id", "title", "priority", "tags", "done", "due"])
            writer.writeheader()
            for t in tasks:
                writer.writerow({
                    "id": t["id"],
                    "title": t["title"],
                    "priority": t["priority"],
                    "tags": ",".join(t["tags"]),
                    "done": t["done"],
                    "due": t.get("due","")
                })
    print(colored(f"Tasks exported to {out_file}", "green"))

# CLI
parser = argparse.ArgumentParser(description="CLI To-Do App")
subparsers = parser.add_subparsers(dest="command")

add_parser = subparsers.add_parser("add")
add_parser.add_argument("title")
add_parser.add_argument("--priority", choices=["low", "normal", "high", "urgent"], default="normal")
add_parser.add_argument("--tags", type=lambda s: s.split(","))
add_parser.add_argument("--due", type=str)

list_parser = subparsers.add_parser("list")
list_parser.add_argument("--pending", action="store_true")
list_parser.add_argument("--done", action="store_true")
list_parser.add_argument("--sort", choices=["priority", "due"])

done_parser = subparsers.add_parser("done")
done_parser.add_argument("identifier")

delete_parser = subparsers.add_parser("delete")
delete_parser.add_argument("identifier")

edit_parser = subparsers.add_parser("edit")
edit_parser.add_argument("identifier")
edit_parser.add_argument("--title")
edit_parser.add_argument("--priority", choices=["low", "normal", "high", "urgent"])
edit_parser.add_argument("--tags", type=lambda s: s.split(","))
edit_parser.add_argument("--due")

search_parser = subparsers.add_parser("search")
search_parser.add_argument("--keyword")
search_parser.add_argument("--tag")

export_parser = subparsers.add_parser("export")
export_parser.add_argument("--format", choices=["csv","json"], default="csv")
export_parser.add_argument("--pending", action="store_true")
export_parser.add_argument("--done", action="store_true")

subparsers.add_parser("undo")
subparsers.add_parser("path")

args = parser.parse_args()

if args.command == "add":
    add_task(args.title, args.priority, args.tags, args.due)
elif args.command == "list":
    show = "all"
    if args.pending: show = "pending"
    if args.done: show = "done"
    list_tasks(show, args.sort)
elif args.command == "done":
    mark_done(args.identifier)
elif args.command == "delete":
    delete_task(args.identifier)
elif args.command == "edit":
    edit_task(args.identifier, args.title, args.priority, args.tags, args.due)
elif args.command == "search":
    search_tasks(args.keyword, args.tag)
elif args.command == "export":
    show = "all"
    if args.pending: show = "pending"
    if args.done: show = "done"
    export_tasks(args.format, show)
elif args.command == "undo":
    undo()
elif args.command == "path":
    print(f"Tasks file path: {TASKS_FILE}")
else:
    parser.print_help()
