# Datheon: Python + FastAPI Backend Development Internship

A bookstore REST API built in four stages. Each stage is tagged in Git (see "Reviewing each task").

## Setup

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt


`requirements.txt` has everything below. To install by task instead:

| Task | Packages |
|------|----------|
| 1. Bookstore CRUD | `pip install fastapi uvicorn pytest httpx` |
| 2. JWT auth and RBAC | `pip install "python-jose[cryptography]" "passlib[bcrypt]" bcrypt==4.0.1 python-multipart python-dotenv` |
| 3. SQLAlchemy and SQLite | `pip install sqlalchemy aiosqlite greenlet` |
| 4. Background tasks and Docker | `pip install slowapi` (added in Task 4) |

Notes:
- `bcrypt==4.0.1` is pinned because newer bcrypt versions break `passlib`.
- `python-multipart` is needed for the login form.
- `aiosqlite` is the async SQLite driver, and `greenlet` is required by async SQLAlchemy.
    

Create a `.env` file in the project root (see "Configuration"), then run:

    uvicorn src.main:app --reload

Interactive docs: http://127.0.0.1:8000/docs

## Configuration

Create a `.env` file in the project root:

    SECRET_KEY=replace-with-a-long-random-secret
    ACCESS_TOKEN_EXPIRE_MINUTES=30
    ADMIN_USERNAME=admin
    ADMIN_PASSWORD=ChangeMe123!
    DATABASE_URL=sqlite+aiosqlite:///./app.db

Generate a secret key with:

    python -c "import secrets; print(secrets.token_hex(32))"

Notes:
- Replace the example secret and password with your own values.
- The admin user is created at startup if it does not exist. Public registrations always receive the `user` role.
- `DATABASE_URL` is optional. It defaults to a local SQLite file named `app.db`.
- `.env` and `app.db` are ignored by Git.

## Task 1: Bookstore CRUD API

| Method | Path | Description | Success |
|--------|------|-------------|---------|
| GET | /books | List books (filters: title, max_price) | 200 |
| GET | /books/{id} | Get one book | 200 |
| POST | /books | Create a book | 201 |
| PUT | /books/{id} | Replace a book | 200 |
| DELETE | /books/{id} | Delete a book | 204 |

Errors: 404 if a book is missing, 422 if the data is invalid.

## Task 2: Authentication and RBAC (JWT)

Passwords are hashed with bcrypt. Login returns a signed JWT (HS256) that expires after 30 minutes by default.

| Method | Path | Access | Description |
|--------|------|--------|-------------|
| POST | /register | public | Create a user (role `user`) |
| POST | /login | public | Get a JWT access token |
| GET | /users/me | logged in | Show the current user |
| POST | /books | logged in | Add a book |
| PUT | /books/{id} | admin only | Update a book |
| DELETE | /books/{id} | admin only | Delete a book |

Errors: 401 for a missing or invalid token, 403 when the role is not allowed.

In the docs page, use the Authorize button to log in. Swagger then sends the token with every request.

## Task 3: Database persistence (SQLAlchemy + SQLite)

Users and books are stored in SQLite through async SQLAlchemy (`aiosqlite`). Data survives server restarts. Tables are created automatically at startup.

Relationship: one user owns many books.

    users (id, username, hashed_pwd, role)
    books (id, book_title, quantity, price, owner_id -> users.id)

- Each book records the user who added it (`owner_id`).
- `GET /books/{id}` returns the book together with its owner (a relational join).
- Each request gets its own database session through the `get_db` dependency.

Project layout:

    src/
      main.py        app, startup (create tables, seed admin), book routes
      database.py    async engine, session factory, get_db
      models.py      User and Book tables
      schemas.py     book request and response shapes
      auth/
        schemas.py   user request and response shapes
        security.py  hashing, JWT, current-user and admin dependencies
        routes.py    /register, /login, /users/me


