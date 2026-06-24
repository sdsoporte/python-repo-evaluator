# python-repo-evaluator

Evaluate Python repositories for health, structure, and Docker readiness.

## Features

- **Repository Analysis**: Clone and inspect any public GitHub repository.
- **Health Scoring**: Automated scoring based on README, Dockerfile, tests, structure, and Python files.
- **Docker Validation**: Detects `Dockerfile` presence and attempts a build to verify it works.
- **CLI Tool**: Run evaluations from the terminal with JSON or Markdown output.
- **REST API**: FastAPI-based HTTP API for programmatic access.
- **CI/CD Ready**: GitHub Actions workflow included for automated testing and Docker validation.

## Install

Requires Python 3.12+.

```bash
pip install -e ".[dev]"
```

## Usage

### CLI

```bash
# Evaluate a repo and output JSON (default)
repo-eval evaluate https://github.com/example/repo --output json

# Evaluate a repo and output Markdown
repo-eval evaluate https://github.com/example/repo --output markdown
```

### API

```bash
# Start the server
uvicorn repo_evaluator.main:app --reload --host 0.0.0.0 --port 8000
```

Then POST to `http://localhost:8000/api/v1/evaluate` with:

```json
{
  "repo_url": "https://github.com/example/repo"
}
```

Health check: `GET http://localhost:8000/api/v1/health`

### Docker

```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build manually
docker build -t repo-evaluator .
docker run -p 8000:8000 repo-evaluator
```

## Scoring Rubric

| Category | Weight | Criteria |
|----------|--------|----------|
| README | 15 | `README.md` (or `.rst`, `.txt`) present |
| Docker | 25 | `Dockerfile` present and buildable |
| Tests | 25 | Test framework detected and test files > 0 |
| Structure | 20 | At least 2 top-level directories |
| Python Files | 15 | >= 3 Python files in the repo |

**Max score: 100**

## Development

```bash
# Run tests with coverage
pytest

# Run linting
ruff check .

# Run type checking
mypy src/repo_evaluator
```

## Environment Variables

Copy `.env.example` to `.env` and adjust as needed:

```bash
cp .env.example .env
```

| Variable | Description | Default |
|----------|-------------|---------|
| `REPO_EVALUATOR_HOST` | API bind host | `0.0.0.0` |
| `REPO_EVALUATOR_PORT` | API bind port | `8000` |
| `REPO_EVALUATOR_LOG_LEVEL` | Logging level | `info` |

## CI/CD

This project includes a GitHub Actions workflow (`.github/workflows/ci.yml`) that:

1. Runs the test suite with pytest and enforces 70% coverage.
2. Validates the Docker image builds successfully.
3. Runs linting with ruff.

## Project Structure

```
python-repo-evaluator/
├── src/repo_evaluator/      # Source code
│   ├── __init__.py
│   ├── analyzer.py          # Repository analysis
│   ├── api.py               # FastAPI routes
│   ├── cli.py               # Typer CLI
│   ├── docker_validator.py  # Docker build validation
│   ├── formatters.py        # JSON / Markdown output
│   ├── main.py              # FastAPI app factory
│   ├── models.py            # Pydantic models
│   └── scorer.py            # Health scoring logic
├── tests/                   # Test suite (pytest)
├── scripts/
│   └── run-local.sh         # Local API startup helper
├── .github/workflows/
│   └── ci.yml               # GitHub Actions CI
├── Dockerfile               # Multi-stage Python 3.12 build
├── docker-compose.yml       # Local orchestration
├── .env.example             # Environment template
├── pyproject.toml           # Project config & dependencies
└── README.md                # This file
```

## License

MIT
