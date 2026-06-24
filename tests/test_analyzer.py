from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from repo_evaluator.analyzer import RepoAnalyzer
from repo_evaluator.models import RepoReport


class TestRepoAnalyzer:
    """Tests for RepoAnalyzer using mocked git and filesystem."""

    @pytest.fixture(autouse=True)
    def patch_collect_tests(self):
        """Avoid running real pytest collection in analyzer tests."""
        with patch.object(RepoAnalyzer, "_collect_tests", return_value=1):
            yield

    @pytest.fixture
    def sample_repo_path(self) -> Path:
        return Path(__file__).parent / "fixtures" / "sample_repo"

    def _mock_clone_with_fixture(self, mock_repo_class: MagicMock, sample_repo_path: Path) -> None:
        """Side effect: copy fixture into the temp directory that RepoAnalyzer creates."""
        def clone_side_effect(url: str, to_path: str, **kwargs) -> MagicMock:
            shutil.copytree(sample_repo_path, to_path, dirs_exist_ok=True)
            return MagicMock()
        mock_repo_class.clone_from.side_effect = clone_side_effect

    # RED: test_clone_and_analyze_basic
    @patch("repo_evaluator.analyzer.Repo")
    def test_clone_and_analyze_basic(self, mock_repo_class: MagicMock, sample_repo_path: Path) -> None:
        """RepoAnalyzer.analyze returns a RepoReport with detected language and structure."""
        from repo_evaluator.analyzer import RepoAnalyzer

        self._mock_clone_with_fixture(mock_repo_class, sample_repo_path)

        analyzer = RepoAnalyzer()
        url = "https://github.com/example/sample-repo"

        # Act
        report = analyzer.analyze(url)

        # Assert
        assert isinstance(report, RepoReport)
        assert str(report.repo_url) == url
        mock_repo_class.clone_from.assert_called_once()

    # RED: test_detect_language_python
    @patch("repo_evaluator.analyzer.Repo")
    def test_detect_language_python(self, mock_repo_class: MagicMock, sample_repo_path: Path) -> None:
        """Language is detected as Python when .py files exist."""
        from repo_evaluator.analyzer import RepoAnalyzer

        self._mock_clone_with_fixture(mock_repo_class, sample_repo_path)
        analyzer = RepoAnalyzer()
        url = "https://github.com/example/sample-repo"

        report = analyzer.analyze(url)
        assert report.language == "Python"

    # RED: test_summarize_structure
    @patch("repo_evaluator.analyzer.Repo")
    def test_summarize_structure(self, mock_repo_class: MagicMock, sample_repo_path: Path) -> None:
        """Structure summary includes top-level directories."""
        from repo_evaluator.analyzer import RepoAnalyzer

        self._mock_clone_with_fixture(mock_repo_class, sample_repo_path)
        analyzer = RepoAnalyzer()
        url = "https://github.com/example/sample-repo"

        report = analyzer.analyze(url)
        assert "src" in report.structure_summary
        assert "tests" in report.structure_summary

    # RED: test_detect_key_files
    @patch("repo_evaluator.analyzer.Repo")
    def test_detect_key_files(self, mock_repo_class: MagicMock, sample_repo_path: Path) -> None:
        """Key files detection marks README and Dockerfile present."""
        from repo_evaluator.analyzer import RepoAnalyzer

        self._mock_clone_with_fixture(mock_repo_class, sample_repo_path)
        analyzer = RepoAnalyzer()
        url = "https://github.com/example/sample-repo"

        report = analyzer.analyze(url)
        assert report.key_files.get("README") is True
        assert report.key_files.get("Dockerfile") is True
        assert report.key_files.get("docker-compose") is True

    # RED: test_count_python_files
    @patch("repo_evaluator.analyzer.Repo")
    def test_count_python_files(self, mock_repo_class: MagicMock, sample_repo_path: Path) -> None:
        """Python file count is accurate for the fixture repo."""
        from repo_evaluator.analyzer import RepoAnalyzer

        self._mock_clone_with_fixture(mock_repo_class, sample_repo_path)
        analyzer = RepoAnalyzer()
        url = "https://github.com/example/sample-repo"

        report = analyzer.analyze(url)
        assert report.python_files >= 1

    # RED: test_detect_tests
    @patch("repo_evaluator.analyzer.Repo")
    def test_detect_tests(self, mock_repo_class: MagicMock, sample_repo_path: Path) -> None:
        """Test detection finds pytest framework and counts test files."""
        from repo_evaluator.analyzer import RepoAnalyzer

        self._mock_clone_with_fixture(mock_repo_class, sample_repo_path)
        analyzer = RepoAnalyzer()
        url = "https://github.com/example/sample-repo"

        report = analyzer.analyze(url)
        assert report.tests.framework == "pytest"
        assert report.tests.count is not None
        assert report.tests.count >= 1

    # TRIANGULATE: non-Python repo returns None language
    @patch("repo_evaluator.analyzer.Repo")
    def test_non_python_repo(self, mock_repo_class: MagicMock) -> None:
        """Language is None when no .py files exist."""
        from repo_evaluator.analyzer import RepoAnalyzer

        def clone_no_python(url: str, to_path: str, **kwargs) -> MagicMock:
            Path(to_path).mkdir(parents=True, exist_ok=True)
            (Path(to_path) / "README.md").write_text("# JS Repo")
            return MagicMock()

        mock_repo_class.clone_from.side_effect = clone_no_python
        analyzer = RepoAnalyzer()
        report = analyzer.analyze("https://github.com/example/js-repo")
        assert report.language is None

    # TRIANGULATE: repo with no tests returns empty TestResult
    @patch("repo_evaluator.analyzer.Repo")
    def test_no_tests_detected(self, mock_repo_class: MagicMock) -> None:
        """TestResult is empty when no test files exist."""
        from repo_evaluator.analyzer import RepoAnalyzer

        def clone_no_tests(url: str, to_path: str, **kwargs) -> MagicMock:
            Path(to_path).mkdir(parents=True, exist_ok=True)
            (Path(to_path) / "app.py").write_text("print(1)")
            return MagicMock()

        mock_repo_class.clone_from.side_effect = clone_no_tests
        analyzer = RepoAnalyzer()
        report = analyzer.analyze("https://github.com/example/no-tests")
        assert report.tests.framework is None
        assert report.tests.count is None

    # RED: test_clone_failure
    @patch("repo_evaluator.analyzer.Repo")
    def test_clone_failure(self, mock_repo_class: MagicMock) -> None:
        """Clone failure raises an exception."""
        from repo_evaluator.analyzer import RepoAnalyzer

        mock_repo_class.clone_from.side_effect = Exception("clone failed")
        analyzer = RepoAnalyzer()
        url = "https://github.com/example/bad-repo"

        with pytest.raises(Exception, match="clone failed"):
            analyzer.analyze(url)

