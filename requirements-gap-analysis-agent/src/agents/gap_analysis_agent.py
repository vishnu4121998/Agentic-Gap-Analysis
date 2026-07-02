"""Gap analysis agent."""

from __future__ import annotations

import json

from pydantic import ValidationError

from src.llm_client import OpenAILLMClient
from src.prompts.gap_prompt import SYSTEM_PROMPT, build_user_prompt
from src.schemas import AgentError, ExtractionResult, Gap, Requirement, Solution


class GapAnalysisAgent:
    """Compare requirements and engineering decisions."""

    def __init__(self, llm_client: OpenAILLMClient, fallback_enabled: bool) -> None:
        self._llm_client = llm_client
        self._fallback_enabled = fallback_enabled

    def run(
        self,
        requirements: list[Requirement],
        solutions: list[Solution],
    ) -> ExtractionResult:
        """Identify gaps between requirements and solutions."""
        result = ExtractionResult()
        req_json = json.dumps(
            [req.model_dump(mode="json") for req in requirements],
            ensure_ascii=False,
            indent=2,
        )
        sol_json = json.dumps(
            [sol.model_dump(mode="json") for sol in solutions],
            ensure_ascii=False,
            indent=2,
        )
        llm_result = self._llm_client.complete_json(
            agent="gap_analysis_agent",
            system_prompt=SYSTEM_PROMPT,
            user_prompt=build_user_prompt(req_json, sol_json),
        )

        if llm_result.ok and llm_result.data is not None:
            try:
                result.gaps.extend(
                    Gap.model_validate(item) for item in llm_result.data.get("gaps", [])
                )
                if llm_result.raw_response:
                    result.raw_llm_responses["gap_analysis"] = llm_result.raw_response
            except ValidationError as exc:
                result.errors.append(
                    AgentError(
                        agent="gap_analysis_agent",
                        message=f"Gap schema validation failed: {exc}",
                        raw_response=llm_result.raw_response,
                    )
                )
        else:
            if llm_result.error:
                result.errors.append(llm_result.error)

        if (not result.gaps or result.errors) and self._fallback_enabled:
            result.gaps = _fallback_gaps(requirements, solutions)

        for index, gap in enumerate(result.gaps, start=1):
            gap.gap_id = f"GAP-{index:03d}"
        return result


def _fallback_gaps(
    requirements: list[Requirement],
    solutions: list[Solution],
) -> list[Gap]:
    gaps: list[Gap] = []
    solution_text = "\n".join(
        [
            " ".join(
                [
                    sol.decision,
                    sol.related_area,
                    " ".join(sol.technology_choices),
                    " ".join(sol.scope_limitations),
                    " ".join(sol.deferred_or_descoped_items),
                    " ".join(sol.assumptions),
                ]
            ).lower()
            for sol in solutions
        ]
    )

    def matching_solutions(*keywords: str) -> list[str]:
        refs: list[str] = []
        for sol in solutions:
            haystack = " ".join(
                [
                    sol.decision,
                    sol.related_area,
                    " ".join(sol.scope_limitations),
                    " ".join(sol.deferred_or_descoped_items),
                ]
            ).lower()
            if any(keyword in haystack for keyword in keywords):
                refs.append(sol.solution_id)
        return refs

    for req in requirements:
        text = " ".join([req.statement, " ".join(req.constraints)]).lower()

        if "24 months" in text and "12 months" in solution_text:
            gaps.append(
                _gap(
                    "scope_mismatch",
                    [req.requirement_id],
                    matching_solutions("12 months", "history"),
                    "Business asked for at least 24 months of history, but engineering only committed to a 12-month default with older records behind load-more.",
                    "Confirm whether load-more satisfies the 24-month requirement and define acceptance criteria for history range and filters.",
                    "high",
                    "The requirement and solution mention different history ranges.",
                )
            )
        elif "sla" in text and "sla" not in solution_text:
            gaps.append(
                _gap(
                    "scope_mismatch",
                    [req.requirement_id],
                    matching_solutions("routing", "ticket", "state machine"),
                    "Ticket routing is addressed, but the different SLA obligations are not represented in the engineering plan.",
                    "Add SLA policy fields, timers, escalation rules, and tests for billing, technical, and general tiers.",
                    "high",
                    "Engineering discussed routing mechanics but no SLA enforcement.",
                )
            )
        elif "gdpr" in text and "gdpr" not in solution_text:
            gaps.append(
                _gap(
                    "unaddressed_requirement",
                    [req.requirement_id],
                    [],
                    "GDPR compliance is required for EU operations but no privacy, retention, export, or deletion implementation was discussed.",
                    "Add GDPR-specific implementation decisions and compliance acceptance criteria.",
                    "high",
                    "The business transcript names GDPR; engineering decisions do not.",
                )
            )
        elif "impersonate" in text and "impersonate" not in solution_text:
            gaps.append(
                _gap(
                    "unaddressed_requirement",
                    [req.requirement_id],
                    matching_solutions("auth", "admin"),
                    "Admin impersonation was requested but is missing from the engineering plan.",
                    "Design audited impersonation with permission checks and support-session logging.",
                    "high",
                    "Auth is planned, but impersonation is not.",
                )
            )
        elif "pci" in text and "pci" not in solution_text:
            gaps.append(
                _gap(
                    "unaddressed_requirement",
                    [req.requirement_id],
                    matching_solutions("stripe", "payment"),
                    "PCI compliance is a business constraint but is not called out in the payment implementation plan.",
                    "Document card-data boundaries, tokenization, audit responsibilities, and PCI validation scope.",
                    "high",
                    "Payment technology is mentioned without compliance controls.",
                )
            )
        elif "approval" in text and "approval" not in solution_text:
            gaps.append(
                _gap(
                    "unaddressed_requirement",
                    [req.requirement_id],
                    matching_solutions("refund"),
                    "Refund approvals are required but the engineering plan does not include an approval workflow.",
                    "Add role-based approval states before refunds can be issued.",
                    "high",
                    "Refunds are discussed, but approval is absent or deferred.",
                )
            )
        elif "approval" in text and "defer" in solution_text:
            gaps.append(
                _gap(
                    "scope_mismatch",
                    [req.requirement_id],
                    matching_solutions("refund", "approval", "defer"),
                    "Refund approval is required for launch but engineering deferred it.",
                    "Move approval workflow into launch scope or get explicit business sign-off.",
                    "high",
                    "Engineering deferred a must-have workflow.",
                )
            )
        elif "hipaa" in text and "hipaa" not in solution_text:
            gaps.append(
                _gap(
                    "unaddressed_requirement",
                    [req.requirement_id],
                    [],
                    "HIPAA/privacy requirements are not addressed in the appointment implementation plan.",
                    "Specify PHI handling, access controls, logging, retention, and vendor constraints.",
                    "high",
                    "The business transcript names HIPAA; engineering decisions do not.",
                )
            )
        elif (
            "sms" in text
            and req.priority != "nice_to_have"
            and "email" in solution_text
            and "twilio" not in solution_text
        ):
            gaps.append(
                _gap(
                    "scope_mismatch",
                    [req.requirement_id],
                    matching_solutions("email", "reminder"),
                    "The reminder channel requested by business includes SMS or phone, while engineering only planned email reminders.",
                    "Confirm accepted reminder channels and add SMS/phone support if required.",
                    "medium",
                    "Engineering chose a narrower notification channel.",
                )
            )
        elif "real-time" in text and ("nightly" in solution_text or "15 minutes" in solution_text):
            gaps.append(
                _gap(
                    "scope_mismatch",
                    [req.requirement_id],
                    matching_solutions("nightly", "inventory", "stock"),
                    "Business asked for real-time stock visibility, but engineering proposed delayed synchronization.",
                    "Define freshness SLA and implement event-driven or streaming updates if real-time is required.",
                    "high",
                    "The stated update frequencies conflict.",
                )
            )
        elif "audit" in text and "audit" not in solution_text:
            gaps.append(
                _gap(
                    "unaddressed_requirement",
                    [req.requirement_id],
                    [],
                    "Audit logging is required but no engineering decision covers it.",
                    "Add immutable audit events for sensitive changes and report views.",
                    "high",
                    "No audit decision was extracted.",
                )
            )
        elif "role" in text and "role" not in solution_text and "admin" not in solution_text:
            gaps.append(
                _gap(
                    "unaddressed_requirement",
                    [req.requirement_id],
                    [],
                    "Role permissions are required but not represented in the implementation plan.",
                    "Define roles, permission matrix, and authorization tests.",
                    "medium",
                    "The requirement names role-specific behavior; engineering does not.",
                )
            )

    if "keywords" in solution_text:
        refs = matching_solutions("keywords", "routing")
        req_refs = [
            req.requirement_id
            for req in requirements
            if "routing" in req.statement.lower() or "route" in req.statement.lower()
        ]
        gaps.append(
            _gap(
                "implicit_assumption",
                req_refs,
                refs,
                "Keyword-based routing assumes ticket body text is sufficient to choose the correct support tier.",
                "Validate routing accuracy expectations and add fallback/manual triage rules.",
                "medium",
                "Engineering introduced an implementation assumption not confirmed by business.",
            )
        )

    return _dedupe_gaps(gaps)


def _gap(
    gap_type: str,
    req_refs: list[str],
    sol_refs: list[str],
    description: str,
    action: str,
    confidence: str,
    reasoning: str,
) -> Gap:
    return Gap(
        gap_id="GAP-TEMP",
        type=gap_type,
        requirement_refs=req_refs,
        solution_refs=sol_refs,
        description=description,
        suggested_action=action,
        confidence=confidence,
        reasoning=reasoning,
    )


def _dedupe_gaps(gaps: list[Gap]) -> list[Gap]:
    seen: set[tuple[str, str]] = set()
    unique: list[Gap] = []
    for gap in gaps:
        key = (gap.type, gap.description)
        if key in seen:
            continue
        seen.add(key)
        unique.append(gap)
    return unique
