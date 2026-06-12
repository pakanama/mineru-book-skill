# Changelog

## [0.1.0] — 2026-06-12

### Added
- Initial release
- PDF knowledge base builder using MinerU API (split, parse, merge, analyze, export)
- Two-stage query pipeline (TOC matching → full chapter reading → answer)
- Click-based CLI with `build`, `query`, and `config` commands
- pip-installable package with `pyproject.toml`
- Support for any OpenAI-compatible LLM (env-var configured)
- SKILL.md for Claude Code / agent skills integration
- CI/CD with GitHub Actions (test, lint, build, SKILL.md validation)
- Bilingual documentation (English and Chinese)
- Dependency checker and SKILL.md validator tools
