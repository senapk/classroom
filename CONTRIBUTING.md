# Contributing

This project is intentionally small.

## Local setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

## Guidelines

- Keep the CLI behavior predictable and explicit.
- Prefer tests with mocked GitHub CLI calls over tests that touch real repositories.
- Do not commit student lists, tokens, or private classroom data.
