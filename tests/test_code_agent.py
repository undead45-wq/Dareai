from __future__ import annotations

import tempfile
from pathlib import Path

import pytest

from dareai.code_agent.context import CodeAgentContext
from dareai.code_agent.diff import DiffSystem
from dareai.code_agent.operations import RepositoryFileOps
from dareai.code_agent.refactor import RefactoringEngine
from dareai.code_agent.repository import RepositoryIndexer
from dareai.code_agent.search import RepositorySearchEngine


def test_repository_indexer_builds_project_context(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    (tmp_path / "tests").mkdir()
    (tmp_path / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
    (tmp_path / "src" / "app.py").write_text(
        "def greet(name):\n    return f'hello {name}'\n\nclass Demo:\n    pass\n",
        encoding="utf-8",
    )
    (tmp_path / "tests" / "test_app.py").write_text(
        "from src.app import greet\n\n\ndef test_greet():\n    assert greet('world') == 'hello world'\n",
        encoding="utf-8",
    )

    indexer = RepositoryIndexer(root=tmp_path)
    index = indexer.index_project()

    assert index.language_counts["python"] >= 2
    assert "pip" in index.package_managers
    assert "src.app" in index.dependency_graph
    assert index.summary["file_count"] >= 3


def test_file_operations_support_batch_edit_and_rename(tmp_path: Path) -> None:
    file_path = tmp_path / "notes.txt"
    file_path.write_text("alpha\n", encoding="utf-8")

    ops = RepositoryFileOps(root=tmp_path)
    ops.create_file("hello.txt", "hello", confirm=True)
    ops.batch_edit([{"path": "notes.txt", "old": "alpha", "new": "beta"}], confirm=True)
    ops.rename_file("notes.txt", "notes-renamed.txt", confirm=True)

    assert (tmp_path / "hello.txt").exists()
    assert (tmp_path / "notes-renamed.txt").read_text(encoding="utf-8") == "beta\n"


def test_search_engine_supports_text_symbol_and_regex_search(tmp_path: Path) -> None:
    (tmp_path / "module.py").write_text(
        "def build_user(name):\n    return {'name': name}\n\nclass User:\n    pass\n",
        encoding="utf-8",
    )

    indexer = RepositoryIndexer(root=tmp_path)
    index = indexer.index_project()
    search = RepositorySearchEngine(index=index)

    text_matches = search.search_text("build_user")
    symbol_matches = search.search_symbol("User")
    regex_matches = search.search_regex(r"def\s+build_user")

    assert text_matches[0].path.endswith("module.py")
    assert symbol_matches[0].name == "User"
    assert regex_matches[0].path.endswith("module.py")


def test_diff_and_context_engine_produce_summaries(tmp_path: Path) -> None:
    before = "print('old')\n"
    after = "print('new')\n"
    diff = DiffSystem().preview_diff(before, after)
    assert "-print('old')" in diff
    assert "+print('new')" in diff

    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "main.py").write_text("def main():\n    return 1\n", encoding="utf-8")
    indexer = RepositoryIndexer(root=tmp_path)
    context = CodeAgentContext(indexer=indexer)
    summary = context.build_context_summary()

    assert "src" in summary
    assert "main.py" in summary

    refactor = RefactoringEngine()
    renamed = refactor.rename_symbol("def main():", "main", "entry")
    assert "entry" in renamed


def test_repository_indexer_refreshes_when_files_change(tmp_path: Path) -> None:
    src_dir = tmp_path / "src"
    src_dir.mkdir()
    (src_dir / "app.py").write_text("def greet():\n    return 'hi'\n", encoding="utf-8")

    indexer = RepositoryIndexer(root=tmp_path)
    index = indexer.index_project()
    assert index.summary["file_count"] == 1

    (src_dir / "app.py").write_text("def greet():\n    return 'bye'\n", encoding="utf-8")
    refreshed = indexer.refresh()

    assert refreshed.summary["file_count"] == 1


def test_operations_reject_path_traversal(tmp_path: Path) -> None:
    ops = RepositoryFileOps(root=tmp_path)

    with pytest.raises(ValueError):
        ops.read_file("../secret.txt")
