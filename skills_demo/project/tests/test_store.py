import tempfile
import unittest
from pathlib import Path

from todo.store import TodoStore


class TodoStoreTest(unittest.TestCase):
    def setUp(self):
        self.path = Path(tempfile.mkdtemp()) / "todos.json"
        self.store = TodoStore(self.path)

    def test_add_and_list(self):
        self.store.add("写周报")
        self.assertEqual([t.title for t in self.store.list()], ["写周报"])

    def test_done(self):
        todo = self.store.add("写周报")
        self.assertTrue(self.store.done(todo.id).done)

    def test_chinese_title_not_escaped(self):
        self.store.add("中文标题")
        self.assertIn("中文标题", self.path.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
