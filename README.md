# Notes API: Full Auth Flask Backend

A secure Flask REST API for a personal notes productivity app. Users sign up, log in with **session-based authentication**, and create, read, update and delete their own notes. Every note belongs to one user, and no user can view or change another user's notes. The notes index is paginated.

Works with the **sessions** version of the provided client app.

## Tech stack
Flask, Flask-RESTful, Flask-SQLAlchemy, Flask-Migrate, Flask-Bcrypt, Marshmallow, Faker, SQLite, pytest.

## Project structure
```
.
├── Pipfile
├── README.md
└── server/
    ├── app.py            # entry point: registers routes
    ├── config.py         # app, db, bcrypt, migrate, api setup
    ├── models.py         # User and Note models
    ├── schemas.py        # Marshmallow serialization and validation
    ├── seed.py           # sample data
    ├── resources/
    │   ├── auth.py       # signup, login, logout, check_session
    │   ├── notes.py      # notes CRUD and pagination
    │   └── utils.py      # current_user and login_required helpers
    ├── migrations/       # Flask-Migrate (Alembic) migrations
    └── tests/test_app.py # pytest suite
```

## Installation
```bash
pipenv install
pipenv shell
cd server
flask db upgrade      # create the database tables
python seed.py        # add sample users and notes
```
Seeded users: `demo`, `alice`, `bob`. They all use the password `password123`.

Optional: set a real secret key with `export SECRET_KEY="something-long-and-random"`.

## Running
```bash
cd server
python app.py         # runs on http://localhost:5555
# or
flask run --port 5555
```

Run the tests from `server/` with `pytest`.

## Endpoints

### Auth
| Method | Endpoint | Description | Success | Errors |
|---|---|---|---|---|
| POST | `/signup` | Body: `username`, `password`, `password_confirmation`. Creates the user and logs them in. | 201 user | 422 invalid, mismatched or duplicate username |
| POST | `/login` | Body: `username`, `password`. Starts a session. | 200 user | 401 invalid credentials |
| DELETE | `/logout` | Ends the session. | 204 | 401 not logged in |
| GET | `/check_session` | Returns the logged-in user, so users stay logged in on refresh. | 200 user | 401 not logged in |

### Notes (login required)
| Method | Endpoint | Description | Success | Errors |
|---|---|---|---|---|
| GET | `/notes?page=1&per_page=10` | Lists the current user's notes, newest first. `per_page` max is 50. | 200 `{notes, page, per_page, total, pages}` | 401 |
| POST | `/notes` | Body: `title` (required, ≤100 chars), `content` (required), `category` (optional: `general`, `work`, `personal`, `ideas`, `todo`). | 201 note | 401, 422 |
| GET | `/notes/<id>` | Gets one of the user's notes. | 200 note | 401, 403 not owner, 404 |
| PATCH | `/notes/<id>` | Updates any of `title`, `content`, `category`. | 200 note | 401, 403, 404, 422 |
| DELETE | `/notes/<id>` | Deletes the note. | 204 | 401, 403, 404 |

Example note:
```json
{
  "id": 1,
  "title": "Grocery list",
  "content": "Milk, eggs, bread",
  "category": "todo",
  "created_at": "2026-12-14T10:00:00",
  "updated_at": "2026-12-14T10:00:00",
  "user_id": 1
}
```

## Security
- Passwords are hashed with bcrypt, and the hash can't be read back through the model.
- Usernames are unique, both in the database and when validated.
- Every notes route checks the session (401), and single-note routes check ownership (403).
