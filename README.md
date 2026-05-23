# FastAPI Auth Backend

Simple FastAPI authentication backend with MySQL, JWT access tokens, and refresh token persistence.

## Features
- User registration
- User login
- Access token validation
- Refresh token rotation
- Logout by refresh token revocation

## Database schema

### users
- id (PK)
- email (UK)
- hashed_password
- is_active
- created_at

### refresh_tokens
- id (PK)
- user_id (FK -> users.id)
- token (UK)
- expires_at
- is_revoked

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Update `.env` with your MySQL credentials and database name.

## Run

```bash
uvicorn app.main:app --reload
```

## API Endpoints

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `POST /api/v1/auth/refresh`
- `POST /api/v1/auth/validate`
- `POST /api/v1/auth/logout`
- `GET /health`

## Example requests

### Register
```json
{
  "email": "user@example.com",
  "password": "StrongPassword123"
}
```

### Login
```json
{
  "email": "user@example.com",
  "password": "StrongPassword123"
}
```

### Refresh / Logout
```json
{
  "refresh_token": "your-refresh-token"
}
```

### Validate
Pass header:
`Authorization: Bearer <access-token>`
