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


# ===== Task Class =====
class Task:
    def __init__(self, title, priority="normal", tags=None, due=None, done=False, task_id=None, created_at=None):
        self.id = task_id or str(uuid.uuid4())
        self.title = title
        self.priority = priority
        self.tags = tags or []
        self.due = due
        self.done = done
        self.created_at = created_at or str(datetime.now())

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "priority": self.priority,
            "tags": self.tags,
            "done": self.done,
            "created_at": self.created_at,
            "due": self.due,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            title=data["title"],
            priority=data.get("priority", "normal"),
            tags=data.get("tags", []),
            due=data.get("due"),
            done=data.get("done", False),
            task_id=data.get("id"),
            created_at=data.get("created_at"),
        )


# ===== Todo Manager =====
class TodoManager:
    def __init__(self, tasks_file=TASKS_FILE, undo_file=UNDO_FILE):
        self.tasks_file = tasks_file
        self.undo_file = undo_file
        self.tasks = self.load_tasks()

    def load_tasks(self):
        if not self.tasks_file.exists() or self.tasks_file.read_text().strip() == "":
            return []
        return [Task.from_dict(t) for t in json.loads(self.tasks_file.read_text())]

    def save_tasks(self):
        self.tasks_file.write_text(json.dumps([t.to_dict() for t in self.tasks], indent=2))

    def save_undo(self):
        self.undo_file.write_text(json.dumps([t.to_dict() for t in self.tasks], indent=2))

    def undo(self):
        if self.undo_file.exists():
            shutil.copy(self.undo_file, self.tasks_file)
            self.tasks = self.load_tasks()
            print(colored("Undo successful.", "yellow"))
        else:
            print(colored("No action to undo.", "red"))

    def add_task(self, title, priority="normal", tags=None, due=None):
        for t in self.tasks:
            if not t.done and t.title.strip().lower() == title.strip().lower():
                print(colored(f"Task '{title}' already exists and is not done yet.", "red"))
                return
        self.save_undo()
        task = Task(title, priority, tags, due)
        self.tasks.append(task)
        self.save_tasks()
        print(colored(f"Task added: {title}", "green"))

    def list_tasks(self, show="all", sort_by=None):
        tasks = self.tasks
        if show == "pending":
            tasks = [t for t in tasks if not t.done]
        elif show == "done":
            tasks = [t for t in tasks if t.done]

        if sort_by == "priority":
            priority_order = {"urgent": 0, "high": 1, "normal": 2, "low": 3}
            tasks.sort(key=lambda x: priority_order.get(x.priority, 2))
        elif sort_by == "due":
            tasks.sort(key=lambda x: x.due or "9999-12-31")

        for t in tasks:
            status = colored("✔", "green") if t.done else colored("✖", "red")
            title = t.title
            if t.priority == "urgent":
                title = colored(title, "red")
            elif t.priority == "high":
                title = colored(title, "yellow")
            elif t.priority == "low":
                title = colored(title, "blue")
            due_str = f" (Due: {t.due})" if t.due else ""
            tags_str = f" [Tags: {', '.join(t.tags)}]" if t.tags else ""
            print(f"{t.id} {status} {title}{due_str}{tags_str}")

    def find_task(self, identifier):
        for t in self.tasks:
            if t.id == identifier or t.title == identifier:
                return t
        return None

    def mark_done(self, identifier):
        task = self.find_task(identifier)
        if task:
            self.save_undo()
            task.done = True
            self.save_tasks()
            print(colored(f"Task marked as done: {task.title}", "green"))
        else:
            print(colored("Task not found.", "red"))

    def delete_task(self, identifier):
        task = self.find_task(identifier)
        if task:
            self.save_undo()
            self.tasks.remove(task)
            self.save_tasks()
            print(colored(f"Task deleted: {task.title}", "green"))
        else:
            print(colored("Task not found.", "red"))

    def edit_task(self, identifier, title=None, priority=None, tags=None, due=None):
        task = self.find_task(identifier)
        if task:
            self.save_undo()
            if title: task.title = title
            if priority: task.priority = priority
            if tags is not None: task.tags = tags
            if due: task.due = due
            self.save_tasks()
            print(colored(f"Task updated: {task.title}", "green"))
        else:
            print(colored("Task not found.", "red"))

    def search_tasks(self, keyword=None, tag=None):
        results = self.tasks
        if keyword:
            results = [t for t in results if keyword.lower() in t.title.lower()]
        if tag:
            results = [t for t in results if tag in t.tags]
        if not results:
            print(colored("No matching tasks found.", "red"))
        else:
            for t in results:
                status = colored("✔", "green") if t.done else colored("✖", "red")
                print(f"{t.id} {status} {t.title} [Tags: {', '.join(t.tags)}]")

    def export_tasks(self, format="csv", show="all"):
        tasks = self.tasks
        if show == "pending":
            tasks = [t for t in tasks if not t.done]
        elif show == "done":
            tasks = [t for t in tasks if t.done]

        out_file = BASE_DIR / f"todo_export.{format}"
        if format == "json":
            out_file.write_text(json.dumps([t.to_dict() for t in tasks], indent=2))
        else:
            with open(out_file, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["id", "title", "priority", "tags", "done", "due"])
                writer.writeheader()
                for t in tasks:
                    writer.writerow({
                        "id": t.id,
                        "title": t.title,
                        "priority": t.priority,
                        "tags": ",".join(t.tags),
                        "done": t.done,
                        "due": t.due or ""
                    })
        print(colored(f"Tasks exported to {out_file}", "green"))


# ===== CLI Class =====
class TodoCLI:
    def __init__(self):
        self.manager = TodoManager()
        self.parser = argparse.ArgumentParser(description="CLI To-Do App")
        self.subparsers = self.parser.add_subparsers(dest="command")
        self.setup_parsers()

    def setup_parsers(self):
        # Add
        add_parser = self.subparsers.add_parser("add")
        add_parser.add_argument("title")
        add_parser.add_argument("--priority", choices=["low", "normal", "high", "urgent"], default="normal")
        add_parser.add_argument("--tags", type=lambda s: s.split(","), default=[])
        add_parser.add_argument("--due", type=str, default=None)

        # List
        list_parser = self.subparsers.add_parser("list")
        list_parser.add_argument("--pending", action="store_true")
        list_parser.add_argument("--done", action="store_true")
        list_parser.add_argument("--sort", choices=["priority", "due"])

        # Done
        done_parser = self.subparsers.add_parser("done")
        done_parser.add_argument("identifier")

        # Delete
        delete_parser = self.subparsers.add_parser("delete")
        delete_parser.add_argument("identifier")

        # Edit
        edit_parser = self.subparsers.add_parser("edit")
        edit_parser.add_argument("identifier")
        edit_parser.add_argument("--title")
        edit_parser.add_argument("--priority", choices=["low", "normal", "high", "urgent"])
        edit_parser.add_argument("--tags", type=lambda s: s.split(","))
        edit_parser.add_argument("--due")

        # Search
        search_parser = self.subparsers.add_parser("search")
        search_parser.add_argument("--keyword")
        search_parser.add_argument("--tag")

        # Export
        export_parser = self.subparsers.add_parser("export")
        export_parser.add_argument("--format", choices=["csv", "json"], default="csv")
        export_parser.add_argument("--pending", action="store_true")
        export_parser.add_argument("--done", action="store_true")

        # Undo
        self.subparsers.add_parser("undo")

    def run(self):
        args = self.parser.parse_args()
        if not vars(args):
            self.parser.print_help()
            return

        if args.command == "add":
            self.manager.add_task(args.title, args.priority, args.tags, args.due)
        elif args.command == "list":
            show = "all"
            if args.pending:
                show = "pending"
            elif args.done:
                show = "done"
            self.manager.list_tasks(show, args.sort)
        elif args.command == "done":
            self.manager.mark_done(args.identifier)
        elif args.command == "delete":
            self.manager.delete_task(args.identifier)
        elif args.command == "edit":
            self.manager.edit_task(args.identifier, args.title, args.priority, args.tags, args.due)
        elif args.command == "search":
            self.manager.search_tasks(args.keyword, args.tag)
        elif args.command == "export":
            show = "all"
            if args.pending:
                show = "pending"
            elif args.done:
                show = "done"
            self.manager.export_tasks(args.format, show)
        elif args.command == "undo":
            self.manager.undo()
        else:
            self.parser.print_help()


if __name__ == "__main__":
    TodoCLI().run()
