import os
from pathlib import Path

def load_config() -> dict:
    env_path = Path(__file__).parent / ".env"
    if env_path.exists():
        _load_dotenv(env_path)
    required = ["APOLLO_API_KEY", "PROSPEO_API_KEY", "BREVO_API_KEY", "SENDER_EMAIL", "SENDER_NAME"]
    cfg = {}
    missing = []
    for key in required:
        val = os.environ.get(key, "").strip()
        if not val:
            missing.append(key)
        cfg[key] = val
    if missing:
        raise EnvironmentError(f"Missing: {', '.join(missing)}\nFill in your .env file.")
    return cfg

def _load_dotenv(path: Path):
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))