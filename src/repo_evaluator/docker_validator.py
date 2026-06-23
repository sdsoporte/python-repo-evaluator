from __future__ import annotations

import subprocess
from pathlib import Path

from repo_evaluator.models import DockerResult


class DockerValidator:
    """Validates Docker readiness for a repository."""

    def validate(self, repo_path: Path) -> DockerResult:
        """Check if Dockerfile exists and attempt a docker build with 60s timeout."""
        dockerfile = repo_path / "Dockerfile"
        if not dockerfile.is_file():
            return DockerResult(present=False)

        try:
            subprocess.run(
                ["docker", "build", "."],
                cwd=repo_path,
                capture_output=True,
                text=True,
                timeout=60,
                check=True,
            )
            return DockerResult(present=True, buildable=True)
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as exc:
            if isinstance(exc, subprocess.TimeoutExpired):
                error = "Docker build timed out after 60s"
            elif isinstance(exc, subprocess.CalledProcessError):
                error = exc.stderr if exc.stderr else str(exc)
            else:
                error = str(exc)
            return DockerResult(present=True, buildable=False, error=error)
