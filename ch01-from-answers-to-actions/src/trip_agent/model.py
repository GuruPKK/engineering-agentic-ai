"""Provider-neutral local model adapter.

The application depends on its own interface rather than provider-specific
business logic. Chapter 1 uses Ollama because it exposes a local HTTP API,
structured JSON output, and an OpenAI-compatible endpoint.
"""

from __future__ import annotations

import json
import os
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

T = TypeVar("T", bound=BaseModel)

DEFAULT_MODEL = "qwen3.5:4b"
DEFAULT_BASE_URL = "http://127.0.0.1:11434"


class ModelTransportError(RuntimeError):
    """Raised when the local model server cannot be reached."""


class ModelResponseError(RuntimeError):
    """Raised when the model returns unusable output."""


class LocalModelClient:
    def __init__(
        self,
        *,
        model: str | None = None,
        base_url: str | None = None,
        timeout_seconds: float = 120.0,
    ) -> None:
        self.model = model or os.environ.get("BOOK_MODEL", DEFAULT_MODEL)
        self.base_url = (base_url or os.environ.get("OLLAMA_BASE_URL", DEFAULT_BASE_URL)).rstrip(
            "/"
        )
        self.timeout_seconds = timeout_seconds

    def text(self, *, system: str, user: str) -> str:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
        }
        data = self._post_chat(payload)
        content = self._extract_message_content(data)
        if not content.strip():
            raise ModelResponseError("Model returned an empty text response.")
        return content.strip()

    def structured(self, *, system: str, user: str, schema: type[T]) -> T:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
            "format": schema.model_json_schema(),
        }
        data = self._post_chat(payload)
        content = self._extract_message_content(data)
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as exc:
            raise ModelResponseError(
                "Model returned malformed JSON; cannot treat it as a tool request."
            ) from exc
        try:
            return schema.model_validate(parsed)
        except ValidationError as exc:
            raise ModelResponseError(
                "Model JSON did not match the required decision schema."
            ) from exc

    def _post_chat(self, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{self.base_url}/api/chat"
        try:
            response = httpx.post(url, json=payload, timeout=self.timeout_seconds)
        except httpx.RequestError as exc:
            raise ModelTransportError(
                f"Cannot reach local model server at {self.base_url}. "
                "Start Ollama and ensure the model is pulled."
            ) from exc
        if response.status_code >= 400:
            raise ModelTransportError(
                f"Model server returned HTTP {response.status_code}: {response.text}"
            )
        try:
            return response.json()
        except json.JSONDecodeError as exc:
            raise ModelResponseError("Model server returned non-JSON content.") from exc

    @staticmethod
    def _extract_message_content(data: dict[str, Any]) -> str:
        message = data.get("message")
        if not isinstance(message, dict):
            raise ModelResponseError("Model response missing message content.")
        content = message.get("content")
        if not isinstance(content, str):
            raise ModelResponseError("Model response content was not text.")
        return content
