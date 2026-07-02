"""OpenAI-backed JSON client with graceful error handling."""

from __future__ import annotations

import json
from typing import Any

from src.config import Settings
from src.schemas import AgentError, LLMCallResult


class OpenAILLMClient:
    """Small wrapper around the official OpenAI Python SDK."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client: Any | None = None
        self._init_error: str | None = None

        if not settings.openai_api_key:
            self._init_error = "OPENAI_API_KEY is not set."
            return

        try:
            from openai import OpenAI

            self._client = OpenAI(api_key=settings.openai_api_key)
        except Exception as exc:  # pragma: no cover - depends on local install
            self._init_error = f"Unable to initialize OpenAI SDK: {exc}"

    def complete_json(
        self,
        *,
        agent: str,
        system_prompt: str,
        user_prompt: str,
        source_file: str | None = None,
    ) -> LLMCallResult:
        """Call OpenAI for JSON and retry once with a repair instruction."""
        if self._client is None:
            return LLMCallResult(
                ok=False,
                error=AgentError(
                    agent=agent,
                    source_file=source_file,
                    message=self._init_error or "OpenAI client is unavailable.",
                ),
            )

        first = self._call(agent, system_prompt, user_prompt, source_file)
        if not first.ok and first.raw_response:
            repair_prompt = (
                "The previous response was not valid JSON. Return only corrected, "
                "parseable JSON with the same schema. Do not include markdown.\n\n"
                f"Previous response:\n{first.raw_response}"
            )
            return self._call(agent, system_prompt, repair_prompt, source_file)
        return first

    def _call(
        self,
        agent: str,
        system_prompt: str,
        user_prompt: str,
        source_file: str | None,
    ) -> LLMCallResult:
        try:
            response = self._client.chat.completions.create(
                model=self._settings.openai_model,
                temperature=self._settings.llm_temperature,
                response_format={"type": "json_object"},
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            content = response.choices[0].message.content or ""
        except Exception as exc:  # pragma: no cover - depends on live API
            return LLMCallResult(
                ok=False,
                error=AgentError(
                    agent=agent,
                    source_file=source_file,
                    message=f"LLM call failed: {exc}",
                ),
            )

        try:
            data = json.loads(content)
        except json.JSONDecodeError as exc:
            return LLMCallResult(
                ok=False,
                raw_response=content,
                error=AgentError(
                    agent=agent,
                    source_file=source_file,
                    message=f"JSON parsing failed: {exc}",
                    raw_response=content,
                ),
            )

        return LLMCallResult(ok=True, data=data, raw_response=content)
