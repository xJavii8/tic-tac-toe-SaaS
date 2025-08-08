# User management service design

- [User management service design](#user-management-service-design)
  - [Product vision](#product-vision)
  - [Proposed API](#proposed-api)
    - [Authentication (simple)](#authentication-simple)
    - [Matches (authenticated)](#matches-authenticated)
  - [Database structure changes](#database-structure-changes)
    - [`users` table (new)](#users-table-new)
    - [`matches` table (updated)](#matches-table-updated)
  - [Architectural changes](#architectural-changes)

## Product vision

- A user can register and authenticate.
- A user can create matches and join existing and valid ones.
- Only the user assigned to `X`/`O` can move for that player.
- A list of my matches.

## Proposed API

### Authentication (simple)

**`POST /users/register`**

- Register an user.
- Body: `{ "email": "a@b.com", "password": "******" }`
- **Responses:**
  - `201 Created`: `{ "status": "successful" }`
  - `409 Conflict`: Email already exists
  - `500 Internal Server Error`: Unexpected error

**`POST /users/login`**

- Login user.
- Body: `{ "email": "a@b.com", "password": "******" }`
- **Responses:**
  - `200 OK`: `{ "accessToken": "<jwt>", "tokenType": "Bearer" }`
  - `401 Unauthorized`: Invalid credentials
  - `500 Internal Server Error`: Unexpected error

> **JWT HS256** with `AUTH_SECRET` is acceptable. For MVP we could use **HTTP Basic** for simplicity.

### Matches (authenticated)

**`POST /create`** -> **`POST /matches/create`**

- Creates a match and assigns the creator to a random player (X or O).
- **Headers:** `Authorization: Bearer <token>`
- **Responses:**
  - `201 Created`: `{ "matchId": 123, "yourPlayer": "X" }`
  - `401 Unauthorized`: Missing/invalid token
  - `500 Internal Server Error`: Unexpected error

**`POST /matches/{id}/join`**

- Join an existing match and take the available player.
- **Headers:** `Authorization: Bearer <token>`
- **Responses:**
  - `200 OK`: `{ "matchId": 123, "yourPlayer": "O" }`
  - `400 Bad Request`: Invalid match ID
  - `401 Unauthorized`: Missing/invalid token
  - `404 Not Found`: Match not found
  - `409 Conflict`: Match is full
  - `500 Internal Server Error`: Unexpected error

**`POST /move`** -> **`POST /matches/{id}/move`**

- Make a move in the match. Player identity determined from authenticated user.
- **Headers:** `Authorization: Bearer <token>`
- **Body:** `{ "square": { "x": 1, "y": 1 } }`
- **Authorization logic:**
  - Extract match ID from URL and `userId` from JWT token
  - Check if `userId` matches `x_user_id` or `o_user_id` in the match
  - Determine player role (X or O) based on which field matches
  - Validate it's the user's turn (`next_player` matches their role)
- **Responses:**
  - `200 OK`: Move successful, returns current match state
  - `400 Bad Request`: Invalid input (bad match ID), invalid move (out of bounds, square occupied, etc)
  - `401 Unauthorized`: Missing/invalid token
  - `403 Forbidden`: User not a participant in this match
  - `404 Not Found`: Match not found
  - `409 Conflict`: Not your turn or match not active
  - `500 Internal Server Error`: Unexpected error

**`GET /status`** -> **`GET /matches/{id}`**

- Get current match state.
- **Headers:** `Authorization: Bearer <token>`
- **Responses:**
  - `200 OK`: Returns current match state
  - `400 Bad Request`: Invalid match ID
  - `404 Not Found`: Match not found
  - `500 Internal Server Error`: Unexpected error

**`GET /matches`**

- Get paginated list of user's matches (created or participating).
- **Headers:** `Authorization: Bearer <token>`
- **Query params:** `?status=active|finished&limit=20&offset=0`
- **Responses:**
  - `200 OK`: Returns list of matches
  - `401 Unauthorized`: Missing/invalid token
  - `500 Internal Server Error`: Unexpected error

## Database structure changes

### `users` table (new)

- `id` (PK)
- `email` (varchar unique, not null)
- `password_hash` (varchar, not null)
- `created_at`, `updated_at` (timestamptz)

**Note**: password is stored with its hash, not the plain text for security purposes.

### `matches` table (updated)

- `id` (PK)
- `board` (jsonb)
- `next_player` (char(1), nullable)
- `status` (varchar) - `active|finished|draw`
- `winner` (char(1), nullable)
- `created_by` (FK: users.id, not null)
- `x_user_id` (FK: users.id, not null)
- `o_user_id` (FK: users.id, not null)
- `created_at`, `updated_at` (timestamptz)

**Note**: `x_user_id` and `o_user_id` cannot be the same user.

## Architectural changes

- Add an auth middleware to validate JWT and inject `userId` in request context.
- Protect `/matches` routes.
- New user layers.
- New environment variables: `AUTH_SECRET`, `AUTH_TOKEN_TTL`
- Add locks when creating and joining a match to avoid potential race conditions.
- Add authorization by player when making a move.
