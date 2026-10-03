"""识别仓库的语言、配置文件、入口和测试目录，输出 JSON。只依赖 Python 标准库。"""

import json
import sys
from collections import Counter
from pathlib import Path

LANGUAGES = {".py": "Python", ".js": "JavaScript", ".ts": "TypeScript", ".go": "Go", ".java": "Java", ".rs": "Rust"}
CONFIG_FILES = {"pyproject.toml", "requirements.txt", "setup.py", "package.json", "go.mod", "Cargo.toml", "Dockerfile"}
ENTRY_NAMES = {"main.py", "app.py", "__main__.py", "manage.py", "cli.py", "index.js", "main.go"}
IGNORED_DIRS = {".git", "__pycache__", "node_modules", ".venv"}


def detect(root: Path) -> dict:
    files = [p for p in root.rglob("*") if p.is_file() and not IGNORED_DIRS & set(p.parts)]
    relative = [p.relative_to(root).as_posix() for p in files]
    languages = Counter(LANGUAGES[p.suffix] for p in files if p.suffix in LANGUAGES)
    return {
        "root": str(root),
        "file_count": len(files),
        "languages": dict(languages.most_common()),
        "config_files": sorted(r for r, p in zip(relative, files) if p.name in CONFIG_FILES),
        "entry_candidates": sorted(r for r, p in zip(relative, files) if p.name in ENTRY_NAMES),
        "test_files": sorted(r for r in relative if r.startswith("tests/") or "/test_" in f"/{r}"),
        "docs": sorted(r for r in relative if r.lower().endswith(".md")),
    }


if __name__ == "__main__":
    target = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
    print(json.dumps(detect(target), ensure_ascii=False, indent=2))
