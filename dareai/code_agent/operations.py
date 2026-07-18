from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List


class RepositoryFileOps:
    """Perform safe repository file operations with confirmation gating."""

    def __init__(self, root: Path | str) -> None:
        self.root = Path(root).resolve()

    def read_file(self, relative_path: str) -> str:
        path = self._validated_path(relative_path)
        return path.read_text(encoding="utf-8")

    def create_file(self, relative_path: str, content: str, confirm: bool = False) -> Path:
        if not confirm:
            raise PermissionError("Confirmation required before creating files")
        path = self._validated_path(relative_path, allow_new=True)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return path

    def edit_file(self, relative_path: str, content: str, confirm: bool = False) -> Path:
        if not confirm:
            raise PermissionError("Confirmation required before editing files")
        path = self._validated_path(relative_path)
        path.write_text(content, encoding="utf-8")
        return path

    def batch_edit(self, changes: List[Dict[str, Any]], confirm: bool = False) -> List[Path]:
        if not confirm:
            raise PermissionError("Confirmation required before batch editing")
        updated: List[Path] = []
        for change in changes:
            path = self._validated_path(change["path"])
            text = path.read_text(encoding="utf-8")
            new_text = text.replace(change["old"], change["new"])
            path.write_text(new_text, encoding="utf-8")
            updated.append(path)
        return updated

    def rename_file(self, old_path: str, new_path: str, confirm: bool = False) -> Path:
        if not confirm:
            raise PermissionError("Confirmation required before renaming files")
        source = self._validated_path(old_path)
        destination = self._validated_path(new_path, allow_new=True)
        source.rename(destination)
        return destination

    def move_file(self, old_path: str, new_path: str, confirm: bool = False) -> Path:
        return self.rename_file(old_path, new_path, confirm=confirm)

    def delete_file(self, relative_path: str, confirm: bool = False) -> None:
        if not confirm:
            raise PermissionError("Confirmation required before deleting files")
        path = self._validated_path(relative_path)
        path.unlink(missing_ok=True)

    def mkdir(self, relative_path: str, confirm: bool = False) -> Path:
        if not confirm:
            raise PermissionError("Confirmation required before creating directories")
        path = self._validated_path(relative_path, allow_new=True)
        path.mkdir(parents=True, exist_ok=True)
        return path

    def _validated_path(self, relative_path: str, allow_new: bool = False) -> Path:
        if not relative_path or relative_path in {".", ".."}:
            raise ValueError("Invalid path")
        path = (self.root / relative_path).resolve()
        try:
            path.relative_to(self.root)
        except ValueError as exc:
            raise ValueError("Path traversal is not allowed") from exc
        if not allow_new and not path.exists():
            raise FileNotFoundError(relative_path)
        return path
