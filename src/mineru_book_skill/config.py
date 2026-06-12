"""Configuration via environment variables. No hardcoded defaults for sensitive values.

Required variables raise ValueError only when *accessed* (not at import time),
so CLI help and other non-build commands work without tokens set.
"""

import os


class _Required:
    """Lazy required env var — raises only on access, not import."""

    def __init__(self, key: str):
        object.__setattr__(self, "_key", key)

    def __str__(self) -> str:
        return self.get()

    def __repr__(self) -> str:
        return self.get()

    def __bool__(self) -> bool:
        return bool(self.get())

    def __eq__(self, other):
        return self.get() == other

    def __hash__(self):
        return hash(self.get())

    def get(self) -> str:
        value = os.environ.get(self._key, "")
        if not value:
            raise ValueError(
                f"Environment variable {self._key} is required but not set.\n"
                f"  export {self._key}=\"your-value\""
            )
        return value


# ===== MinerU API =====
_MINERU_TOKEN = _Required("MINERU_API_TOKEN")
MINERU_TOKEN = _MINERU_TOKEN  # public alias
MINERU_BASE_URL = os.environ.get("MINERU_BASE_URL", "https://mineru.net/api/v4")
MINERU_MAX_PAGES = int(os.environ.get("MINERU_MAX_PAGES", "200"))
MINERU_POLL_INTERVAL = int(os.environ.get("MINERU_POLL_INTERVAL", "5"))
MINERU_POLL_MAX_INTERVAL = int(os.environ.get("MINERU_POLL_MAX_INTERVAL", "60"))
MINERU_TIMEOUT = int(os.environ.get("MINERU_TIMEOUT", "1200"))

# ===== LLM API (OpenAI-compatible) =====
LLM_API_KEY = _Required("LLM_API_KEY")
LLM_BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.deepseek.com")
LLM_MODEL = os.environ.get("LLM_MODEL", "deepseek-chat")
LLM_MAX_TOKENS = int(os.environ.get("LLM_MAX_TOKENS", "8192"))

# ===== Output =====
DATA_DIR = os.environ.get("MINERU_BOOK_DATA_DIR", os.path.join(os.getcwd(), "data"))


def get_effective_max_tokens() -> int:
    """推理模型需要更高的 max_tokens（reasoning tokens 会消耗配额）"""
    model_lower = str(LLM_MODEL).lower()
    if any(kw in model_lower for kw in ("deepseek-v4", "reasoner", "o1", "o3")):
        return max(int(LLM_MAX_TOKENS), 16384)
    return int(LLM_MAX_TOKENS)
