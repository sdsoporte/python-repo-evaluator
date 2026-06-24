"""Tests for repo_evaluator.formatters."""

from __future__ import annotations

import json

import pytest

from repo_evaluator.formatters import to_json, to_markdown
from repo_evaluator.models import DockerResult, HealthScore, RepoReport, TestResult


def _sample_report() -> RepoReport:
    """Return a sample report for formatter tests."""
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


class TestToJson:
    """Tests for to_json formatter."""

    def test_returns_valid_json_string(self) -> None:
        report = _sample_report()
        result = to_json(report)
        assert isinstance(result, str)
        parsed = json.loads(result)
        assert parsed["repo_url"] == "https://github.com/example/repo"

    def test_includes_all_fields(self) -> None:
        report = _sample_report()
        result = to_json(report)
        parsed = json.loads(result)
        assert parsed["language"] == "Python"
        assert parsed["structure_summary"] == ["src", "tests"]
        assert parsed["key_files"]["README"] is True
        assert parsed["python_files"] == 5
        assert parsed["tests"]["framework"] == "pytest"
        assert parsed["docker"]["present"] is True
        assert parsed["health_score"]["value"] == 85

    def test_empty_report(self) -> None:
        report = RepoReport(repo_url="https://github.com/example/empty")
        result = to_json(report)
        parsed = json.loads(result)
        assert parsed["repo_url"] == "https://github.com/example/empty"
        assert parsed["language"] is None
        assert parsed["structure_summary"] == []
        assert parsed["python_files"] == 0


class TestToMarkdown:
    """Tests for to_markdown formatter."""

    def test_contains_repo_url(self) -> None:
        report = _sample_report()
        result = to_markdown(report)
        assert "https://github.com/example/repo" in result

    def test_contains_language(self) -> None:
        report = _sample_report()
        result = to_markdown(report)
        assert "Python" in result

    def test_contains_structure_summary(self) -> None:
        report = _sample_report()
        result = to_markdown(report)
        assert "src" in result
        assert "tests" in result

    def test_contains_key_files(self) -> None:
        report = _sample_report()
        result = to_markdown(report)
        assert "README" in result
        assert "Dockerfile" in result

    def test_contains_python_files_count(self) -> None:
        report = _sample_report()
        result = to_markdown(report)
        assert "5" in result

    def test_contains_test_info(self) -> None:
        report = _sample_report()
        result = to_markdown(report)
        assert "pytest" in result
        assert "3" in result

    def test_contains_docker_info(self) -> None:
        report = _sample_report()
        result = to_markdown(report)
        assert "Docker" in result or "docker" in result

    def test_contains_health_score(self) -> None:
        report = _sample_report()
        result = to_markdown(report)
        assert "85" in result

    def test_empty_report(self) -> None:
        report = RepoReport(repo_url="https://github.com/example/empty")
        result = to_markdown(report)
        assert "https://github.com/example/empty" in result
        assert isinstance(result, str)
