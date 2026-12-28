"""AI provider adapters with API keys sourced only from environment variables."""

from __future__ import annotations

import json
import os
from collections.abc import Mapping
from dataclasses import dataclass
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen


@dataclass(frozen=True, slots=True)
class ProviderConfig:
    provider: str
    model: str
    api_key: str


_ENV = {
    "openai": ("OPENAI_API_KEY", "SIKA_OPENAI_MODEL", "gpt-4o-mini"),
    "anthropic": ("ANTHROPIC_API_KEY", "SIKA_ANTHROPIC_MODEL", "claude-3-5-haiku-latest"),
    "gemini": ("GEMINI_API_KEY", "SIKA_GEMINI_MODEL", "gemini-2.0-flash"),
}


def load_provider_config(environ: Mapping[str, str] | None = None) -> ProviderConfig:
    env = os.environ if environ is None else environ
    provider = env.get("SIKA_AI_PROVIDER", "openai").strip().lower()
    if provider not in _ENV:
        raise ValueError(f"Unsupported AI provider: {provider}")
    key_name, model_name, default_model = _ENV[provider]
    api_key = env.get(key_name, "").strip()
    if not api_key:
        raise ValueError(f"Set {key_name} in your user environment to enable AI.")
    model = env.get(model_name, default_model).strip()
    if not model:
        raise ValueError(f"{model_name} cannot be empty.")
    return ProviderConfig(provider, model, api_key)


class AIProviderClient:
    """Small stdlib-only client for OpenAI, Anthropic, and Gemini text responses."""

    def __init__(self, config: ProviderConfig | None = None, timeout: int = 45) -> None:
        self.config = config or load_provider_config()
        self.timeout = timeout

    def complete(self, prompt: str) -> str:
        prompt = prompt.strip()
        if not prompt:
            raise ValueError("Prompt cannot be empty.")
        config = self.config
        if config.provider == "openai":
            url = "https://api.openai.com/v1/chat/completions"
            headers = {"Authorization": f"Bearer {config.api_key}"}
            payload = {
                "model": config.model,
                "messages": [{"role": "user", "content": prompt}],
            }
        elif config.provider == "anthropic":
            url = "https://api.anthropic.com/v1/messages"
            headers = {
                "x-api-key": config.api_key,
                "anthropic-version": "2023-06-01",
            }
            payload = {
                "model": config.model,
                "max_tokens": 1200,
                "messages": [{"role": "user", "content": prompt}],
            }
        else:
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                f"{quote(config.model, safe='')}:generateContent?key={quote(config.api_key, safe='')}"
            )
            headers = {}
            payload = {"contents": [{"parts": [{"text": prompt}]}]}

        request = Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", **headers},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as error:
            detail = error.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError(f"{config.provider} API returned HTTP {error.code}: {detail}") from error
        except (URLError, TimeoutError) as error:
            raise RuntimeError(f"Could not reach {config.provider}: {error}") from error

        try:
            if config.provider == "openai":
                return result["choices"][0]["message"]["content"].strip()
            if config.provider == "anthropic":
                return "\n".join(
                    block["text"] for block in result["content"] if block.get("type") == "text"
                ).strip()
            return result["candidates"][0]["content"]["parts"][0]["text"].strip()
        except (KeyError, IndexError, TypeError, AttributeError) as error:
            raise RuntimeError(f"Unexpected response format from {config.provider}.") from error
