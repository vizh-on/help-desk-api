# Help Desk API

REST API for managing technical support tickets, built with FastAPI and SQLAlchemy.

## Features

- User registration and authentication
- JWT-based authentication
- Role-based access control
- Ticket creation, retrieval, updating, and deletion
- Ticket filtering by status, owner, and creation date
- Password hashing
- Request validation with Pydantic

## Tech Stack

- Python 3.12
- FastAPI
- SQLAlchemy
- SQLite
- Pydantic
- JWT (python-jose)
- Passlib / bcrypt
- Pytest
- HTTPX

## User Roles

| Role | Permissions |
|---|---|
| User | Create tickets, view own tickets |
| Support | View all tickets, update tickets |
| Admin | Manage users, update and delete tickets |

## Installation

Clone the repository:

```bash
git clone https://github.com/vizh-on/help-desk-api.git
cd help-desk-api
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key
```

Use a secure random value for `SECRET_KEY`. Do not commit the `.env` file.

## Run the Application

```bash
uvicorn app.main:app --reload
```

API documentation:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Run Tests

```bash
python -m pytest -v
```

The test suite covers authentication, user permissions, ticket operations, and request validation.