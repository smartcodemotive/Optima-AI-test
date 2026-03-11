"""
Step 4: Generation of the structured audit report.
Produces executive summary, gaps by level, compliant points, and ambiguous cases with explanation.
"""

from dataclasses import dataclass
from typing import Literal

from comparator import ComplianceResult, Gap, detect_gaps
from analyzer import get_product_analysis
from extractor import get_requirements


@dataclass
class AuditReport:
    """Structured audit report."""

    product_ref: str
    status: Literal["CONFORME", "NON CONFORME"]
    blocking_count: int
    major_count: int
    ambiguous_count: int
    blocking_gaps: list[Gap]
    major_gaps: list[Gap]
    ambiguous_gaps: list[Gap]
    compliant_ids: list[str]
    all_results: list[ComplianceResult]


def build_report() -> AuditReport:
    """Run gap detection and build the full audit report."""
    results, gaps, compliant_ids = detect_gaps()
    analysis = get_product_analysis()
    blocking = [g for g in gaps if g.level == "BLOQUANT"]
    major = [g for g in gaps if g.level == "MAJEUR"]
    ambiguous = [g for g in gaps if g.level == "AMBIGU"]
    status: Literal["CONFORME", "NON CONFORME"] = "CONFORME" if not blocking else "NON CONFORME"
    return AuditReport(
        product_ref=analysis.product_ref,
        status=status,
        blocking_count=len(blocking),
        major_count=len(major),
        ambiguous_count=len(ambiguous),
        blocking_gaps=blocking,
        major_gaps=major,
        ambiguous_gaps=ambiguous,
        compliant_ids=compliant_ids,
        all_results=results,
    )


def format_report(report: AuditReport) -> str:
    """Format the audit report for console output (as per assessment example)."""
    lines: list[str] = []
    lines.append("")
    lines.append("=" * 60)
    lines.append(f"  AUDIT REPORT - {report.product_ref}")
    lines.append("=" * 60)
    lines.append(f"  Status: {report.status}")
    lines.append(f"  BLOQUANT: {report.blocking_count} | MAJEUR: {report.major_count} | AMBIGU: {report.ambiguous_count}")
    lines.append("")

    lines.append("  EXECUTIVE SUMMARY")
    lines.append("-" * 40)
    if report.status == "CONFORME":
        lines.append("  The product meets all blocking requirements. No blocking gaps identified.")
    else:
        lines.append(f"  The product has {report.blocking_count} blocking gap(s) that must be resolved before compliance.")
    if report.major_count:
        lines.append(f"  {report.major_count} major gap(s) and {report.ambiguous_count} ambiguous case(s) require attention.")
    lines.append("")

    if report.blocking_gaps:
        lines.append("  BLOCKING GAPS (BLOQUANT)")
        lines.append("-" * 40)
        for g in report.blocking_gaps:
            lines.append(f"  [{g.requirement_id}] {g.short_description}")
            lines.append(f"    Justification: {g.justification}")
            lines.append("")
    if report.major_gaps:
        lines.append("  MAJOR GAPS (MAJEUR)")
        lines.append("-" * 40)
        for g in report.major_gaps:
            lines.append(f"  [{g.requirement_id}] {g.short_description}")
            lines.append(f"    Justification: {g.justification}")
            lines.append("")
    if report.ambiguous_gaps:
        lines.append("  AMBIGUOUS CASES (AMBIGU)")
        lines.append("-" * 40)
        for g in report.ambiguous_gaps:
            lines.append(f"  [{g.requirement_id}] {g.short_description}")
            lines.append(f"    Why ambiguous: {g.justification}")
            lines.append("")

    lines.append("  COMPLIANT POINTS (CONFORMES)")
    lines.append("-" * 40)
    # Deduplicate and sort; use comment from first matching result as short description
    compliant_ids = sorted(set(report.compliant_ids))
    id_to_comment: dict[str, str] = {}
    for res in report.all_results:
        if res.compliant and res.requirement_id not in id_to_comment:
            id_to_comment[res.requirement_id] = res.comment or ""
    for rid in compliant_ids:
        short = id_to_comment.get(rid, "")
        if short:
            lines.append(f"  [{rid}] {short}")
        else:
            lines.append(f"  [{rid}]")
    lines.append("")

    return "\n".join(lines)


def print_report() -> None:
    """Build and print the audit report to stdout."""
    report = build_report()
    print(format_report(report))


if __name__ == "__main__":
    print_report()
