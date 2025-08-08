# Technical decisions

- [Technical decisions](#technical-decisions)
  - [Technologies used](#technologies-used)
    - [Tic-Tac-Toe application](#tic-tac-toe-application)
      - [Testing](#testing)
    - [Database](#database)
  - [Game rules \& key decisions](#game-rules--key-decisions)
    - [Concurrency](#concurrency)
  - [Logging \& observability](#logging--observability)
  - [Decisions made](#decisions-made)

## Technologies used

- **Docker** (version 28.3.2, build 578ccf6)
- **Docker Compose** (version v2.38.2-desktop.1)
- **Postman** (version 11.57.5, for API testing)

### Tic-Tac-Toe application

**Note**: all the technologies in the [docker-compose.yml](./docker-compose.yml), [requirements.txt](./requirements.txt) and [requirements-tests.txt](./requirements-tests.txt) files has its version fixed to avoid potential problems with updates.

- **Python** (version 3.12-slim in [Dockerfile](./Dockerfile))
- **FastAPI** (version 0.116.1)
- **Uvicorn** (version 0.35.0)
- **SQLAlchemy** (version 2.0.42)
- **psycopg2-binary** (version 2.9.10, PostgreSQL database adapter for Python)
- **Pydantic** (version 2.11.7)

#### Testing

- **PyTest** (version 8.4.1)
- **PyTest-cov** (version 6.2.1)

### Database

- **PostgreSQL** (version 17.5)

## Game rules & key decisions

- X **always** starts the matches.
- A move is valid only if:
  - The match is `active`.
  - It's the turn of the provided `playerId`.
  - Target square is empty and inside the board (1..3).
- After each move we check **tic-tac-toe** or **draw**.
- **Any invalid request doesn't change the match state**.

### Concurrency

When multiple players attempt moves on the same match simultaneously, we use PostgreSQL row-level locking to avoid race conditions:

- Each move loads the match with `SELECT ... FOR UPDATE` (see `get_match_by_id_for_update()` in [`src/core/db.py`](./src/core/db.py))
- All validation and updates happen within one database transaction
- Invalid moves trigger rollback, preserving game state integrity

This ensures data consistency: all users will get the updated state of the matches.

## Logging & observability

- Logs to **stderr** with configurable level (`TTT_LOG_DEBUG=1` to enable debug).
- Examples:

```plaintext
db.py:22 - INFO - Database initialized successfully.
main.py:20 - INFO - Tic-Tac-Toe application started
INFO:     Application startup complete.
match_service.py:7 - DEBUG - Handling match move for matchId: 5371824789, playerId: X, square: x=1 y=1
db.py:84 - WARNING - Match with ID 5371824789 not found.
```

## Decisions made

- Project dockerized since the start.
- Used PostgreSQL for a reliable, ACID-compliant relational backend with JSON support.  
- Used SQLAlchemy for cleaner database access and portability between relational databases.
- Used snake case to follow PEP 8 rules, the API uses `matchId`/`playerId` aliases in payloads to comply with the challenge specifications.
- Added a root endpoint (`/`) as a simple entry point providing service metadata and available endpoints.
- `matchId` is an auto‑increment integer, which works fine at this scale. For more scalability, it'd be useful to change it to UUID.
- Board is stored as a 3×3 JSON matrix.
- `nextPlayer` should be null when a match ends, and `winner` stays at null if the matches ends with a draw.
- Only documented the root endpoint in Swagger as a proof of concept (PoC). Full OpenAPI documentation for all endpoints was considered out of scope for the challenge, as it would be too verbose and not directly relevant to the evaluation.
- Testing script makes another database in PostgreSQL to avoid messing with production database.
- Integration tests are just fine for this scope, since they test all the functionality of the TTT application.
