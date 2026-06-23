from __future__ import annotations

from repo_evaluator.models import HealthScore, RepoReport


class HealthScorer:
    """Scores a repository based on a health rubric."""

    # Rubric weights
    WEIGHTS = {
        "readme": 15,
        "docker": 25,
        "tests": 25,
        "structure": 20,
        "python_files": 15,
    }

    def score(self, report: RepoReport) -> HealthScore:
        """Calculate health score from a RepoReport."""
        breakdown: dict[str, int] = {}

        # README: 15 if present
        breakdown["readme"] = self.WEIGHTS["readme"] if report.key_files.get("README") else 0

        # Docker: 25 if buildable, 10 if present but not buildable, 0 if absent
        if report.docker.buildable:
            breakdown["docker"] = self.WEIGHTS["docker"]
        elif report.docker.present:
            breakdown["docker"] = 10
        else:
            breakdown["docker"] = 0

        # Tests: 25 if framework and count > 0, else 0
        if report.tests.framework and (report.tests.count or 0) > 0:
            breakdown["tests"] = self.WEIGHTS["tests"]
        else:
            breakdown["tests"] = 0

        # Structure: 20 if at least 2 top-level dirs, 10 if 1, else 0
        structure_count = len(report.structure_summary)
        if structure_count >= 2:
            breakdown["structure"] = self.WEIGHTS["structure"]
        elif structure_count == 1:
            breakdown["structure"] = 10
        else:
            breakdown["structure"] = 0

        # Python files: 15 if >= 3 files, 10 if 1-2, else 0
        if report.python_files >= 3:
            breakdown["python_files"] = self.WEIGHTS["python_files"]
        elif report.python_files >= 1:
            breakdown["python_files"] = 10
        else:
            breakdown["python_files"] = 0

        total = sum(breakdown.values())
        return HealthScore(value=total, breakdown=breakdown)
