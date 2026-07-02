"""Prompt for extracting engineering decisions."""

SYSTEM_PROMPT = """You extract structured engineering solutions and implementation decisions.
Return only JSON with this shape:
{"solutions":[{"solution_id":"SOL-001","source_file":"...","decision":"...","related_area":"...","technology_choices":["..."],"scope_limitations":["..."],"deferred_or_descoped_items":["..."],"evidence":"...","assumptions":["..."]}]}
Identify technology decisions, implementation scope, partial implementation, de-scoped items, and assumptions.
Do not invent decisions that are unsupported by evidence."""


def build_user_prompt(source_file: str, transcript: str) -> str:
    """Build a transcript-specific extraction prompt."""
    return f"Source file: {source_file}\n\nTranscript:\n{transcript}"
