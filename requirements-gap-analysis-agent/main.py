"""Command line entry point for the Requirements Gap Analysis Agent."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.config import Settings
from src.orchestrator import RequirementsGapAnalysisOrchestrator
from src.utils.json_utils import write_json
from src.utils.markdown_writer import write_markdown_report


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser."""
    parser = argparse.ArgumentParser(
        description="Analyze business and engineering transcripts for requirement gaps."
    )
    parser.add_argument(
        "--business",
        required=True,
        type=Path,
        help="Directory containing business transcript .txt files.",
    )
    parser.add_argument(
        "--engineering",
        required=True,
        type=Path,
        help="Directory containing engineering transcript .txt files.",
    )
    parser.add_argument(
        "--output",
        required=True,
        type=Path,
        help="Output report path.",
    )
    parser.add_argument(
        "--format",
        required=True,
        choices=("json", "markdown"),
        help="Report output format.",
    )
    return parser


def main() -> int:
    """Run the gap analysis pipeline from CLI arguments."""
    args = build_parser().parse_args()
    settings = Settings.from_env()

    orchestrator = RequirementsGapAnalysisOrchestrator(settings=settings)
    report = orchestrator.run(
        business_dir=args.business,
        engineering_dir=args.engineering,
        output_format=args.format,
    )

    if args.format == "json":
        write_json(args.output, report.model_dump(mode="json"))
    else:
        write_markdown_report(args.output, report)

    print(f"Wrote {args.format} report to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
