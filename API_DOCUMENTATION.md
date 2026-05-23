# FastAPI Authentication Backend - API Documentation

## Base URL
```
http://127.0.0.1:8000
```

## Overview
This is a JWT-based authentication system with access and refresh tokens. The API provides user registration, login, token refresh, token validation, and logout functionality.

---

## Endpoints

### 1. Health Check
Check if the API is running.

**Endpoint:** `GET /health`

**Response:**
```json
{
  "status": "ok"
}
```

---

### 2. User Registration
Register a new user account.

**Endpoint:** `POST /api/v1/auth/register`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "YourPassword123"
}
```

**Success Response (201 Created):**
```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true,
  "created_at": "2026-05-23T10:00:00.000Z"
}
```

**Error Response (400 Bad Request):**
```json
{
  "detail": "Email is already registered"
}
```

**Notes:**
- Email must be a valid email format
- Password should be strong (recommended: min 8 characters, mix of letters, numbers, and symbols)
- Password is automatically truncated to 72 bytes due to bcrypt limitations

---

### 3. User Login
Authenticate a user and receive access and refresh tokens.

**Endpoint:** `POST /api/v1/auth/login`

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "YourPassword123"
}
```

**Success Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Invalid email or password"
}
```

**Notes:**
- Access token expires in 30 minutes (default)
- Refresh token expires in 7 days (default)
- Store both tokens securely (e.g., httpOnly cookies or secure storage)

---

### 4. Refresh Tokens
Get new access and refresh tokens using a valid refresh token.

**Endpoint:** `POST /api/v1/auth/refresh`

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Success Response (200 OK):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Refresh token has expired"
}
```

**Notes:**
- Old refresh token is automatically revoked
- New tokens are issued with fresh expiration times
- This implements token rotation for enhanced security

---

### 5. Validate Access Token
Validate an access token and get token information.

**Endpoint:** `POST /api/v1/auth/validate`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "valid": true,
  "subject": "1",
  "token_type": "access"
}
```

**Error Response (401 Unauthorized):**
```json
{
  "detail": "Invalid or expired token"
}
```

**Notes:**
- The `subject` field contains the user ID
- Use this endpoint to verify tokens before accessing protected resources

---

### 6. Logout
Revoke a refresh token (logout user).

**Endpoint:** `POST /api/v1/auth/logout`

**Request Body:**
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

**Success Response (204 No Content)**
- No response body

**Error Response (400 Bad Request):**
```json
{
  "detail": "Refresh token not found"
}
```

**Notes:**
- This revokes the refresh token, preventing it from being used again
- Access tokens remain valid until they expire (cannot be revoked server-side)
- Clear tokens from client storage after logout

---

## Authentication Flow

### Initial Login Flow
1. User submits credentials to `/api/v1/auth/login`
2. Server validates credentials
3. Server returns access token and refresh token
4. Client stores both tokens securely
5. Client uses access token in Authorization header for protected requests

### Token Refresh Flow
1. When access token expires (or is about to expire)
2. Client sends refresh token to `/api/v1/auth/refresh`
3. Server validates refresh token
4. Server returns new access token and refresh token
5. Client updates stored tokens

### Protected Request Flow
1. Client includes access token in Authorization header: `Bearer <token>`
2. Server validates token
3. Server processes request if token is valid

---

## Error Handling

All error responses follow this format:
```json
{
  "detail": "Error message description"
}
```

### Common HTTP Status Codes
- `200 OK` - Request successful
- `201 Created` - Resource created successfully
- `204 No Content` - Request successful, no content to return
- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Authentication failed or token invalid
- `404 Not Found` - Endpoint not found

---

## Security Considerations

### For Frontend Developers

1. **Token Storage**
   - Store tokens securely (httpOnly cookies recommended for web)
   - Never store tokens in localStorage if XSS is a concern
   - Consider using secure, httpOnly cookies with SameSite attribute

2. **Token Refresh**
   - Implement automatic token refresh before access token expires
   - Handle refresh token expiration gracefully (redirect to login)

3. **HTTPS**
   - Always use HTTPS in production
   - Never send tokens over unencrypted connections

4. **Token Validation**
   - Validate tokens on the client side before making requests
   - Handle 401 responses by attempting token refresh

5. **Logout**
   - Always call the logout endpoint when user logs out
   - Clear all stored tokens from client storage

---

## Example Usage (JavaScript/Fetch)

### Registration
```javascript
const register = async (email, password) => {
  const response = await fetch('http://127.0.0.1:8000/api/v1/auth/register', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ email, password }),
  });
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail);
  }
  
  return await response.json();
};
```

### Login
```javascript
const login = async (email, password) => {
  const response = await fetch('http://127.0.0.1:8000/api/v1/auth/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ email, password }),
  });
  
  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.detail);
  }
  
  const data = await response.json();
  // Store tokens securely
  localStorage.setItem('access_token', data.access_token);
  localStorage.setItem('refresh_token', data.refresh_token);
  
  return data;
};
```

### Making Authenticated Requests
```javascript
const makeAuthenticatedRequest = async (url) => {
  const accessToken = localStorage.getItem('access_token');
  
  const response = await fetch(url, {
    method: 'GET',
    headers: {
      'Authorization': `Bearer ${accessToken}`,
      'Content-Type': 'application/json',
    },
  });
  
  if (response.status === 401) {
    // Token expired, try to refresh
    await refreshTokens();
    // Retry the request
    return makeAuthenticatedRequest(url);
  }
  
  return await response.json();
};
```

### Refresh Tokens
```javascript
const refreshTokens = async () => {
  const refreshToken = localStorage.getItem('refresh_token');
  
  const response = await fetch('http://127.0.0.1:8000/api/v1/auth/refresh', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });
  
  if (!response.ok) {
    // Refresh token expired, redirect to login
    localStorage.clear();
    window.location.href = '/login';
    return;
  }
  
  const data = await response.json();
  localStorage.setItem('access_token', data.access_token);
  localStorage.setItem('refresh_token', data.refresh_token);
  
  return data;
};
```

### Logout
```javascript
const logout = async () => {
  const refreshToken = localStorage.getItem('refresh_token');
  
  await fetch('http://127.0.0.1:8000/api/v1/auth/logout', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ refresh_token: refreshToken }),
  });
  
  // Clear tokens from storage
  localStorage.removeItem('access_token');
  localStorage.removeItem('refresh_token');
  
  // Redirect to login
  window.location.href = '/login';
};
```

---

## Interactive API Documentation

FastAPI provides automatic interactive API documentation:

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

These interfaces allow you to test all endpoints directly from your browser.

---

## Database Configuration

The backend is configured with:
- **Database:** MySQL
- **Host:** localhost
- **Port:** 3306
- **Database Name:** auth_db
- **User:** root
- **Password:** root1234

---

## Running the Backend

From the project root directory (`BOB`):
```bash
python run.py
```

Or using uvicorn directly:
```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

---

## Support

For questions or issues, please contact the backend development team.

**Last Updated:** May 23, 2026