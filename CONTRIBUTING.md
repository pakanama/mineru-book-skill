# Contributing

## Setup

```bash
git clone https://github.com/pakanama/mineru-book-skill
cd mineru-book-skill
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -e ".[dev]"
```

## Development

```bash
# Run tests
pytest tests/ -q

# Lint
ruff check src/ tests/

# Build package
python -m build
```

## Pull Request Checklist

- [ ] Tests pass (`pytest tests/ -q`)
- [ ] Lint passes (`ruff check src/ tests/`)
- [ ] SKILL.md validates (`python tools/validate_skill.py SKILL.md`)
- [ ] One focused change per PR
- [ ] Descriptive commit messages

## Release

1. Update version in `pyproject.toml` and `src/mineru_book_skill/__init__.py`
2. Update `CHANGELOG.md`
3. Tag: `git tag v0.1.0`
4. Build: `python -m build`
5. Publish: `twine upload dist/*`
