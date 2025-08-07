import os

TTT_ENV = os.getenv("TTT_ENV", "dev")
assert TTT_ENV in ["dev", "prod"], f"Invalid TTT_ENV: {TTT_ENV}"

TTT_INTERNAL_PORT = int(os.getenv("TTT_INTERNAL_PORT", 8000))
assert 1 <= TTT_INTERNAL_PORT <= 65535, f"Invalid TTT_INTERNAL_PORT: {TTT_INTERNAL_PORT}"

if TTT_ENV == "prod":
    TTT_WORKERS = int(os.getenv("TTT_WORKERS", 4))
    assert TTT_WORKERS > 0, f"Invalid TTT_WORKERS: {TTT_WORKERS}"

TTT_DEBUG = int(os.getenv("TTT_DEBUG", 0))
assert TTT_DEBUG in [0, 1], f"Invalid TTT_DEBUG: {TTT_DEBUG}"
TTT_DEBUG = bool(TTT_DEBUG)

POSTGRES_URL = os.getenv("POSTGRES_URL", "postgresql://user:password@localhost:5432/ttt")
assert POSTGRES_URL.startswith("postgresql://"), f"Invalid POSTGRES_URL: {POSTGRES_URL}"