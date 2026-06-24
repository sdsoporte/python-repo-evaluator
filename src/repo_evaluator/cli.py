"""Typer CLI for repo-evaluator."""

from __future__ import annotations

import sys

import typer

from repo_evaluator.analyzer import RepoAnalyzer
from repo_evaluator.docker_validator import DockerValidator
from repo_evaluator.formatters import to_json, to_markdown
from repo_evaluator.models import OutputFormat
from repo_evaluator.scorer import HealthScorer

app = typer.Typer(help="Evaluate Python repositories for health, structure, and Docker readiness.")


@app.callback()
def main() -> None:
    """Evaluate Python repositories for health, structure, and Docker readiness."""
    pass


@app.command()
def evaluate(
    github_url: str = typer.Argument(..., help="GitHub repository URL to evaluate."),
    output: str = typer.Option("json", "--output", "-o", help="Output format: json or markdown."),
) -> None:
    """Evaluate a GitHub repository and print the report."""
    if output not in {"json", "markdown"}:
        typer.echo(f"Error: Invalid output format '{output}'. Choose 'json' or 'markdown'.", err=True)
        raise typer.Exit(code=2)

    try:
        analyzer = RepoAnalyzer()
        docker_validator = DockerValidator()
        report = analyzer.analyze(github_url, docker_validator=docker_validator)

        scorer = HealthScorer()
        report.health_score = scorer.score(report)

        if output == "json":
            typer.echo(to_json(report))
        else:
            typer.echo(to_markdown(report))
    except Exception as exc:
        typer.echo(f"Error: {exc}", err=True)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
