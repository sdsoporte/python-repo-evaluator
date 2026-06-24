from __future__ import annotations

import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from git import Repo

from repo_evaluator.docker_validator import DockerValidator
from repo_evaluator.models import DockerResult, RepoReport, TestResult


class RepoAnalyzer:
    """Analyzes a remote Git repository and produces a RepoReport."""

    def analyze(
        self, repo_url: str, docker_validator: DockerValidator | None = None
    ) -> RepoReport:
        """Clone, inspect, and report on a repository."""
        temp_dir = self._clone(repo_url)
        try:
            language = self._detect_language(temp_dir)
            structure_summary = self._summarize_structure(temp_dir)
            key_files = self._detect_key_files(temp_dir)
            python_files = self._count_python_files(temp_dir)
            tests = self._detect_tests(temp_dir)
            collected_tests = self._collect_tests(temp_dir)
            docker = DockerResult(present=key_files["Dockerfile"])
            if docker_validator and docker.present:
                docker = docker_validator.validate(temp_dir)
            return RepoReport(
                repo_url=repo_url,
                language=language,
                structure_summary=structure_summary,
                key_files=key_files,
                python_files=python_files,
                tests=tests,
                collected_tests=collected_tests,
                docker=docker,
            )
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def _clone(self, repo_url: str) -> Path:
        """Clone repository into a temporary directory and return its path."""
        temp_dir = Path(tempfile.mkdtemp(prefix="repo_evaluator_"))
        Repo.clone_from(repo_url, temp_dir, depth=1)
        return temp_dir

    def _detect_language(self, repo_path: Path) -> str | None:
        """Detect primary language; returns 'Python' if .py files found."""
        if any(repo_path.rglob("*.py")):
            return "Python"
        return None

    def _summarize_structure(self, repo_path: Path) -> list[str]:
        """Return top-level directory names."""
        return sorted(
            [p.name for p in repo_path.iterdir() if p.is_dir() and not p.name.startswith(".")]
        )

    def _count_python_files(self, repo_path: Path) -> int:
        """Count Python files excluding hidden directories."""
        return len(
            [
                p
                for p in repo_path.rglob("*.py")
                if not any(part.startswith(".") for part in p.parts)
            ]
        )

    def _detect_tests(self, repo_path: Path) -> TestResult:
        """Detect test framework and count test files."""
        test_files = list(repo_path.rglob("test_*.py")) + list(repo_path.rglob("*_test.py"))
        count = len(test_files)
        if count > 0:
            return TestResult(framework="pytest", count=count)
        return TestResult()

    def _collect_tests(self, repo_path: Path) -> int:
        """Attempt to collect tests with pytest --collect-only."""
        try:
            result = subprocess.run(
                ["python", "-m", "pytest", "--collect-only", "-q"],
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=30,
            )
            if result.returncode != 0:
                return 0
            # pytest -q outputs one line per collected test/module; count non-empty lines
            lines = [line for line in result.stdout.splitlines() if line.strip()]
            # Filter out summary lines like "no tests ran"
            return len([line for line in lines if "test" in line.lower() or ".py" in line])
        except Exception:
            return 0

    def _detect_key_files(self, repo_path: Path) -> dict[str, bool]:
        """Check presence of key project files and directories."""
        return {
            "README": any(
                (repo_path / name).is_file()
                for name in ("README.md", "README.rst", "README.txt", "README")
            ),
            "Dockerfile": (repo_path / "Dockerfile").is_file(),
            "docker-compose": any(
                (repo_path / name).is_file()
                for name in ("docker-compose.yml", "docker-compose.yaml")
            ),
            "dependency_file": any(
                (repo_path / name).is_file()
                for name in ("requirements.txt", "pyproject.toml", "setup.py", "setup.cfg")
            ),
            "tests_directory": any(
                (repo_path / name).is_dir()
                for name in ("tests", "test")
            ),
        }
