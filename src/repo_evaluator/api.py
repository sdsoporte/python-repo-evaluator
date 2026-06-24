"""FastAPI router for repo evaluation."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, HttpUrl

from repo_evaluator.analyzer import RepoAnalyzer
from repo_evaluator.docker_validator import DockerValidator
from repo_evaluator.models import RepoReport
from repo_evaluator.scorer import HealthScorer


router = APIRouter()


class EvaluateRequest(BaseModel):
    """Request body for POST /evaluate."""

    repo_url: HttpUrl


class HealthResponse(BaseModel):
    """Response model for health endpoints."""

    status: str


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Return service health status."""
    return HealthResponse(status="ok")


@router.post("/evaluate", response_model=RepoReport)
async def evaluate(request: EvaluateRequest) -> RepoReport:
    """Evaluate a public GitHub repository and return a report."""
    repo_url_str = str(request.repo_url)
    if not repo_url_str.startswith("https://github.com/"):
        raise HTTPException(status_code=400, detail="Only public https://github.com/ URLs are supported.")

    try:
        analyzer = RepoAnalyzer()
        docker_validator = DockerValidator()
        report = analyzer.analyze(repo_url_str, docker_validator=docker_validator)
        scorer = HealthScorer()
        report.health_score = scorer.score(report)
        return report
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
