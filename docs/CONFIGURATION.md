# Configuration Reference

All configuration is via environment variables.

## Required

| Variable | Purpose |
|----------|---------|
| `MINERU_API_TOKEN` | MinerU API authentication token. Get from https://mineru.net |
| `LLM_API_KEY` | OpenAI-compatible API key for LLM calls |

## Optional

| Variable | Default | Purpose |
|----------|---------|---------|
| `MINERU_BASE_URL` | `https://mineru.net/api/v4` | MinerU API endpoint |
| `MINERU_MAX_PAGES` | `200` | Max pages per MinerU chunk |
| `MINERU_POLL_INTERVAL` | `5` | Initial poll interval (seconds) |
| `MINERU_POLL_MAX_INTERVAL` | `60` | Max poll interval (seconds) |
| `MINERU_TIMEOUT` | `1200` | Per-chunk timeout (seconds) |
| `LLM_BASE_URL` | `https://api.deepseek.com` | LLM API base URL |
| `LLM_MODEL` | `deepseek-chat` | Model name |
| `LLM_MAX_TOKENS` | `8192` | Max tokens for LLM calls |
| `MINERU_BOOK_DATA_DIR` | `./data/` | Output directory for knowledge bases |

## Example Configurations

### DeepSeek (recommended for Chinese content)

```bash
export MINERU_API_TOKEN="eyJ..."
export LLM_API_KEY="sk-..."
export LLM_BASE_URL="https://api.deepseek.com"
export LLM_MODEL="deepseek-chat"
```

### OpenAI

```bash
export MINERU_API_TOKEN="eyJ..."
export LLM_API_KEY="sk-..."
export LLM_BASE_URL="https://api.openai.com/v1"
export LLM_MODEL="gpt-4o"
```

### Reasoning Model (DeepSeek-V4)

```bash
export LLM_MODEL="deepseek-v4-flash"
export LLM_MAX_TOKENS="16384"  # Reasoning models need higher budget
```
