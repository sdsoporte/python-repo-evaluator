from __future__ import annotations

import pytest
from pydantic import ValidationError

from repo_evaluator.models import (
    DockerResult,
    HealthScore,
    OutputFormat,
    RepoReport,
    TestResult,
)


class TestOutputFormat:
    def test_json_value(self) -> None:
        assert OutputFormat.json == "json"

    def test_markdown_value(self) -> None:
        assert OutputFormat.markdown == "markdown"


class TestDockerResult:
    def test_defaults(self) -> None:
        result = DockerResult(present=True)
        assert result.present is True
        assert result.buildable is None
        assert result.error is None

    def test_full_fields(self) -> None:
        result = DockerResult(present=True, buildable=True, error=None)
        assert result.present is True
        assert result.buildable is True


class TestTestResult:
    def test_defaults(self) -> None:
        result = TestResult()
        assert result.framework is None
        assert result.count is None
        assert result.error is None

    def test_with_values(self) -> None:
        result = TestResult(framework="pytest", count=5)
        assert result.framework == "pytest"
        assert result.count == 5


class TestHealthScore:
    def test_valid_score(self) -> None:
        score = HealthScore(value=75, breakdown={"readme": 15, "tests": 20})
        assert score.value == 75
        assert score.breakdown == {"readme": 15, "tests": 20}

    def test_score_below_zero_raises(self) -> None:
        with pytest.raises(ValidationError):
            HealthScore(value=-1, breakdown={})

    def test_score_above_100_raises(self) -> None:
        with pytest.raises(ValidationError):
            HealthScore(value=101, breakdown={})


class TestRepoReport:
    def test_minimal_report(self) -> None:
        report = RepoReport(repo_url="https://github.com/example/repo")
        assert str(report.repo_url) == "https://github.com/example/repo"
        assert report.language is None
        assert report.structure_summary == []
        assert report.key_files == {}
        assert report.python_files == 0

    def test_invalid_url_raises(self) -> None:
        with pytest.raises(ValidationError):
            RepoReport(repo_url="not-a-url")

    def test_full_report(self) -> None:
        report = RepoReport(
            repo_url="https://github.com/example/repo",
            language="Python",
            structure_summary=["src", "tests"],
            key_files={"README": True, "Dockerfile": True},
            python_files=3,
            tests=TestResult(framework="pytest", count=5),
            docker=DockerResult(present=True, buildable=True),
            health_score=HealthScore(value=85, breakdown={"readme": 15}),
        )
        assert report.language == "Python"
        assert report.python_files == 3
        assert report.tests.framework == "pytest"
        assert report.docker.present is True
        assert report.health_score.value == 85
