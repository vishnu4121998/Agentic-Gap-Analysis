"""Engineering solution extraction agent."""

from __future__ import annotations

from pydantic import ValidationError

from src.llm_client import OpenAILLMClient
from src.prompts.solution_prompt import SYSTEM_PROMPT, build_user_prompt
from src.schemas import AgentError, ExtractionResult, Solution, Transcript


class SolutionExtractionAgent:
    """Extract engineering decisions from engineering transcripts."""

    def __init__(self, llm_client: OpenAILLMClient, fallback_enabled: bool) -> None:
        self._llm_client = llm_client
        self._fallback_enabled = fallback_enabled

    def run(self, transcripts: list[Transcript]) -> ExtractionResult:
        """Extract solutions from each transcript."""
        result = ExtractionResult()
        for transcript in transcripts:
            llm_result = self._llm_client.complete_json(
                agent="solution_agent",
                source_file=transcript.source_file,
                system_prompt=SYSTEM_PROMPT,
                user_prompt=build_user_prompt(transcript.source_file, transcript.text),
            )

            if llm_result.ok and llm_result.data is not None:
                try:
                    result.solutions.extend(
                        Solution.model_validate(item)
                        for item in llm_result.data.get("solutions", [])
                    )
                    if llm_result.raw_response:
                        result.raw_llm_responses[transcript.source_file] = (
                            llm_result.raw_response
                        )
                    continue
                except ValidationError as exc:
                    result.errors.append(
                        AgentError(
                            agent="solution_agent",
                            source_file=transcript.source_file,
                            message=f"Solution schema validation failed: {exc}",
                            raw_response=llm_result.raw_response,
                        )
                    )
            else:
                if llm_result.error:
                    result.errors.append(llm_result.error)

            if self._fallback_enabled:
                result.solutions.extend(_fallback_solutions(transcript))

        for index, solution in enumerate(result.solutions, start=1):
            solution.solution_id = f"SOL-{index:03d}"
        return result


def _fallback_solutions(transcript: Transcript) -> list[Solution]:
    solutions: list[Solution] = []
    for line in transcript.text.splitlines():
        speaker, statement = _split_speaker(line)
        lower = statement.lower()
        if not _looks_like_decision(lower):
            continue

        solutions.append(
            Solution(
                solution_id="SOL-TEMP",
                source_file=transcript.source_file,
                decision=statement.strip(),
                related_area=_related_area(lower),
                technology_choices=_technology_choices(statement),
                scope_limitations=_scope_limitations(lower),
                deferred_or_descoped_items=_deferred_items(lower),
                assumptions=_assumptions(lower),
                evidence=f"{speaker + ': ' if speaker else ''}{statement.strip()}",
            )
        )
    return solutions


def _split_speaker(line: str) -> tuple[str | None, str]:
    if ":" not in line:
        return None, line.strip()
    speaker, statement = line.split(":", 1)
    return speaker.strip(), statement.strip()


def _looks_like_decision(text: str) -> bool:
    cues = (
        "use ",
        "using ",
        "auth",
        "postgres",
        "sendgrid",
        "stripe",
        "fastapi",
        "next.js",
        "state machine",
        "skip",
        "defer",
        "for now",
        "by default",
        "nightly",
        "email",
        "role",
        "approval",
        "audit",
        "reminder",
    )
    return any(cue in text for cue in cues)


def _related_area(text: str) -> str:
    areas = {
        "auth": "authentication and access control",
        "admin": "administration",
        "ticket": "support tickets",
        "routing": "support tickets",
        "history": "account history",
        "notification": "notifications",
        "email": "notifications",
        "sms": "notifications",
        "refund": "refunds",
        "payment": "payments",
        "appointment": "appointment booking",
        "reminder": "reminders",
        "inventory": "inventory",
        "stock": "inventory",
        "audit": "audit logging",
        "privacy": "privacy",
    }
    for keyword, area in areas.items():
        if keyword in text:
            return area
    return "general implementation"


def _technology_choices(statement: str) -> list[str]:
    known = (
        "Next.js",
        "FastAPI",
        "Auth0",
        "Postgres",
        "SendGrid",
        "Stripe",
        "Twilio",
        "Redis",
        "Kafka",
        "React",
    )
    lower = statement.lower()
    return [name for name in known if name.lower() in lower]


def _scope_limitations(text: str) -> list[str]:
    limitations: list[str] = []
    if "12 months" in text:
        limitations.append("History defaults to 12 months.")
    if "nightly" in text:
        limitations.append("Updates are nightly rather than real-time.")
    if "email only" in text or ("email" in text and "sms" not in text and "reminder" in text):
        limitations.append("Reminder implementation is email-only.")
    if "for now" in text:
        limitations.append("Decision is explicitly limited for the initial scope.")
    return limitations


def _deferred_items(text: str) -> list[str]:
    deferred: list[str] = []
    if "skip sms" in text or "sms for now" in text:
        deferred.append("SMS notifications")
    if "defer approval" in text or "manual approval later" in text:
        deferred.append("Refund approval workflow")
    if "audit later" in text or "defer audit" in text:
        deferred.append("Audit logging")
    return deferred


def _assumptions(text: str) -> list[str]:
    assumptions: list[str] = []
    if "should be fine" in text:
        assumptions.append("Assumes the selected data store handles expected scale.")
    if "keywords" in text:
        assumptions.append("Assumes keyword matching is sufficient for ticket routing.")
    if "by default" in text:
        assumptions.append("Assumes default view behavior satisfies the business need.")
    if "later" in text or "for now" in text:
        assumptions.append("Assumes deferred scope is acceptable to the business.")
    return assumptions
