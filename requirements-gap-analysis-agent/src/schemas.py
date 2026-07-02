"""Pydantic schemas used across the pipeline."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field


Priority = Literal["must_have", "should_have", "nice_to_have", "unknown"]
GapType = Literal[
    "unaddressed_requirement",
    "scope_mismatch",
    "implicit_assumption",
    "ambiguity",
]
Confidence = Literal["high", "medium", "low"]


class Transcript(BaseModel):
    """A loaded meeting transcript."""

    source_file: str
    text: str


class WarningMessage(BaseModel):
    """A non-fatal pipeline warning."""

    source_file: str | None = None
    message: str


class AgentError(BaseModel):
    """Structured details for failed LLM or parsing calls."""

    agent: str
    source_file: str | None = None
    message: str
    raw_response: str | None = None
    recoverable: bool = True


class Requirement(BaseModel):
    """A structured business requirement."""

    requirement_id: str
    source_file: str
    statement: str
    priority: Priority = "unknown"
    constraints: list[str] = Field(default_factory=list)
    speaker_or_role: str | None = None
    evidence: str
    ambiguity_notes: list[str] = Field(default_factory=list)


class Solution(BaseModel):
    """A structured engineering solution or implementation decision."""

    solution_id: str
    source_file: str
    decision: str
    related_area: str
    technology_choices: list[str] = Field(default_factory=list)
    scope_limitations: list[str] = Field(default_factory=list)
    deferred_or_descoped_items: list[str] = Field(default_factory=list)
    evidence: str
    assumptions: list[str] = Field(default_factory=list)


class Gap(BaseModel):
    """A gap between requirements and engineering plans."""

    gap_id: str
    type: GapType
    requirement_refs: list[str] = Field(default_factory=list)
    solution_refs: list[str] = Field(default_factory=list)
    description: str
    suggested_action: str
    confidence: Confidence
    reasoning: str


class LLMCallResult(BaseModel):
    """Normalized result from an LLM JSON request."""

    ok: bool
    data: dict[str, Any] | None = None
    error: AgentError | None = None
    raw_response: str | None = None


class ExtractionResult(BaseModel):
    """Result of a structured extraction stage."""

    requirements: list[Requirement] = Field(default_factory=list)
    solutions: list[Solution] = Field(default_factory=list)
    gaps: list[Gap] = Field(default_factory=list)
    errors: list[AgentError] = Field(default_factory=list)
    warnings: list[WarningMessage] = Field(default_factory=list)
    raw_llm_responses: dict[str, str] = Field(default_factory=dict)


class ReportMetadata(BaseModel):
    """Report execution metadata."""

    generated_at: str = Field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    output_format: Literal["json", "markdown"]
    openai_model: str
    business_transcript_count: int
    engineering_transcript_count: int
    deterministic_fallback_used: bool = False


class GapAnalysisReport(BaseModel):
    """Final output report."""

    metadata: ReportMetadata
    requirements: list[Requirement]
    solutions: list[Solution]
    gaps: list[Gap]
    warnings: list[WarningMessage] = Field(default_factory=list)
    errors: list[AgentError] = Field(default_factory=list)
