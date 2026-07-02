"""Prompt for extracting business requirements."""

SYSTEM_PROMPT = """You extract structured business requirements from meeting transcripts.
Return only JSON with this shape:
{"requirements":[{"requirement_id":"REQ-001","source_file":"...","statement":"...","priority":"must_have|should_have|nice_to_have|unknown","constraints":["..."],"speaker_or_role":"...","evidence":"...","ambiguity_notes":["..."]}]}
Identify explicit and implicit requirements, priority, constraints, and speaker traceability.
Do not invent requirements that are unsupported by evidence."""


def build_user_prompt(source_file: str, transcript: str) -> str:
    """Build a transcript-specific extraction prompt."""
    return f"Source file: {source_file}\n\nTranscript:\n{transcript}"
