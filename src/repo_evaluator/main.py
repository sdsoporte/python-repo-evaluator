"""FastAPI application for repo-evaluator."""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from repo_evaluator.api import router


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    application = FastAPI(
        title="python-repo-evaluator",
        description="Evaluate Python repositories for health, structure, and Docker readiness.",
        version="0.1.0",
    )
    application.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(status_code=500, content={"detail": str(exc)})

    @application.get("/health")
    async def health() -> dict[str, str]:
        """Root health check endpoint."""
        return {"status": "ok"}

    application.include_router(router, prefix="/api/v1")
    return application


app = create_app()
