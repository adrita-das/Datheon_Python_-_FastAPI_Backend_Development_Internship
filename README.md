# Datheon: Python + FastAPI Backend Development Internship

## Setup

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt

## Run

    uvicorn src.main:app --reload

Interactive docs: http://127.0.0.1:8000/docs

## Task 1 endpoints

| Method | Path | Description | Success |
|--------|------|-------------|---------|
| GET | /books | List books (filters: title, max_price) | 200 |
| GET | /books/{id} | Get one book | 200 |
| POST | /books | Create a book | 201 |
| PUT | /books/{id} | Replace a book | 200 |
| DELETE | /books/{id} | Delete a book | 204 |

Errors: 404 if a book is missing, 422 if the data is invalid.
