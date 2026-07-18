from __future__ import annotations

import base64
import json
import os
from pathlib import Path
from typing import Any, Dict, Optional


class AppConfig:
    """JSON-backed, environment-aware configuration for DareCode AI."""

    _ALLOWED_PROVIDERS = {"openai", "claude", "gemini", "deepseek", "nemotron", "openrouter"}

    def __init__(self, path: Optional[Path | str] = None) -> None:
        default_path = Path(os.getenv("DAREAI_CONFIG_PATH", "~/.dareai/config.json")).expanduser()
        self.path = Path(path) if path is not None else default_path
        self.data: Dict[str, Any] = {
            "default_provider": "openai",
            "api_keys": {},
            "theme": "dark",
        }

    def load(self) -> "AppConfig":
        if self.path.exists():
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            self.data = payload
        return self

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2, sort_keys=True), encoding="utf-8")

    def set_default_provider(self, provider: str) -> None:
        normalized = provider.strip().lower()
        if normalized not in self._ALLOWED_PROVIDERS and normalized != "best_available":
            raise ValueError(f"Unsupported provider: {provider}")
        self.data["default_provider"] = normalized

    def get_default_provider(self) -> str:
        return str(self.data.get("default_provider", "openai"))

    def set_api_key(self, provider: str, api_key: str) -> None:
        normalized = provider.strip().lower()
        if normalized not in self._ALLOWED_PROVIDERS:
            raise ValueError(f"Unsupported provider: {provider}")
        self.data.setdefault("api_keys", {})[normalized] = self._encode_secret(api_key)

    def get_api_key(self, provider: str) -> Optional[str]:
        normalized = provider.strip().lower()
        env_key = os.getenv(f"DAREAI_API_KEY_{normalized.upper()}")
        if env_key:
            return env_key

        stored = self.data.get("api_keys", {}).get(normalized)
        if stored:
            return self._decode_secret(stored)
        return None

    def masked_api_key(self, provider: str) -> str:
        value = self.get_api_key(provider)
        if not value:
            return "***"
        if len(value) <= 6:
            return "***"
        if value.startswith("sk-"):
            return f"sk-***{value[-3:]}"
        return "***"

    def clear_api_key(self, provider: str) -> None:
        normalized = provider.strip().lower()
        self.data.setdefault("api_keys", {}).pop(normalized, None)

    def _encode_secret(self, value: str) -> str:
        token = base64.b64encode(value.encode("utf-8")).decode("ascii")
        return f"obf:{token}"

    def _decode_secret(self, value: str) -> str:
        if value.startswith("obf:"):
            return base64.b64decode(value[4:].encode("ascii")).decode("utf-8")
        return value
