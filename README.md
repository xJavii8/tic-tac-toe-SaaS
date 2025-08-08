# Tic‑Tac‑Toe (TTT) SaaS (VW D:H Backend technical test)

> **Author:** Francisco Javier Martínez Martínez  

- [Tic‑Tac‑Toe (TTT) SaaS (VW D:H Backend technical test)](#tictactoe-ttt-saas-vw-dh-backend-technical-test)
  - [Requirements](#requirements)
  - [Configuration](#configuration)
  - [Deployment](#deployment)
  - [API documentation](#api-documentation)
    - [`/` (GET)](#-get)
    - [`/create` (POST)](#create-post)
    - [`/status` (GET)](#status-get)
    - [`/move` (POST)](#move-post)
  - [Testing](#testing)
    - [API testing with Postman](#api-testing-with-postman)
    - [Integration tests with PyTest](#integration-tests-with-pytest)
  - [Troubleshooting](#troubleshooting)

## Requirements

- **Git**
- **Docker / Docker Compose**, used for deployment.
- (*OPTIONAL*) **Postman**, to use the Postman collection.

## Configuration

All the environment variables are stored in the [`.env`](.env) file:

| Variable | Default | Description |
|---|---|---|
| `COMPOSE_PROJECT_NAME` | `ttt` | Defines the Docker Compose project name. |
| `TTT_HOSTNAME` | `ttt` | TTT container hostname. |
| `TTT_INTERNAL_PORT` | `8000` | Internal TTT container port. |
| `TTT_EXTERNAL_PORT` | `8080` | External TTT container port. |
| `TTT_ENV` | `dev` | `dev` or `prod`. Affects workers & reload. |
| `TTT_WORKERS` | `4` | (`prod` only) Uvicorn workers. |
| `TTT_LOG_DEBUG` | `0` | `0` is disabled, `1` to enable DEBUG logs. |
| `TTT_SQL_DEBUG` | `0` | `0` is disabled, `1` to echo SQL (dev). |
| `POSTGRES_VERSION` | `17.5` | Fixed PostgreSQL version used in the project. |
| `POSTGRES_HOSTNAME` | `postgres` | PostgreSQL container hostname. |
| `POSTGRES_INTERNAL_PORT` | `5432` | Internal PostgreSQL container port. |
| `POSTGRES_EXTERNAL_PORT` | `5432` | External PostgreSQL container port. |
| `POSTGRES_USER` | `user` | PostgreSQL admin username. |
| `POSTGRES_PASSWORD` | `password` | PostgreSQL admin password. |
| `POSTGRES_DB` | `ttt` | Name of initial PostgreSQL database. |

Used in the [`docker-compose.yml`](./docker-compose.yml) file, for the TTT application:

| Variable | Default | Description |
|---|---|---|
| `POSTGRES_URL` | `postgresql://user:$password@postgres:5432/ttt` | URL to connect SQLAlchemy with PostgreSQL. |

## Deployment

1) **Start the services**:

```bash
docker compose up -d --build
```

The [`docker-compose.yml`](./docker-compose.yml) file starts the following services:

- **tic-tac-toe** application, port `:8080` by default.
- **postgres** database.

2) **Interactive docs** (Swagger):

```plaintext
http://localhost:8080/docs
```

3) **Stop the services**:

```bash
docker compose down
```

## API documentation

### `/` (GET)

**Description:** Returns basic service metadata and a list of available endpoints.

**Responses**:

- `200 OK`:

```json
{
    "service": "Tic-Tac-Toe SaaS",
    "endpoints": [
        "/create",
        "/move",
        "/status"
    ],
    "docs": "/docs",
    "version": "0.0.1"
}
```

---

### `/create` (POST)

**Description:** Creates a new match and returns its `matchId`.

**Responses**:

- `200 OK`, returns `matchId`:

```json
{ "matchId": 123 }
```

- `500 Internal Server Error`, unexpected error.

---

### `/status` (GET)

**Description:** Returns the current state of a match.

**Query:**

```plaintext
/status?matchId={{ matchId }}
```

**Responses**:

- `200 OK`, returns match state:

```json
{
  "id": 123,
  "board": [["X","X","O"],["O","X",""],["","","O"]],
  "nextPlayer": "O",
  "status": "active",
  "winner": null,
  "createdAt": "2025-08-07T16:00:00+00:00",
  "updatedAt": "2025-08-07T16:03:12+00:00"
}
```

**Notes**:

  1. `nextPlayer` values: `"X"`, `"O"` or `null`
  2. `status` values: `active`, `finished` or `draw`
  3. `winner` values: `"X"`, `"O"` or `null`

- `400 Bad Request`, invalid `matchId` input.
- `404 Not Found`, unknown `matchId`.
- `500 Internal Server Error`, unexpected error.

---

### `/move` (POST)

**Description:** Performs a move if it's legal.

**Body example (JSON)**:

```json
{
  "matchId": 123,
  "playerId": "X",
  "square": { "x": 1, "y": 1 }
}
```

**Note**: Coordinates starts at 1

**Responses**:

- `200 OK`, returns match state **after** the move:

```json
{
  "id": 123,
  "board": [["X","",""],["","",""],["","",""]],
  "nextPlayer": "O",
  "status": "active",
  "winner": null,
  "createdAt": "2025-08-08T12:00:00+00:00",
  "updatedAt": "2025-08-08T12:00:01+00:00"
}
```

- `400 Bad Request`, invalid input (bad `matchId`, invalid `playerId`), illegal move (not your turn, occupied square, match finished, etc).
- `404 Not Found`, unknown `matchId`.
- `500 Internal Server Error`, unexpected error.

## Testing

### API testing with Postman

A Postman collection is included: [`TicTacToe-SaaS.postman_collection.json`](./TicTacToe-SaaS.postman_collection.json). To use it:

1. Import the collection into Postman. The collection has in pre-request scripts the base URL (`http://localhost:8080`), change if needed.
2. Use "Create match" to get a `matchId` (automatically captured)
3. Use other requests with the captured `matchId`

**Collection includes:**

- Service info (`GET /`)
- Create new match (`POST /create`)
- Make moves (`POST /move`)
- Check status (`GET /status`)

### Integration tests with PyTest

The project includes **integration tests** using `pytest` and test Docker Compose ([`docker-compose.tests.yml`](./docker-compose.tests.yml)). These tests cover the complete Tic-Tac-Toe flow:

- API startup and root endpoint availability.
- Creating a match and retrieving its initial status.
- Full game flow where **X** wins.
- Full game flow where **O** wins.
- Full game flow ending in a draw.
- Error handling for:
  - Non-existent match ID (on `/status` and `/move`).
  - Invalid moves (out of bounds).
  - Invalid player ID.
  - Playing out of turn.

To start the tests, run the following command:

```bash
docker compose -f .\docker-compose.yml -f .\docker-compose.tests.yml run --rm --build test-ttt
```

## Troubleshooting

**Port conflicts:**

```bash
# Change ports in .env if needed
TTT_EXTERNAL_PORT=8081
POSTGRES_EXTERNAL_PORT=5433
```

**Reset environment:**

```bash
docker compose down
docker compose up -d --build
```

For technical decisions, refer to the [`TECHNICAL_DECISIONS.md`](./TECHNICAL_DECISIONS.md) document.
