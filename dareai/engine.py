from __future__ import annotations

from typing import Iterable, Optional

from dareai.config import AppConfig
from dareai.logging import LOGGER
from dareai.providers import (
    BaseProvider,
    ClaudeProvider,
    DeepSeekProvider,
    GeminiProvider,
    NemotronProvider,
    OpenAIProvider,
    OpenRouterProvider,
    ProviderError,
)
from dareai.providers.router import route_task


class AIEngine:
    """Central orchestration layer for provider-backed generation."""

    def __init__(self, config: Optional[AppConfig] = None) -> None:
        self.config = config or AppConfig().load()
        self._providers: dict[str, BaseProvider] = {}
        self._register_default_providers()
        LOGGER.debug("Initialized AI engine")

    def register_provider(self, provider: BaseProvider) -> None:
        if not provider.name:
            raise ValueError("Provider name cannot be empty")
        self._providers[provider.name] = provider

    def generate(self, prompt: str, *, provider: Optional[str] = None, model: Optional[str] = None, max_retries: int = 2) -> str:
        provider_name = self._resolve_provider(provider, prompt)
        provider_instance = self._get_provider(provider_name)

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty")
        if max_retries < 0:
            raise ValueError("max_retries must be >= 0")

        last_error: Optional[ProviderError] = None
        LOGGER.info("Generating response for provider=%s model=%s", provider_name, model)
        for attempt in range(max_retries + 1):
            try:
                result = provider_instance.complete(prompt, model=model)
                if isinstance(result, list):
                    return "\n".join(str(item) for item in result)
                return str(result)
            except ProviderError as exc:
                LOGGER.warning("Provider %s failed on attempt %s: %s", provider_name, attempt + 1, exc)
                last_error = exc
                if attempt >= max_retries:
                    break

        if last_error is not None:
            raise last_error
        raise ProviderError("Generation failed")

    def stream(self, prompt: str, *, provider: Optional[str] = None, model: Optional[str] = None) -> Iterable[str]:
        provider_name = self._resolve_provider(provider, prompt)
        provider_instance = self._get_provider(provider_name)

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        result = provider_instance.complete(prompt, model=model, stream=True)
        if isinstance(result, list):
            for item in result:
                yield str(item)
        else:
            yield str(result)

    def _register_default_providers(self) -> None:
        self.register_provider(OpenAIProvider(self.config.get_api_key("openai")))
        self.register_provider(DeepSeekProvider(self.config.get_api_key("deepseek")))
        self.register_provider(NemotronProvider(self.config.get_api_key("nemotron")))
        self.register_provider(ClaudeProvider(self.config.get_api_key("claude")))
        self.register_provider(GeminiProvider(self.config.get_api_key("gemini")))
        self.register_provider(OpenRouterProvider(self.config.get_api_key("openrouter")))

    def _get_provider(self, provider_name: str) -> BaseProvider:
        provider = self._providers.get(provider_name)
        if provider is None:
            raise ProviderError(f"Unsupported provider: {provider_name}")
        return provider

    def _resolve_provider(self, provider: Optional[str], prompt: str) -> str:
        if provider:
            normalized = provider.strip().lower()
            if normalized == "best_available":
                return normalized
            return normalized
        if self.config.get_default_provider() != "openai":
            return self.config.get_default_provider()
        return route_task(prompt)
