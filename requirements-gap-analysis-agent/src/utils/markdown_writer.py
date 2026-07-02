"""Markdown report writer."""

from __future__ import annotations

from pathlib import Path

from src.schemas import GapAnalysisReport


def write_markdown_report(path: Path, report: GapAnalysisReport) -> None:
    """Write a readable Markdown gap report."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = [
        "# Requirements Gap Analysis Report",
        "",
        f"Generated at: `{report.metadata.generated_at}`",
        f"Model: `{report.metadata.openai_model}`",
        f"Deterministic fallback used: `{report.metadata.deterministic_fallback_used}`",
        "",
        "## Summary",
        "",
        f"- Requirements extracted: {len(report.requirements)}",
        f"- Engineering decisions extracted: {len(report.solutions)}",
        f"- Gaps identified: {len(report.gaps)}",
        f"- Warnings: {len(report.warnings)}",
        f"- Errors: {len(report.errors)}",
        "",
        "## Gaps",
        "",
    ]

    if not report.gaps:
        lines.append("No gaps were identified.")
        lines.append("")
    for gap in report.gaps:
        lines.extend(
            [
                f"### {gap.gap_id}: {gap.type}",
                "",
                f"- Confidence: {gap.confidence}",
                f"- Requirement refs: {', '.join(gap.requirement_refs) or 'None'}",
                f"- Solution refs: {', '.join(gap.solution_refs) or 'None'}",
                f"- Description: {gap.description}",
                f"- Suggested action: {gap.suggested_action}",
                f"- Reasoning: {gap.reasoning}",
                "",
            ]
        )

    lines.extend(["## Requirements", ""])
    for req in report.requirements:
        lines.extend(
            [
                f"### {req.requirement_id}",
                "",
                f"- Source: {req.source_file}",
                f"- Priority: {req.priority}",
                f"- Statement: {req.statement}",
                f"- Constraints: {', '.join(req.constraints) or 'None'}",
                f"- Speaker or role: {req.speaker_or_role or 'Unknown'}",
                f"- Evidence: {req.evidence}",
                f"- Ambiguity notes: {', '.join(req.ambiguity_notes) or 'None'}",
                "",
            ]
        )

    lines.extend(["## Engineering Decisions", ""])
    for sol in report.solutions:
        lines.extend(
            [
                f"### {sol.solution_id}",
                "",
                f"- Source: {sol.source_file}",
                f"- Area: {sol.related_area}",
                f"- Decision: {sol.decision}",
                f"- Technology choices: {', '.join(sol.technology_choices) or 'None'}",
                f"- Scope limitations: {', '.join(sol.scope_limitations) or 'None'}",
                (
                    "- Deferred or de-scoped items: "
                    f"{', '.join(sol.deferred_or_descoped_items) or 'None'}"
                ),
                f"- Assumptions: {', '.join(sol.assumptions) or 'None'}",
                f"- Evidence: {sol.evidence}",
                "",
            ]
        )

    if report.warnings:
        lines.extend(["## Warnings", ""])
        for warning in report.warnings:
            prefix = f"{warning.source_file}: " if warning.source_file else ""
            lines.append(f"- {prefix}{warning.message}")
        lines.append("")

    if report.errors:
        lines.extend(["## Structured Errors", ""])
        for error in report.errors:
            prefix = f"{error.source_file}: " if error.source_file else ""
            lines.append(f"- {error.agent}: {prefix}{error.message}")
        lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")
