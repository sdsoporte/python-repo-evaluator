"""Output formatters for RepoReport."""

from __future__ import annotations

import json

from repo_evaluator.models import RepoReport


def to_json(report: RepoReport) -> str:
    """Serialize a RepoReport to a JSON string."""
    return report.model_dump_json(indent=2)


def to_markdown(report: RepoReport) -> str:
    """Render a RepoReport as Markdown."""
    lines: list[str] = [
        "# Repository Evaluation Report",
        "",
        f"**Repository:** {report.repo_url}",
        f"**Language:** {report.language or 'Unknown'}",
        "",
        "## Structure Summary",
        "",
    ]
    if report.structure_summary:
        for item in report.structure_summary:
            lines.append(f"- {item}")
    else:
        lines.append("- No top-level directories detected.")
    lines.extend([
        "",
        "## Key Files",
        "",
    ])
    for name, present in report.key_files.items():
        status = "Yes" if present else "No"
        lines.append(f"- **{name}:** {status}")
    lines.extend([
        "",
        "## Python Files",
        "",
        f"Count: {report.python_files}",
        "",
        "## Tests",
        "",
    ])
    if report.tests.framework:
        lines.append(f"Framework: {report.tests.framework}")
        lines.append(f"Count: {report.tests.count}")
        lines.append(f"Collected: {report.collected_tests}")
    else:
        lines.append("No tests detected.")
    lines.extend([
        "",
        "## Docker",
        "",
        f"Present: {'Yes' if report.docker.present else 'No'}",
    ])
    if report.docker.present:
        lines.append(f"Buildable: {'Yes' if report.docker.buildable else 'No'}")
        if report.docker.error:
            lines.append(f"Error: {report.docker.error}")
    lines.extend([
        "",
        "## Health Score",
        "",
        f"**Total:** {report.health_score.value}/100",
        "",
        "### Breakdown",
        "",
    ])
    for category, score in report.health_score.breakdown.items():
        lines.append(f"- **{category}:** {score}")
    lines.append("")
    return "\n".join(lines)
