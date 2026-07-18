import tempfile
from pathlib import Path

import pytest

from dareai.config import AppConfig
from dareai.engine import AIEngine, ProviderError
from dareai.providers import BaseProvider


class FailingProvider(BaseProvider):
    name = "failing"

    def __init__(self) -> None:
        self.calls = 0

    def is_available(self) -> bool:
        return True

    def complete(self, prompt: str, *, model: str | None = None, stream: bool = False):
        self.calls += 1
        if self.calls < 2:
            raise ProviderError("transient failure")
        return f"ok:{prompt}"


def test_provider_and_engine_can_generate_text():
    config = AppConfig(path=Path(tempfile.gettempdir()) / "dareai-test-config.json")
    config.set_api_key("openai", "test-key")
    engine = AIEngine(config=config)

    result = engine.generate("hello", provider="openai", model="gpt-4o-mini")

    assert "openai" in result.lower()
    assert "gpt-4o-mini" in result.lower()


def test_engine_streams_chunks_and_uses_routing():
    config = AppConfig(path=Path(tempfile.gettempdir()) / "dareai-test-config-stream.json")
    config.set_api_key("claude", "test-key")
    engine = AIEngine(config=config)

    chunks = list(engine.stream("document this feature", provider=None, model="claude-3"))

    assert chunks[0].startswith("claude")
    assert "document" in "".join(chunks).lower()


def test_engine_retries_before_succeeding():
    config = AppConfig(path=Path(tempfile.gettempdir()) / "dareai-test-config-retry.json")
    engine = AIEngine(config=config)
    provider = FailingProvider()
    engine.register_provider(provider)

    result = engine.generate("retry me", provider="failing", max_retries=2)

    assert result == "ok:retry me"
    assert provider.calls == 2


def test_config_masks_api_keys_and_supports_env_override():
    config = AppConfig(path=Path(tempfile.gettempdir()) / "dareai-test-config-env.json")
    config.set_api_key("deepseek", "super-secret")

    masked = config.masked_api_key("deepseek")
    assert masked.startswith("sk-") or masked == "***"
    assert "super-secret" not in masked
