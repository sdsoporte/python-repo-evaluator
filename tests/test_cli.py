"""Tests for repo_evaluator.cli."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from typer.testing import CliRunner

from repo_evaluator.cli import app
from repo_evaluator.models import DockerResult, HealthScore, RepoReport, TestResult


runner = CliRunner()


def _sample_report() -> RepoReport:
    return RepoReport(
        repo_url="https://github.com/example/repo",
        language="Python",
        structure_summary=["src", "tests"],
        key_files={"README": True, "Dockerfile": True, "docker-compose": False},
        python_files=5,
        tests=TestResult(framework="pytest", count=3),
        docker=DockerResult(present=True, buildable=True),
        health_score=HealthScore(value=85, breakdown={"readme": 15, "docker": 25, "tests": 25, "structure": 20, "python_files": 15}),
    )


class TestCliEvaluate:
    """Tests for the evaluate CLI command."""

    @patch("repo_evaluator.cli.RepoAnalyzer")
    @patch("repo_evaluator.cli.DockerValidator")
    @patch("repo_evaluator.cli.HealthScorer")
    def test_evaluate_json_output(self, mock_scorer_cls, mock_docker_cls, mock_analyzer_cls) -> None:
        mock_analyzer = MagicMock()
        mock_analyzer.analyze.return_value = _sample_report()
        mock_analyzer_cls.return_value = mock_analyzer

        mock_scorer = MagicMock()
        mock_scorer.score.return_value = HealthScore(value=85, breakdown={"readme": 15, "docker": 25, "tests": 25, "structure": 20, "python_files": 15})
        mock_scorer_cls.return_value = mock_scorer

        result = runner.invoke(app, ["evaluate", "https://github.com/example/repo", "--output", "json"])
        assert result.exit_code == 0, result.output
        assert "https://github.com/example/repo" in result.output

    @patch("repo_evaluator.cli.RepoAnalyzer")
    @patch("repo_evaluator.cli.DockerValidator")
    @patch("repo_evaluator.cli.HealthScorer")
    def test_evaluate_markdown_output(self, mock_scorer_cls, mock_docker_cls, mock_analyzer_cls) -> None:
        mock_analyzer = MagicMock()
        mock_analyzer.analyze.return_value = _sample_report()
        mock_analyzer_cls.return_value = mock_analyzer

        mock_scorer = MagicMock()
        mock_scorer.score.return_value = HealthScore(value=85, breakdown={"readme": 15, "docker": 25, "tests": 25, "structure": 20, "python_files": 15})
        mock_scorer_cls.return_value = mock_scorer

        result = runner.invoke(app, ["evaluate", "https://github.com/example/repo", "--output", "markdown"])
        assert result.exit_code == 0, result.output
        assert "# Repository Evaluation Report" in result.output

    @patch("repo_evaluator.cli.RepoAnalyzer")
    @patch("repo_evaluator.cli.DockerValidator")
    @patch("repo_evaluator.cli.HealthScorer")
    def test_evaluate_default_output_is_json(self, mock_scorer_cls, mock_docker_cls, mock_analyzer_cls) -> None:
        mock_analyzer = MagicMock()
        mock_analyzer.analyze.return_value = _sample_report()
        mock_analyzer_cls.return_value = mock_analyzer

        mock_scorer = MagicMock()
        mock_scorer.score.return_value = HealthScore(value=85, breakdown={"readme": 15, "docker": 25, "tests": 25, "structure": 20, "python_files": 15})
        mock_scorer_cls.return_value = mock_scorer

        result = runner.invoke(app, ["evaluate", "https://github.com/example/repo"])
        assert result.exit_code == 0, result.output
        assert "\"repo_url\": \"https://github.com/example/repo\"" in result.output

    @patch("repo_evaluator.cli.RepoAnalyzer")
    def test_evaluate_error_exit_code(self, mock_analyzer_cls) -> None:
        mock_analyzer = MagicMock()
        mock_analyzer.analyze.side_effect = Exception("clone failed")
        mock_analyzer_cls.return_value = mock_analyzer

        result = runner.invoke(app, ["evaluate", "https://github.com/bad/url"])
        assert result.exit_code == 1
        assert "clone failed" in result.output or "Error" in result.output

    @patch("repo_evaluator.cli.RepoAnalyzer")
    @patch("repo_evaluator.cli.DockerValidator")
    @patch("repo_evaluator.cli.HealthScorer")
    def test_evaluate_invalid_output_format(self, mock_scorer_cls, mock_docker_cls, mock_analyzer_cls) -> None:
        mock_analyzer = MagicMock()
        mock_analyzer.analyze.return_value = _sample_report()
        mock_analyzer_cls.return_value = mock_analyzer

        result = runner.invoke(app, ["evaluate", "https://github.com/example/repo", "--output", "xml"])
        assert result.exit_code == 2
        assert "Invalid output format" in result.output
