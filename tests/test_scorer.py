from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from repo_evaluator.models import DockerResult, HealthScore, RepoReport, TestResult


class TestHealthScorer:
    """Tests for HealthScorer rubric math."""

    # RED: test_perfect_repo
    def test_perfect_repo(self) -> None:
        """A repo with everything gets 100."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/perfect",
            language="Python",
            structure_summary=["src", "tests", "docs"],
            key_files={"README": True, "Dockerfile": True, "docker-compose": True},
            python_files=10,
            tests=TestResult(framework="pytest", count=5),
            docker=DockerResult(present=True, buildable=True),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert isinstance(score, HealthScore)
        assert score.value == 100
        assert score.breakdown["readme"] == 15
        assert score.breakdown["docker"] == 25
        assert score.breakdown["tests"] == 25
        assert score.breakdown["structure"] == 20
        assert score.breakdown["python_files"] == 15

    # RED: test_minimal_repo
    def test_minimal_repo(self) -> None:
        """A repo with only README gets partial score."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/minimal",
            language="Python",
            structure_summary=["src"],
            key_files={"README": True, "Dockerfile": False, "docker-compose": False},
            python_files=1,
            tests=TestResult(),
            docker=DockerResult(present=False),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert score.value < 100
        assert score.breakdown["readme"] == 15
        assert score.breakdown["docker"] == 0
        assert score.breakdown["tests"] == 0

    # RED: test_empty_repo
    def test_empty_repo(self) -> None:
        """A completely empty repo gets 0."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/empty",
            language=None,
            structure_summary=[],
            key_files={"README": False, "Dockerfile": False, "docker-compose": False},
            python_files=0,
            tests=TestResult(),
            docker=DockerResult(present=False),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert score.value == 0
        assert all(v == 0 for v in score.breakdown.values())

    # TRIANGULATE: single directory structure gets 10
    def test_single_dir_structure(self) -> None:
        """A repo with exactly one top-level dir gets 10 for structure."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/single-dir",
            language="Python",
            structure_summary=["src"],
            key_files={"README": True, "Dockerfile": False, "docker-compose": False},
            python_files=1,
            tests=TestResult(),
            docker=DockerResult(present=False),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert score.breakdown["structure"] == 10
        assert score.breakdown["python_files"] == 10

    # TRIANGULATE: docker present but not buildable gets 10
    def test_docker_present_not_buildable(self) -> None:
        """Docker present but failing build gives 10 points."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/bad-docker",
            language="Python",
            structure_summary=["src", "tests"],
            key_files={"README": True, "Dockerfile": True, "docker-compose": False},
            python_files=3,
            tests=TestResult(framework="pytest", count=2),
            docker=DockerResult(present=True, buildable=False, error="bad base image"),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert score.breakdown["docker"] == 10
        assert score.value == 85  # 15+10+25+20+15
