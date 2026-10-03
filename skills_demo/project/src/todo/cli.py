import argparse
from pathlib import Path

from .store import DEFAULT_PATH, TodoStore


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="todo")
    parser.add_argument("--file", type=Path, default=DEFAULT_PATH, help="数据文件位置")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("add").add_argument("title")
    commands.add_parser("list")
    commands.add_parser("done").add_argument("id", type=int)
    args = parser.parse_args(argv)

    store = TodoStore(args.file)
    if args.command == "add":
        todo = store.add(args.title)
        print(f"已添加 #{todo.id} {todo.title}")
    elif args.command == "list":
        for todo in store.list():
            print(f"[{'x' if todo.done else ' '}] #{todo.id} {todo.title}")
    elif args.command == "done":
        todo = store.done(args.id)
        print(f"已完成 #{todo.id} {todo.title}")


if __name__ == "__main__":
    main()
