"""Tests for repo_evaluator.api and main."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient

from repo_evaluator.main import app


client = TestClient(app)


@pytest.fixture
def sample_report():
    from repo_evaluator.models import DockerResult, HealthScore, RepoReport, TestResult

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


class TestHealth:
    """Tests for the health endpoint."""

    def test_health_returns_ok(self) -> None:
        response = client.get("/api/v1/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestEvaluate:
    """Tests for the evaluate endpoint."""

    @patch("repo_evaluator.api.RepoAnalyzer")
    @patch("repo_evaluator.api.DockerValidator")
    @patch("repo_evaluator.api.HealthScorer")
    def test_evaluate_returns_report(self, mock_scorer_cls, mock_docker_cls, mock_analyzer_cls, sample_report) -> None:
        mock_analyzer = MagicMock()
        mock_analyzer.analyze.return_value = sample_report
        mock_analyzer_cls.return_value = mock_analyzer

        mock_scorer = MagicMock()
        mock_scorer.score.return_value = sample_report.health_score
        mock_scorer_cls.return_value = mock_scorer

        response = client.post("/api/v1/evaluate", json={"repo_url": "https://github.com/example/repo"})
        assert response.status_code == 200
        data = response.json()
        assert data["repo_url"] == "https://github.com/example/repo"
        assert data["language"] == "Python"
        assert data["health_score"]["value"] == 85

    def test_evaluate_rejects_non_github_url(self) -> None:
        response = client.post("/api/v1/evaluate", json={"repo_url": "https://gitlab.com/example/repo"})
        assert response.status_code == 400
        assert "Only public https://github.com/ URLs are supported" in response.json()["detail"]

    def test_evaluate_rejects_invalid_url(self) -> None:
        response = client.post("/api/v1/evaluate", json={"repo_url": "not-a-url"})
        assert response.status_code == 422

    @patch("repo_evaluator.api.RepoAnalyzer")
    def test_evaluate_handles_analyzer_error(self, mock_analyzer_cls) -> None:
        mock_analyzer = MagicMock()
        mock_analyzer.analyze.side_effect = Exception("clone failed")
        mock_analyzer_cls.return_value = mock_analyzer

        response = client.post("/api/v1/evaluate", json={"repo_url": "https://github.com/example/repo"})
        assert response.status_code == 500
        assert "clone failed" in response.json()["detail"]
