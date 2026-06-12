# Security

## Reporting

Report vulnerabilities via GitHub private vulnerability reporting:
https://github.com/pakanama/mineru-book-skill/security/advisories

## Design

- **No telemetry** — This tool runs locally and makes no outbound calls except to the configured MinerU and LLM APIs
- **API keys** — Stored only in environment variables, never in config files or persisted to disk
- **Data locality** — All output is written to your local filesystem (`./data/` by default)

## Processing Documents

Only process documents you have legal rights to. This tool extracts and stores the full text of provided documents on your local machine.
