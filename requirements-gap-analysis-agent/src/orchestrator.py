"""Pipeline orchestration for requirements gap analysis."""

from __future__ import annotations

from pathlib import Path

from src.agents.gap_analysis_agent import GapAnalysisAgent
from src.agents.requirements_agent import RequirementsExtractionAgent
from src.agents.solution_agent import SolutionExtractionAgent
from src.config import Settings
from src.llm_client import OpenAILLMClient
from src.schemas import GapAnalysisReport, ReportMetadata
from src.utils.file_loader import load_transcripts


class RequirementsGapAnalysisOrchestrator:
    """Coordinate transcript loading, extraction, comparison, and reporting."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._llm_client = OpenAILLMClient(settings)
        self._requirements_agent = RequirementsExtractionAgent(
            self._llm_client, settings.enable_deterministic_fallback
        )
        self._solution_agent = SolutionExtractionAgent(
            self._llm_client, settings.enable_deterministic_fallback
        )
        self._gap_agent = GapAnalysisAgent(
            self._llm_client, settings.enable_deterministic_fallback
        )

    def run(
        self,
        *,
        business_dir: Path,
        engineering_dir: Path,
        output_format: str,
    ) -> GapAnalysisReport:
        """Run the full agentic pipeline."""
        business_transcripts, business_warnings = load_transcripts(business_dir)
        engineering_transcripts, engineering_warnings = load_transcripts(engineering_dir)

        requirements_result = self._requirements_agent.run(business_transcripts)
        solutions_result = self._solution_agent.run(engineering_transcripts)
        gaps_result = self._gap_agent.run(
            requirements_result.requirements, solutions_result.solutions
        )

        all_errors = [
            *requirements_result.errors,
            *solutions_result.errors,
            *gaps_result.errors,
        ]
        deterministic_fallback_used = bool(all_errors) and (
            self._settings.enable_deterministic_fallback
        )

        return GapAnalysisReport(
            metadata=ReportMetadata(
                output_format=output_format,
                openai_model=self._settings.openai_model,
                business_transcript_count=len(business_transcripts),
                engineering_transcript_count=len(engineering_transcripts),
                deterministic_fallback_used=deterministic_fallback_used,
            ),
            requirements=requirements_result.requirements,
            solutions=solutions_result.solutions,
            gaps=gaps_result.gaps,
            warnings=[
                *business_warnings,
                *engineering_warnings,
                *requirements_result.warnings,
                *solutions_result.warnings,
                *gaps_result.warnings,
            ],
            errors=all_errors,
        )
