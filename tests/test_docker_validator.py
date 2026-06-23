from __future__ import annotations

from pathlib import Path
from subprocess import CalledProcessError, TimeoutExpired
from unittest.mock import MagicMock, patch

import pytest

from repo_evaluator.models import DockerResult


class TestDockerValidator:
    """Tests for DockerValidator with mocked subprocess."""

    # RED: test_validate_success
    @patch("repo_evaluator.docker_validator.subprocess.run")
    @patch("pathlib.Path.is_file", return_value=True)
    def test_validate_success(self, mock_is_file: MagicMock, mock_run: MagicMock) -> None:
        """Docker build succeeds = present=True, buildable=True, no error."""
        from repo_evaluator.docker_validator import DockerValidator

        mock_run.return_value = MagicMock(returncode=0, stdout="build ok", stderr="")
        validator = DockerValidator()
        result = validator.validate(Path("/fake/repo"))
        assert isinstance(result, DockerResult)
        assert result.present is True
        assert result.buildable is True
        assert result.error is None

    # RED: test_validate_failure
    @patch("repo_evaluator.docker_validator.subprocess.run")
    @patch("pathlib.Path.is_file", return_value=True)
    def test_validate_failure(self, mock_is_file: MagicMock, mock_run: MagicMock) -> None:
        """Docker build fails = present=True, buildable=False, error set."""
        from repo_evaluator.docker_validator import DockerValidator

        mock_run.side_effect = CalledProcessError(
            returncode=1, cmd=["docker", "build", "."], output="", stderr="build failed"
        )
        validator = DockerValidator()
        result = validator.validate(Path("/fake/repo"))
        assert result.present is True
        assert result.buildable is False
        assert result.error is not None
        assert "build failed" in result.error

    # RED: test_validate_timeout
    @patch("repo_evaluator.docker_validator.subprocess.run")
    @patch("pathlib.Path.is_file", return_value=True)
    def test_validate_timeout(self, mock_is_file: MagicMock, mock_run: MagicMock) -> None:
        """Docker build timeout = present=True, buildable=False, error mentions timeout."""
        from repo_evaluator.docker_validator import DockerValidator

        mock_run.side_effect = TimeoutExpired(cmd=["docker", "build", "."], timeout=60)
        validator = DockerValidator()
        result = validator.validate(Path("/fake/repo"))
        assert result.present is True
        assert result.buildable is False
        assert result.error is not None
        assert "timed out" in result.error.lower()

    # RED: test_validate_no_dockerfile
    def test_validate_no_dockerfile(self) -> None:
        """No Dockerfile = present=False, buildable=None, no error."""
        from repo_evaluator.docker_validator import DockerValidator

        validator = DockerValidator()
        result = validator.validate(Path("/nonexistent"))
        assert result.present is False
        assert result.buildable is None
        assert result.error is None

    # TRIANGULATE: generic OSError (e.g., permission denied)
    @patch("repo_evaluator.docker_validator.subprocess.run")
    @patch("pathlib.Path.is_file", return_value=True)
    def test_validate_generic_error(self, mock_is_file: MagicMock, mock_run: MagicMock) -> None:
        """Unexpected OSError = present=True, buildable=False, error set."""
        from repo_evaluator.docker_validator import DockerValidator

        mock_run.side_effect = OSError("permission denied")
        validator = DockerValidator()
        result = validator.validate(Path("/fake/repo"))
        assert result.present is True
        assert result.buildable is False
        assert result.error is not None
        assert "permission denied" in result.error

    # TRIANGULATE: success with stderr warnings
    @patch("repo_evaluator.docker_validator.subprocess.run")
    @patch("pathlib.Path.is_file", return_value=True)
    def test_validate_success_with_stderr(self, mock_is_file: MagicMock, mock_run: MagicMock) -> None:
        """Docker build succeeds even with stderr warnings."""
        from repo_evaluator.docker_validator import DockerValidator

        mock_run.return_value = MagicMock(returncode=0, stdout="build ok", stderr="deprecated")
        validator = DockerValidator()
        result = validator.validate(Path("/fake/repo"))
        assert result.present is True
        assert result.buildable is True
        assert result.error is None
