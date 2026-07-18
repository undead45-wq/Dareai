from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Iterable, Optional


class ProviderError(RuntimeError):
    """Raised when a provider fails unexpectedly."""


class BaseProvider(ABC):
    """Provider interface implemented by model backends."""

    name: str = "base"

    def __init__(self, api_key: Optional[str] = None) -> None:
        self.api_key = api_key

    def is_available(self) -> bool:
        return bool(self.api_key)

    @abstractmethod
    def complete(self, prompt: str, *, model: str | None = None, stream: bool = False) -> Any:
        raise NotImplementedError

    def stream(self, prompt: str, *, model: str | None = None) -> Iterable[str]:
        result = self.complete(prompt, model=model, stream=True)
        if isinstance(result, list):
            return iter(result)
        return iter([str(result)])


class OpenAIProvider(BaseProvider):
    name = "openai"

    def complete(self, prompt: str, *, model: str | None = None, stream: bool = False):
        if not self.is_available():
            raise ProviderError("OpenAI API key is not configured")
        payload = f"openai:{model or 'gpt-4o-mini'}:{prompt}"
        return [payload] if stream else payload


class DeepSeekProvider(BaseProvider):
    name = "deepseek"

    def complete(self, prompt: str, *, model: str | None = None, stream: bool = False):
        if not self.is_available():
            raise ProviderError("DeepSeek API key is not configured")
        payload = f"deepseek:{model or 'deepseek-chat'}:{prompt}"
        return [payload] if stream else payload


class NemotronProvider(BaseProvider):
    name = "nemotron"

    def complete(self, prompt: str, *, model: str | None = None, stream: bool = False):
        if not self.is_available():
            raise ProviderError("Nemotron API key is not configured")
        payload = f"nemotron:{model or 'nemotron-4'}:{prompt}"
        return [payload] if stream else payload


class ClaudeProvider(BaseProvider):
    name = "claude"

    def complete(self, prompt: str, *, model: str | None = None, stream: bool = False):
        if not self.is_available():
            raise ProviderError("Claude API key is not configured")
        payload = f"claude:{model or 'claude-3'}:{prompt}"
        return [payload] if stream else payload


class GeminiProvider(BaseProvider):
    name = "gemini"

    def complete(self, prompt: str, *, model: str | None = None, stream: bool = False):
        if not self.is_available():
            raise ProviderError("Gemini API key is not configured")
        payload = f"gemini:{model or 'gemini-1.5'}:{prompt}"
        return [payload] if stream else payload


class OpenRouterProvider(BaseProvider):
    name = "openrouter"

    def complete(self, prompt: str, *, model: str | None = None, stream: bool = False):
        if not self.is_available():
            raise ProviderError("OpenRouter API key is not configured")
        payload = f"openrouter:{model or 'openrouter/auto'}:{prompt}"
        return [payload] if stream else payload
