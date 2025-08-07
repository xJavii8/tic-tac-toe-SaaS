import os

TTT_ENV = os.getenv("TTT_ENV", "dev")
assert TTT_ENV in ["dev", "prod"], f"Invalid TTT_ENV: {TTT_ENV}"

TTT_INTERNAL_PORT = int(os.getenv("TTT_INTERNAL_PORT", 8000))
assert 1 <= TTT_INTERNAL_PORT <= 65535, f"Invalid TTT_INTERNAL_PORT: {TTT_INTERNAL_PORT}"

if TTT_ENV == "prod":
    TTT_WORKERS = int(os.getenv("TTT_WORKERS", 4))
    assert TTT_WORKERS > 0, f"Invalid TTT_WORKERS: {TTT_WORKERS}"

TTT_LOG_DEBUG = int(os.getenv("TTT_LOG_DEBUG", 0))
assert TTT_LOG_DEBUG in [0, 1], f"Invalid TTT_LOG_DEBUG: {TTT_LOG_DEBUG}"
TTT_LOG_DEBUG = bool(TTT_LOG_DEBUG)

TTT_SQL_DEBUG = int(os.getenv("TTT_SQL_DEBUG", 0))
assert TTT_SQL_DEBUG in [0, 1], f"Invalid TTT_SQL_DEBUG: {TTT_SQL_DEBUG}"
TTT_SQL_DEBUG = bool(TTT_SQL_DEBUG)

POSTGRES_URL = os.getenv("POSTGRES_URL", "postgresql://user:password@localhost:5432/ttt")
assert POSTGRES_URL.startswith("postgresql://"), f"Invalid POSTGRES_URL: {POSTGRES_URL}"