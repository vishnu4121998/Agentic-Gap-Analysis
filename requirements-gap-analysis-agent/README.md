# Requirements Gap Analysis Agent

A Python 3.10+ take-home project that reads business and engineering meeting transcripts, extracts structured requirements and implementation decisions, and produces a gap report with unaddressed requirements, scope mismatches, implicit assumptions, and ambiguities.

## Architecture Overview

The project uses a small multi-agent pipeline:

1. `RequirementsExtractionAgent` reads business transcripts and extracts structured `Requirement` records.
2. `SolutionExtractionAgent` reads engineering transcripts and extracts structured `Solution` records.
3. `GapAnalysisAgent` compares the two sets and emits structured `Gap` records.
4. `RequirementsGapAnalysisOrchestrator` coordinates loading, execution, warning/error collection, and report assembly.
5. Writers serialize the final `GapAnalysisReport` to JSON or Markdown.

The code is intentionally modular so each stage can be tested, tuned, retried, or replaced independently.

## Agent Design Rationale

The business and engineering meetings contain different kinds of information. Business transcripts contain intent, priority, compliance constraints, and ambiguous asks. Engineering transcripts contain implementation scope, technology choices, assumptions, and de-scoped items. Separating these into specialized agents keeps each prompt focused and makes the output easier to validate.

The gap agent receives structured facts instead of raw transcripts. That reduces context noise and encourages the model to reason over traceable evidence rather than re-reading everything at once.

## Why Not One Big LLM Call?

A single large prompt would be simpler, but it would be harder to debug and easier to overfit. The multi-step pipeline was chosen because it:

- preserves source traceability for each requirement and decision
- gives each prompt one job
- allows partial recovery if one transcript fails
- supports schema validation after each stage
- makes raw LLM responses and structured errors easier to inspect
- reduces false positives by comparing normalized records instead of unstructured text

## Prompt Strategy

Prompts live in `src/prompts/` and instruct the model to return JSON only. Each extraction prompt asks for evidence, constraints, assumptions, and scope details. The comparison prompt explicitly asks for actionable gaps without over-reporting false positives.

The LLM client requests `response_format={"type": "json_object"}` and retries once with a JSON repair instruction if parsing fails. If the call still fails, the pipeline records a structured `AgentError` and, by default, uses deterministic fallback extraction for the sample transcripts.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` for live OpenAI calls:

```bash
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4.1-mini
```

Do not commit real API keys. `.env.example` intentionally contains no credentials.

## Run Commands

JSON output:

```bash
python main.py --business ./transcripts/business --engineering ./transcripts/engineering --output reports/report.json --format json
```

Markdown output:

```bash
python main.py --business ./transcripts/business --engineering ./transcripts/engineering --output reports/report.md --format markdown
```

## Expected Report Examples

The bundled sample transcripts should produce gaps similar to:

```json
{
  "type": "scope_mismatch",
  "description": "Business asked for at least 24 months of history, but engineering only committed to a 12-month default with older records behind load-more.",
  "confidence": "high"
}
```

```json
{
  "type": "unaddressed_requirement",
  "description": "GDPR compliance is required for EU operations but no privacy, retention, export, or deletion implementation was discussed.",
  "confidence": "high"
}
```

```json
{
  "type": "implicit_assumption",
  "description": "Keyword-based routing assumes ticket body text is sufficient to choose the correct support tier.",
  "confidence": "medium"
}
```

## Sample Orion Gaps Explained

In the Orion case, business asks for a customer portal with ticket routing, different SLAs, email notifications, at least 24 months of account history, GDPR compliance, admin visibility, and user impersonation.

Engineering covers the broad portal stack, ticket state machine, keyword routing, Postgres storage, email via SendGrid, and Auth0. The expected gaps include:

- 24-month account history vs a 12-month default
- SLA obligations not represented in the ticket workflow
- GDPR compliance not discussed
- admin impersonation missing
- keyword routing introduced as an unvalidated assumption

SMS is treated as a lower-confidence or lower-priority issue because business described it as a nice-to-have.

## Known Limitations

- The deterministic fallback is intentionally small and tuned for the bundled examples.
- LLM outputs depend on prompt adherence and model behavior.
- The project validates structure but does not perform semantic deduplication beyond simple gap de-duping.
- There is no persistent vector store or transcript chunking strategy for very large corpora.
- Compliance findings are flags, not legal or regulatory advice.

## What I Would Improve With One Extra Day

- Add unit tests for extraction, fallback behavior, and report writers.
- Add evaluation fixtures with expected gaps and precision/recall scoring.
- Add transcript chunking for long meetings.
- Add richer cross-reference scoring between requirements and solutions.
- Add provider abstraction for non-OpenAI models.
- Add confidence calibration based on evidence strength and model self-checks.
- Add a review mode that lets a human accept, reject, or edit each gap.

## Project Structure

```text
requirements-gap-analysis-agent/
├── main.py
├── requirements.txt
├── .env.example
├── README.md
├── src/
│   ├── config.py
│   ├── orchestrator.py
│   ├── schemas.py
│   ├── llm_client.py
│   ├── agents/
│   ├── prompts/
│   └── utils/
├── transcripts/
│   ├── business/
│   └── engineering/
└── reports/
```
