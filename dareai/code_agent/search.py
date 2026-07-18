from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List

from dareai.code_agent.repository import RepositoryIndex


@dataclass(slots=True)
class SearchMatch:
    """A single repository search hit."""

    path: str
    line: int
    text: str
    kind: str
    name: str | None = None


class RepositorySearchEngine:
    """Search repository files by text, symbols, regex, or fuzzy patterns."""

    def __init__(self, index: RepositoryIndex) -> None:
        self.index = index

    def search_text(self, query: str) -> List[SearchMatch]:
        if not query.strip():
            return []
        matches: List[SearchMatch] = []
        for file_path in self.index.files:
            full_path = Path(self.index.root, file_path)
            text = full_path.read_text(encoding="utf-8", errors="ignore")
            for line_number, line in enumerate(text.splitlines(), start=1):
                if query in line:
                    matches.append(SearchMatch(path=file_path, line=line_number, text=line.strip(), kind="text"))
        return matches

    def search_symbol(self, symbol: str) -> List[SearchMatch]:
        return [
            SearchMatch(path=item["path"], line=1, text=item["name"], kind=item["kind"], name=item["name"])
            for item in self.index.symbols
            if item["name"] == symbol
        ]

    def search_regex(self, pattern: str) -> List[SearchMatch]:
        compiled = re.compile(pattern)
        matches: List[SearchMatch] = []
        for file_path in self.index.files:
            full_path = Path(self.index.root, file_path)
            text = full_path.read_text(encoding="utf-8", errors="ignore")
            for line_number, line in enumerate(text.splitlines(), start=1):
                if compiled.search(line):
                    matches.append(SearchMatch(path=file_path, line=line_number, text=line, kind="regex"))
        return matches

    def search_fuzzy(self, query: str) -> List[SearchMatch]:
        return [match for match in self.search_text(query) if query.lower() in match.text.lower()]
