"""Business requirements extraction agent."""

from __future__ import annotations

from pydantic import ValidationError

from src.llm_client import OpenAILLMClient
from src.prompts.requirements_prompt import SYSTEM_PROMPT, build_user_prompt
from src.schemas import AgentError, ExtractionResult, Requirement, Transcript


class RequirementsExtractionAgent:
    """Extract requirements from business transcripts."""

    def __init__(self, llm_client: OpenAILLMClient, fallback_enabled: bool) -> None:
        self._llm_client = llm_client
        self._fallback_enabled = fallback_enabled

    def run(self, transcripts: list[Transcript]) -> ExtractionResult:
        """Extract requirements from each transcript."""
        result = ExtractionResult()
        for transcript in transcripts:
            llm_result = self._llm_client.complete_json(
                agent="requirements_agent",
                source_file=transcript.source_file,
                system_prompt=SYSTEM_PROMPT,
                user_prompt=build_user_prompt(transcript.source_file, transcript.text),
            )

            if llm_result.ok and llm_result.data is not None:
                try:
                    result.requirements.extend(
                        Requirement.model_validate(item)
                        for item in llm_result.data.get("requirements", [])
                    )
                    if llm_result.raw_response:
                        result.raw_llm_responses[transcript.source_file] = (
                            llm_result.raw_response
                        )
                    continue
                except ValidationError as exc:
                    result.errors.append(
                        AgentError(
                            agent="requirements_agent",
                            source_file=transcript.source_file,
                            message=f"Requirement schema validation failed: {exc}",
                            raw_response=llm_result.raw_response,
                        )
                    )
            else:
                if llm_result.error:
                    result.errors.append(llm_result.error)

            if self._fallback_enabled:
                result.requirements.extend(_fallback_requirements(transcript))

        for index, requirement in enumerate(result.requirements, start=1):
            requirement.requirement_id = f"REQ-{index:03d}"
        return result


def _fallback_requirements(transcript: Transcript) -> list[Requirement]:
    requirements: list[Requirement] = []
    for line in transcript.text.splitlines():
        speaker, statement = _split_speaker(line)
        lower = statement.lower()
        if not _looks_like_requirement(lower):
            continue

        for fragment in _split_fragments(statement):
            fragment_lower = fragment.lower()
            if not _looks_like_requirement(fragment_lower):
                continue
            requirements.append(
                Requirement(
                    requirement_id="REQ-TEMP",
                    source_file=transcript.source_file,
                    statement=_clean_requirement_statement(fragment),
                    priority=_priority(fragment_lower),
                    constraints=_constraints(fragment_lower),
                    speaker_or_role=speaker,
                    evidence=line.strip(),
                    ambiguity_notes=_ambiguity_notes(fragment_lower),
                )
            )
    return requirements


def _split_speaker(line: str) -> tuple[str | None, str]:
    if ":" not in line:
        return None, line.strip()
    speaker, statement = line.split(":", 1)
    return speaker.strip(), statement.strip()


def _split_fragments(text: str) -> list[str]:
    normalized = text.replace(" - ", ". ").replace("; ", ". ")
    return [part.strip(" .") for part in normalized.split(".") if part.strip(" .")]


def _looks_like_requirement(text: str) -> bool:
    cues = (
        "need",
        "needs",
        "must",
        "has to",
        "have to",
        "should",
        "require",
        "at least",
        "minimum",
        "nice-to-have",
        "ideally",
        "compliant",
        "gdpr",
        "hipaa",
        "pci",
        "sla",
        "admin",
        "audit",
        "approval",
        "real-time",
        "reminder",
    )
    return any(cue in text for cue in cues)


def _clean_requirement_statement(fragment: str) -> str:
    text = fragment.strip()
    if text.lower().startswith(("right, ", "okay, ", "got it. ")):
        text = text.split(",", 1)[-1].strip()
    return text[0].upper() + text[1:] if text else text


def _priority(text: str) -> str:
    if "nice-to-have" in text or "ideally" in text:
        return "nice_to_have"
    if any(cue in text for cue in ("should", "expected", "prefer")):
        return "should_have"
    if any(
        cue in text
        for cue in (
            "must",
            "has to",
            "need",
            "needs",
            "at least",
            "minimum",
            "compliant",
            "sla",
            "hipaa",
            "pci",
            "gdpr",
        )
    ):
        return "must_have"
    return "unknown"


def _constraints(text: str) -> list[str]:
    constraints: list[str] = []
    keyword_map = {
        "sla": "SLA",
        "gdpr": "GDPR compliance",
        "hipaa": "HIPAA/privacy compliance",
        "pci": "PCI compliance",
        "24 months": "24 months history",
        "12 months": "12 months history",
        "eu": "EU region",
        "email": "email notification",
        "sms": "SMS notification",
        "approval": "approval workflow",
        "real-time": "real-time updates",
        "audit": "audit logging",
        "role": "role-based access",
        "admin": "admin access",
    }
    for keyword, label in keyword_map.items():
        if keyword in text and label not in constraints:
            constraints.append(label)
    return constraints


def _ambiguity_notes(text: str) -> list[str]:
    notes: list[str] = []
    if "ideally" in text:
        notes.append("Business phrased this as an ideal outcome, so priority may need confirmation.")
    if "right team" in text:
        notes.append("Routing criteria are not fully specified.")
    if "different sla" in text:
        notes.append("Exact SLA durations are not specified.")
    return notes
