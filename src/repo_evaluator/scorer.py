from __future__ import annotations

from repo_evaluator.models import HealthScore, RepoReport


class HealthScorer:
    """Scores a repository based on the documented 8-component health rubric."""

    # Rubric weights — must sum to 100
    WEIGHTS = {
        "readme": 15,
        "dockerfile": 15,
        "docker_compose": 10,
        "dependency_file": 10,
        "tests_directory": 10,
        "python_files": 10,
        "collected_tests": 15,
        "docker_build": 15,
    }

    def score(self, report: RepoReport) -> HealthScore:
        """Calculate health score from a RepoReport."""
        breakdown: dict[str, int] = {}

        # README present: 15
        breakdown["readme"] = (
            self.WEIGHTS["readme"] if report.key_files.get("README") else 0
        )

        # Dockerfile present: 15
        breakdown["dockerfile"] = (
            self.WEIGHTS["dockerfile"] if report.key_files.get("Dockerfile") else 0
        )

        # docker-compose present: 10
        breakdown["docker_compose"] = (
            self.WEIGHTS["docker_compose"]
            if report.key_files.get("docker-compose")
            else 0
        )

        # Dependency file present: 10
        breakdown["dependency_file"] = (
            self.WEIGHTS["dependency_file"]
            if report.key_files.get("dependency_file")
            else 0
        )

        # Tests directory present: 10
        breakdown["tests_directory"] = (
            self.WEIGHTS["tests_directory"]
            if report.key_files.get("tests_directory")
            else 0
        )

        # Python files > 0: 10
        breakdown["python_files"] = (
            self.WEIGHTS["python_files"] if report.python_files > 0 else 0
        )

        # Tests collected > 0: 15
        breakdown["collected_tests"] = (
            self.WEIGHTS["collected_tests"] if report.collected_tests > 0 else 0
        )

        # Docker build success: 15
        if report.docker.buildable:
            breakdown["docker_build"] = self.WEIGHTS["docker_build"]
        else:
            breakdown["docker_build"] = 0

        total = sum(breakdown.values())
        return HealthScore(value=total, breakdown=breakdown)
