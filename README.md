# Contact Book API

A REST API extension of the original CLI contact book mini project. Contacts are stored in a MySQL database and organized into groups (one group has many contacts).

## Features

- **FastAPI** with interactive docs at `/docs`
- **Full CRUD** for contacts and groups
- **MySQL** via SQLAlchemy ORM
- **Two related tables**: `contact_groups` (one) → `contacts` (many)
- **Repository layer** separating database logic from route handlers
- **Environment variables** for database credentials (`.env` + `python-dotenv`)
- **Proper HTTP status codes** and error handling for bad input and missing records

## Project structure

```
MINI_PROJECT/
├── app/
│   ├── main.py              # FastAPI app, exception handlers
│   ├── config.py            # Loads settings from .env
│   ├── database.py          # SQLAlchemy engine and session
│   ├── exceptions.py        # Custom API exceptions
│   ├── models/              # SQLAlchemy ORM models
│   ├── schemas/             # Pydantic request/response models
│   ├── repositories/        # Database query layer
│   └── routers/             # API route handlers
├── mini_project.py          # Original CLI version (unchanged)
├── requirements.txt
├── .env.example
└── README.md
```

## Prerequisites

- Python 3.11+
- MySQL 8.0+ (or MariaDB)

## Setup

### 1. Create the database

Log into MySQL and run:

```sql
CREATE DATABASE contact_book CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 2. Install dependencies

```bash
cd MINI_PROJECT
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure environment variables

Copy the example file and fill in your MySQL credentials:

```bash
copy .env.example .env
```

Edit `.env`:

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password_here
DB_NAME=contact_book
```

Tables are created automatically on first startup.

## Run the API

```bash
uvicorn app.main:app --reload
```

The server starts at [http://127.0.0.1:8000](http://127.0.0.1:8000).

- Swagger UI: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- ReDoc: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

## API endpoints

| Method | Endpoint | Description | Status codes |
|--------|----------|-------------|--------------|
| GET | `/health` | Health check | 200 |
| POST | `/groups` | Create a group | 201, 409, 422 |
| GET | `/groups` | List all groups | 200 |
| GET | `/groups/{id}` | Get group with its contacts | 200, 404 |
| PATCH | `/groups/{id}` | Update a group | 200, 404, 409, 422 |
| DELETE | `/groups/{id}` | Delete a group (and its contacts) | 204, 404 |
| POST | `/contacts` | Create a contact | 201, 404, 422 |
| GET | `/contacts` | List contacts (`?search=name` optional) | 200 |
| GET | `/contacts/{id}` | Get one contact | 200, 404 |
| PATCH | `/contacts/{id}` | Update a contact | 200, 404, 422 |
| DELETE | `/contacts/{id}` | Delete a contact | 204, 404 |

## Example usage

Create a group:

```bash
curl -X POST http://127.0.0.1:8000/groups \
  -H "Content-Type: application/json" \
  -d "{\"name\": \"Work\", \"description\": \"Work colleagues\"}"
```

Create a contact in that group (use the group `id` from the response):

```bash
curl -X POST http://127.0.0.1:8000/contacts \
  -H "Content-Type: application/json" \
  -d "{\"name\": \"Jane Doe\", \"phone_number\": \"555-0100\", \"email\": \"jane@example.com\", \"group_id\": 1}"
```

Search contacts:

```bash
curl "http://127.0.0.1:8000/contacts?search=jane"
```

Update a contact:

```bash
curl -X PATCH http://127.0.0.1:8000/contacts/1 \
  -H "Content-Type: application/json" \
  -d "{\"phone_number\": \"555-0199\"}"
```

Delete a contact:

```bash
curl -X DELETE http://127.0.0.1:8000/contacts/1
```

## Database schema

**contact_groups**

| Column | Type | Notes |
|--------|------|-------|
| id | INT | Primary key |
| name | VARCHAR(100) | Unique |
| description | TEXT | Optional |
| created_at | DATETIME | Auto-set |

**contacts**

| Column | Type | Notes |
|--------|------|-------|
| id | INT | Primary key |
| name | VARCHAR(100) | |
| phone_number | VARCHAR(20) | |
| email | VARCHAR(255) | Optional |
| group_id | INT | Foreign key → contact_groups.id |
| created_at | DATETIME | Auto-set |

Relationship: one `ContactGroup` has many `Contact` records.

## Error handling

| Situation | HTTP status | Example response |
|-----------|-------------|------------------|
| Record not found | 404 | `{"detail": "Contact with id '99' not found"}` |
| Duplicate group name | 409 | `{"detail": "Group with name 'Work' already exists"}` |
| Invalid request body | 422 | Pydantic validation errors |
| Missing group when creating contact | 404 | `{"detail": "ContactGroup with id '99' not found"}` |

## Original CLI version

The original terminal contact book is still available:

```bash
python mini_project.py
```

That version stores contacts in memory only (no database).
