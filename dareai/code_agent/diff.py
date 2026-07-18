from __future__ import annotations

import difflib


class DiffSystem:
    """Generate simple Git-style diffs for previews and change summaries."""

    def preview_diff(self, before: str, after: str) -> str:
        if before == after:
            return "No changes"
        return "\n".join(
            difflib.unified_diff(
                before.splitlines(),
                after.splitlines(),
                fromfile="before",
                tofile="after",
                lineterm="",
            )
        )

    def summarize_changes(self, before: str, after: str) -> str:
        before_lines = len(before.splitlines())
        after_lines = len(after.splitlines())
        return f"{before_lines} -> {after_lines} lines"
