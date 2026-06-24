from __future__ import annotations

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from repo_evaluator.models import DockerResult, HealthScore, RepoReport, TestResult


class TestHealthScorer:
    """Tests for HealthScorer rubric math using the 8-component spec rubric."""

    def _base_key_files(self, **overrides) -> dict[str, bool]:
        return {
            "README": False,
            "Dockerfile": False,
            "docker-compose": False,
            "dependency_file": False,
            "tests_directory": False,
            **overrides,
        }

    def test_perfect_repo(self) -> None:
        """A repo meeting all eight conditions gets 100."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/perfect",
            language="Python",
            structure_summary=["src", "tests", "docs"],
            key_files=self._base_key_files(
                README=True,
                Dockerfile=True,
                **{"docker-compose": True},
                dependency_file=True,
                tests_directory=True,
            ),
            python_files=10,
            tests=TestResult(framework="pytest", count=5),
            collected_tests=5,
            docker=DockerResult(present=True, buildable=True),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert isinstance(score, HealthScore)
        assert score.value == 100
        assert score.breakdown["readme"] == 15
        assert score.breakdown["dockerfile"] == 15
        assert score.breakdown["docker_compose"] == 10
        assert score.breakdown["dependency_file"] == 10
        assert score.breakdown["tests_directory"] == 10
        assert score.breakdown["python_files"] == 10
        assert score.breakdown["collected_tests"] == 15
        assert score.breakdown["docker_build"] == 15

    def test_minimal_repo(self) -> None:
        """A repo with only README.md and one .py file gets 25 points."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/minimal",
            language="Python",
            structure_summary=["src"],
            key_files=self._base_key_files(README=True),
            python_files=1,
            tests=TestResult(),
            collected_tests=0,
            docker=DockerResult(present=False),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert score.value == 25
        assert score.breakdown["readme"] == 15
        assert score.breakdown["python_files"] == 10
        assert all(
            score.breakdown[k] == 0
            for k in ("dockerfile", "docker_compose", "dependency_file", "tests_directory", "collected_tests", "docker_build")
        )

    def test_empty_repo(self) -> None:
        """A completely empty repo gets 0."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/empty",
            language=None,
            structure_summary=[],
            key_files=self._base_key_files(),
            python_files=0,
            tests=TestResult(),
            collected_tests=0,
            docker=DockerResult(present=False),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert score.value == 0
        assert all(v == 0 for v in score.breakdown.values())

    def test_partial_repo_no_docker_no_tests(self) -> None:
        """README, pyproject.toml, and 5 Python files gives 45 points."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/partial",
            language="Python",
            structure_summary=["src"],
            key_files=self._base_key_files(README=True, dependency_file=True, tests_directory=True),
            python_files=5,
            tests=TestResult(),
            collected_tests=0,
            docker=DockerResult(present=False),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert score.value == 45
        assert score.breakdown["readme"] == 15
        assert score.breakdown["dependency_file"] == 10
        assert score.breakdown["python_files"] == 10

    def test_docker_build_success(self) -> None:
        """Docker build success awards full docker_build points."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/good-docker",
            language="Python",
            structure_summary=["src", "tests"],
            key_files=self._base_key_files(Dockerfile=True),
            python_files=3,
            tests=TestResult(framework="pytest", count=2),
            collected_tests=2,
            docker=DockerResult(present=True, buildable=True),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert score.breakdown["docker_build"] == 15
        assert score.breakdown["dockerfile"] == 15

    def test_docker_present_but_not_buildable(self) -> None:
        """Dockerfile present but build fails gives dockerfile points but not docker_build."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/bad-docker",
            language="Python",
            structure_summary=["src", "tests"],
            key_files=self._base_key_files(Dockerfile=True),
            python_files=3,
            tests=TestResult(framework="pytest", count=2),
            collected_tests=2,
            docker=DockerResult(present=True, buildable=False, error="bad base image"),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert score.breakdown["dockerfile"] == 15
        assert score.breakdown["docker_build"] == 0

    def test_tests_directory_without_collected_tests(self) -> None:
        """Tests directory present but no collected tests awards tests_directory only."""
        from repo_evaluator.scorer import HealthScorer

        report = RepoReport(
            repo_url="https://github.com/example/tests-dir",
            language="Python",
            structure_summary=["src", "tests"],
            key_files=self._base_key_files(tests_directory=True),
            python_files=3,
            tests=TestResult(framework="pytest", count=2),
            collected_tests=0,
            docker=DockerResult(present=False),
        )
        scorer = HealthScorer()
        score = scorer.score(report)
        assert score.breakdown["tests_directory"] == 10
        assert score.breakdown["collected_tests"] == 0
