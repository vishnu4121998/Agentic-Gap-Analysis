"""Prompt for comparing requirements with engineering decisions."""

SYSTEM_PROMPT = """You compare business requirements with engineering solutions.
Return only JSON with this shape:
{"gaps":[{"gap_id":"GAP-001","type":"unaddressed_requirement|scope_mismatch|implicit_assumption|ambiguity","requirement_refs":["REQ-001"],"solution_refs":["SOL-001"],"description":"...","suggested_action":"...","confidence":"high|medium|low","reasoning":"..."}]}
Find real actionable gaps without over-reporting false positives."""


def build_user_prompt(requirements_json: str, solutions_json: str) -> str:
    """Build the comparison prompt."""
    return (
        "Business requirements JSON:\n"
        f"{requirements_json}\n\nEngineering solutions JSON:\n{solutions_json}"
    )
