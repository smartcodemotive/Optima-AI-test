# Regulatory Analysis Agent — Optima AI Technical Test

A Python application that extracts requirements from a fictitious machine directive, analyses a product sheet, detects compliance gaps, and produces an audit report.

## Requirements

- **Python 3.10+**

## One command to run the full audit

```bash
python audit.py
```

This runs the full pipeline and prints the audit report to the console (product **TX-900-CE-2024**).

## Project structure

| File | Role |
|------|------|
| `audit.py` | Main entry point: one command, full report |
| `extractor.py` | Step 1: extraction and structuring of regulatory requirements |
| `analyzer.py` | Step 2: analysis and structuring of the product sheet |
| `comparator.py` | Step 3: gap detection and classification (BLOQUANT / MAJEUR / AMBIGU) |
| `report.py` | Step 4: generation of the structured audit report |
| `data.py` | Embedded regulatory text and product sheet (no external files) |
| `requirements.txt` | Dependencies (none beyond Python 3.10+) |
| `DECISIONS.md` | Technical choices, ambiguous cases, limitations |

## Output format

The report includes:

- **Executive summary**
- **Blocking gaps (BLOQUANT)** with justifications
- **Major gaps (MAJEUR)** with justifications
- **Ambiguous cases (AMBIGU)** with explanations
- **Compliant points** (list of articles satisfied)

## Design choices

- **Single codebase, no external APIs**: All input data is in `data.py`; no downloads or API keys.
- **Rule-based comparator**: Gap detection uses explicit rules and vocabulary mapping instead of an LLM or semantic model, to keep the solution self-contained and reproducible. See `DECISIONS.md` for the rationale and for what an LLM would add.
