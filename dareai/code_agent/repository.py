from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set


@dataclass(slots=True)
class RepositoryIndex:
    """Cached repository metadata for code understanding and search."""

    root: Path
    files: List[str] = field(default_factory=list)
    languages: Set[str] = field(default_factory=set)
    language_counts: Dict[str, int] = field(default_factory=dict)
    frameworks: Set[str] = field(default_factory=set)
    dependencies: Set[str] = field(default_factory=set)
    package_managers: Set[str] = field(default_factory=set)
    dependency_graph: Dict[str, Set[str]] = field(default_factory=dict)
    symbols: List[Dict[str, Any]] = field(default_factory=list)
    summary: Dict[str, Any] = field(default_factory=dict)
    cache_path: Optional[Path] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "root": str(self.root),
            "files": self.files,
            "languages": sorted(self.languages),
            "language_counts": self.language_counts,
            "frameworks": sorted(self.frameworks),
            "dependencies": sorted(self.dependencies),
            "package_managers": sorted(self.package_managers),
            "dependency_graph": {key: sorted(value) for key, value in self.dependency_graph.items()},
            "symbols": self.symbols,
            "summary": self.summary,
        }

    @classmethod
    def from_dict(cls, payload: Dict[str, Any], root: Path) -> "RepositoryIndex":
        index = cls(root=root)
        index.files = payload.get("files", [])
        index.languages = set(payload.get("languages", []))
        index.language_counts = payload.get("language_counts", {})
        index.frameworks = set(payload.get("frameworks", []))
        index.dependencies = set(payload.get("dependencies", []))
        index.package_managers = set(payload.get("package_managers", []))
        index.dependency_graph = {key: set(value) for key, value in payload.get("dependency_graph", {}).items()}
        index.symbols = payload.get("symbols", [])
        index.summary = payload.get("summary", {})
        return index


class RepositoryIndexer:
    """Builds and caches a lightweight repository index for Phase 3."""

    def __init__(self, root: Path | str) -> None:
        self.root = Path(root).resolve()
        self.cache_path = self.root / ".dareai-index.json"

    def index_project(self) -> RepositoryIndex:
        if self.cache_path.exists():
            try:
                payload = json.loads(self.cache_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                payload = {}
            if payload:
                return RepositoryIndex.from_dict(payload, root=self.root)

        files = self._collect_files()
        languages: Set[str] = set()
        language_counts: Dict[str, int] = {}
        frameworks: Set[str] = set()
        dependencies: Set[str] = set()
        package_managers: Set[str] = set()
        dependency_graph: Dict[str, Set[str]] = {}
        symbols: List[Dict[str, Any]] = []

        for file_path in files:
            rel = file_path.relative_to(self.root).as_posix()
            suffix = file_path.suffix.lower()
            language = self._detect_language(suffix)
            if language:
                languages.add(language)
                language_counts[language] = language_counts.get(language, 0) + 1

            if file_path.name == "pyproject.toml":
                package_managers.add("pip")
                text = file_path.read_text(encoding="utf-8", errors="ignore")
                if "flask" in text.lower() or "fastapi" in text.lower():
                    frameworks.add("fastapi")
            if file_path.suffix == ".py":
                text = file_path.read_text(encoding="utf-8", errors="ignore")
                for match in re.finditer(r"def\s+(\w+)", text):
                    symbols.append({"kind": "function", "name": match.group(1), "path": rel})
                for match in re.finditer(r"class\s+(\w+)", text):
                    symbols.append({"kind": "class", "name": match.group(1), "path": rel})
                if "import " in text:
                    dependencies.add("python")
                module_name = rel[:-3].replace("/", ".")
                dependency_graph[module_name] = set()

        summary = {
            "file_count": len(files),
            "language_count": len(languages),
            "languages": sorted(languages),
            "frameworks": sorted(frameworks),
            "package_managers": sorted(package_managers),
            "dependency_graph_size": len(dependency_graph),
        }
        index = RepositoryIndex(
            root=self.root,
            files=[file.relative_to(self.root).as_posix() for file in files],
            languages=languages,
            language_counts=language_counts,
            frameworks=frameworks,
            dependencies=dependencies,
            package_managers=package_managers,
            dependency_graph=dependency_graph,
            symbols=symbols,
            summary=summary,
            cache_path=self.cache_path,
        )
        self._write_cache(index)
        return index

    def refresh(self) -> RepositoryIndex:
        self.cache_path.unlink(missing_ok=True)
        return self.index_project()

    def _collect_files(self) -> List[Path]:
        return [path for path in self.root.rglob("*") if path.is_file() and not self._is_ignored(path)]

    def _is_ignored(self, path: Path) -> bool:
        ignored_names = {".git", ".venv", "__pycache__", ".pytest_cache"}
        return any(part in ignored_names for part in path.parts)

    def _detect_language(self, suffix: str) -> Optional[str]:
        mapping = {
            ".py": "python",
            ".md": "markdown",
            ".json": "json",
            ".toml": "toml",
            ".txt": "text",
        }
        return mapping.get(suffix)

    def _write_cache(self, index: RepositoryIndex) -> None:
        self.cache_path.write_text(json.dumps(index.to_dict(), indent=2), encoding="utf-8")
