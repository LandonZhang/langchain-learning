import json
from dataclasses import asdict, dataclass
from pathlib import Path

DEFAULT_PATH = Path.home() / ".config" / "todo" / "todos.json"


@dataclass
class Todo:
    id: int
    title: str
    done: bool = False


class TodoStore:
    """把待办事项读写到本地 JSON 文件。"""

    def __init__(self, path: Path = DEFAULT_PATH):
        self.path = path

    def _load(self) -> list[Todo]:
        if not self.path.exists():
            return []
        return [Todo(**item) for item in json.loads(self.path.read_text(encoding="utf-8"))]

    def _save(self, todos: list[Todo]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps([asdict(t) for t in todos], ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def add(self, title: str) -> Todo:
        todos = self._load()
        todo = Todo(id=len(todos) + 1, title=title)
        self._save([*todos, todo])
        return todo

    def list(self) -> list[Todo]:
        return self._load()

    def done(self, todo_id: int) -> Todo:
        todos = self._load()
        for todo in todos:
            if todo.id == todo_id:
                todo.done = True
                self._save(todos)
                return todo
        raise KeyError(f"任务 {todo_id} 不存在")
