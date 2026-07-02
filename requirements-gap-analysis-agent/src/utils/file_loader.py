"""Transcript loading helpers."""

from __future__ import annotations

from pathlib import Path

from src.schemas import Transcript, WarningMessage


def load_transcripts(directory: Path) -> tuple[list[Transcript], list[WarningMessage]]:
    """Load .txt transcripts from a directory, skipping empty files."""
    warnings: list[WarningMessage] = []
    transcripts: list[Transcript] = []

    if not directory.exists() or not directory.is_dir():
        warnings.append(
            WarningMessage(
                source_file=str(directory),
                message="Transcript directory does not exist or is not a directory.",
            )
        )
        return transcripts, warnings

    for path in sorted(directory.glob("*.txt")):
        text = path.read_text(encoding="utf-8").strip()
        if not text:
            warnings.append(
                WarningMessage(
                    source_file=path.name,
                    message="Transcript is empty and was skipped.",
                )
            )
            continue
        transcripts.append(Transcript(source_file=path.name, text=text))

    if not transcripts:
        warnings.append(
            WarningMessage(
                source_file=str(directory),
                message="No non-empty .txt transcripts were found.",
            )
        )

    return transcripts, warnings
