import os
from pathlib import Path

try:
    from dotenv import load_dotenv
except Exception:
    # dotenv may not be installed yet; code can still read process env
    load_dotenv = None

# Load .env from project directory (same folder as this config.py)
_ENV_PATH = Path(__file__).resolve().parent / ".env"
if load_dotenv is not None:
    load_dotenv(dotenv_path=_ENV_PATH)


def _get_bool(name: str, default: bool) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return str(val).strip().lower() in {"1", "true", "yes", "y", "on"}


def _get_int(name: str, default: int) -> int:
    val = os.getenv(name)
    try:
        return int(val) if val is not None else default
    except Exception:
        return default


def _get_float(name: str, default: float) -> float:
    val = os.getenv(name)
    try:
        return float(val) if val is not None else default
    except Exception:
        return default


# Instagram login credentials
USERNAME = os.getenv("USERNAME", "")
PASSWORD = os.getenv("PASSWORD", "")

# Target Instagram post URL
POST_URL = os.getenv("POST_URL", "")

# Scrolling and wait settings
SCROLL_COUNT = _get_int("SCROLL_COUNT", 200)
SCROLL_DELAY = _get_float("SCROLL_DELAY", 0.7)
WAIT_TIME = _get_int("WAIT_TIME", 1)

# Filtering options
HIDE_REPLIES = _get_bool("HIDE_REPLIES", True)
DROP_UNKNOWN_USERS = _get_bool("DROP_UNKNOWN_USERS", True)
FILTER_TIME_TOKENS = _get_bool("FILTER_TIME_TOKENS", True)

# Adaptive scrolling settings
SCROLL_UNTIL_END = _get_bool("SCROLL_UNTIL_END", True)
MAX_SCROLL_LOOPS = _get_int("MAX_SCROLL_LOOPS", 800)
NO_PROGRESS_LIMIT = _get_int("NO_PROGRESS_LIMIT", 5)

# YouTube API settings
YT_API_KEY = os.getenv("YT_API_KEY", "")
YT_VIDEO_URL = os.getenv("YT_VIDEO_URL", "")
YT_INCLUDE_REPLIES = _get_bool("YT_INCLUDE_REPLIES", True)
YT_PAGE_SIZE = _get_int("YT_PAGE_SIZE", 100)