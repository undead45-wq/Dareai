from __future__ import annotations

from typing import Optional

from dareai.code_agent.repository import RepositoryIndexer


class CodeAgentContext:
    """Build a lightweight context summary for the code agent."""

    def __init__(self, indexer: Optional[RepositoryIndexer] = None) -> None:
        self.indexer = indexer

    def build_context_summary(self) -> str:
        if self.indexer is None:
            return "No repository context available"
        index = self.indexer.index_project()
        return f"Repository: {index.root.name}\nFiles: {index.summary['file_count']}\nLanguages: {', '.join(index.summary['languages'])}\nFrameworks: {', '.join(index.summary['frameworks']) or 'none'}\nMain files: {', '.join(index.files[:3])}"
