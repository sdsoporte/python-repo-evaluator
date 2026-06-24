from __future__ import annotations

from enum import Enum
from pathlib import Path

from pydantic import BaseModel, Field, HttpUrl


class OutputFormat(str, Enum):
    """Supported output formats for evaluation reports."""

    json = "json"
    markdown = "markdown"


class DockerResult(BaseModel):
    """Result of Docker validation for a repository."""

    present: bool
    buildable: bool | None = None
    error: str | None = None


class TestResult(BaseModel):
    """Result of test detection for a repository."""

    __test__ = False  # Tell pytest not to collect this as a test class.
    framework: str | None = None
    count: int | None = None
    error: str | None = None


class HealthScore(BaseModel):
    """Health score with breakdown by category."""

    value: int = Field(..., ge=0, le=100)
    breakdown: dict[str, int]


class RepoReport(BaseModel):
    """Full evaluation report for a repository."""

    repo_url: HttpUrl
    language: str | None = None
    structure_summary: list[str] = []
    key_files: dict[str, bool] = {}
    python_files: int = 0
    tests: TestResult = TestResult()
    collected_tests: int = 0
    docker: DockerResult = DockerResult(present=False)
    health_score: HealthScore = HealthScore(value=0, breakdown={})
