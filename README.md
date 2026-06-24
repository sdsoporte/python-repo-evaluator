# python-repo-evaluator

Evaluate Python repositories for health, structure, and Docker readiness.

## Install

```bash
pip install -e ".[dev]"
```

## Usage

### CLI

```bash
repo-eval evaluate https://github.com/example/repo --output json
```

### API

```bash
uvicorn repo_evaluator.main:app --reload
```

Then POST to `/evaluate` with `{"repo_url": "https://github.com/example/repo"}`.

## Scoring Rubric

| Category | Weight |
|----------|--------|
| README | 15 |
| Dockerfile | 15 |
| Tests | 20 |
| Python files | 10 |
| Docker build | 20 |
| Structure | 20 |

## License

MIT
