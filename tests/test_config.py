import json
import tempfile
from pathlib import Path

import pytest

from dareai.config import AppConfig


def test_config_persists_api_keys_and_defaults():
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.json"
        config = AppConfig(path=config_path)

        config.set_default_provider("deepseek")
        config.set_api_key("openai", "abc123")
        config.save()

        reloaded = AppConfig(path=config_path)
        reloaded.load()

        assert reloaded.get_default_provider() == "deepseek"
        assert reloaded.get_api_key("openai") == "abc123"


def test_config_creates_json_file_when_missing():
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.json"
        config = AppConfig(path=config_path)
        config.save()

        assert config_path.exists()
        payload = json.loads(config_path.read_text())
        assert payload["default_provider"] == "openai"


def test_config_rejects_unknown_provider_name():
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = Path(tmpdir) / "config.json"
        config = AppConfig(path=config_path)

        with pytest.raises(ValueError):
            config.set_default_provider("not-a-real-provider")
