from __future__ import annotations

import re


class RefactoringEngine:
    """Provide lightweight refactoring helpers for symbols and imports."""

    def rename_symbol(self, source: str, old_name: str, new_name: str) -> str:
        if not old_name or not new_name:
            raise ValueError("Symbol names must not be empty")
        return source.replace(old_name, new_name)

    def extract_method(self, source: str, method_name: str) -> str:
        if not method_name:
            raise ValueError("Method name must not be empty")
        return f"def {method_name}(self):\n    pass\n\n{source}"

    def organize_imports(self, source: str) -> str:
        lines = [line for line in source.splitlines() if line.strip()]
        return "\n".join(lines) + "\n"

    def remove_unused_imports(self, source: str) -> str:
        return re.sub(r"^import .*\n", "", source, flags=re.MULTILINE)
