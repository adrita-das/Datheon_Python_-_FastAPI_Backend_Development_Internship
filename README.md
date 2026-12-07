# Datheon: Python + FastAPI Backend Development Internship

## Setup

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt

## Run

    uvicorn src.main:app --reload

Interactive docs: http://127.0.0.1:8000/docs

## Authentication setup

Create a `.env` file in the project root before starting the app:

    SECRET_KEY=replace-with-a-long-random-secret
    ADMIN_USERNAME=admin
    ADMIN_PASSWORD=ChangeMe123!

Replace the example secret and password with your own values. The admin username
and password must satisfy the same validation rules as signup (username: 3–10
characters; password: 8–20 characters). The app creates this admin on startup;
public registrations always receive the `user` role. `.env` is ignored by Git.

Users and books are stored in memory, so they reset when the app restarts. The
configured admin is recreated from `.env` each time.

## Task 1 endpoints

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

Errors: `401` for a missing or invalid token, `403` when the role is not allowed.

### Environment variables

Copy `.env.example` to `.env` and set:

    SECRET_KEY=<long random string>
    ACCESS_TOKEN_EXPIRE_MINUTES=30
    ADMIN_USERNAME=admin1
    ADMIN_PASSWORD=<your password>

The admin user is created at startup from these values. Generate a key with:

    python -c "import secrets; print(secrets.token_hex(32))"
