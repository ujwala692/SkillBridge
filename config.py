"""Settings read from environment variables, with optional .env support."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent


def load_env(path=BASE_DIR / ".env"):
    """Load KEY=VALUE lines without overriding real environment variables."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.strip().partition("=")
        if sep and not key.startswith("#"):
            os.environ.setdefault(key, value.strip())
