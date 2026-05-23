# CV Analyzer - FastAPI Backend

A comprehensive CV analysis system built with FastAPI that allows users to upload their CVs and receive AI-powered analysis including skills extraction, experience estimation, and improvement recommendations.

## Features

### Authentication System
- ✅ User registration and login
- ✅ JWT-based authentication (access & refresh tokens)
- ✅ Token refresh mechanism
- ✅ Secure password hashing with bcrypt
- ✅ Token validation and user session management

### CV Analyzer
- ✅ CV upload (PDF & DOCX support)
- ✅ Automatic text extraction
- ✅ AI-powered CV analysis
- ✅ Skills extraction
- ✅ Experience estimation
- ✅ Education parsing
- ✅ Strengths identification
- ✅ Improvement recommendations
- ✅ CV history with pagination
- ✅ File storage management

## Tech Stack

- **Framework**: FastAPI 0.115.12
- **Database**: MySQL 8.0+
- **ORM**: SQLAlchemy 2.0.41
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt (passlib)
- **File Processing**: PyPDF2, python-docx
- **Server**: Uvicorn

## Project Structure

```
BOB/
├── app/
│   ├── __init__.py
│   ├── main.py                      # FastAPI application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes_auth.py           # Authentication endpoints
│   │   └── routes_cv.py             # CV analyzer endpoints
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py                # Application configuration
│   │   └── security.py              # Security utilities (JWT, hashing)
│   ├── db/
│   │   ├── __init__.py
│   │   ├── base.py                  # SQLAlchemy base
│   │   ├── deps.py                  # Database dependencies
│   │   └── session.py               # Database session
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py                  # User model
│   │   ├── refresh_token.py         # Refresh token model
│   │   ├── cv.py                    # CV model
│   │   └── cv_analysis.py           # CV analysis model
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── auth.py                  # Authentication schemas
│   │   └── cv.py                    # CV schemas
│   └── services/
│       ├── __init__.py
│       ├── auth_service.py          # Authentication business logic
│       ├── cv_service.py            # CV operations
│       ├── cv_analysis_service.py   # CV analysis logic
│       └── file_storage.py          # File storage service
├── uploads/
│   └── cvs/                         # Uploaded CV files
├── requirements.txt                 # Python dependencies
├── run.py                          # Application runner
├── create_cv_tables.sql            # Database migration script
├── API_DOCUMENTATION.md            # Auth API documentation
├── CV_API_DOCUMENTATION.md         # CV API documentation
└── README_CV_ANALYZER.md           # This file
```

## Installation

### Prerequisites
- Python 3.11+
- MySQL 8.0+
- pip

### Step 1: Clone the Repository
```bash
cd C:/Users/YourUsername/Desktop/BOB
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Configure Database
The application is configured to use:
- **Host**: localhost
- **Port**: 3306
- **Database**: auth_db
- **User**: root
- **Password**: root1234

Update `app/core/config.py` if you need different credentials.

### Step 4: Create Database
```bash
mysql -u root -proot1234 -e "CREATE DATABASE IF NOT EXISTS auth_db;"
```

### Step 5: Run Database Migration
```bash
Get-Content create_cv_tables.sql | mysql -u root -proot1234
```

This creates the following tables:
- `users` - User accounts
- `refresh_tokens` - JWT refresh tokens
- `cvs` - Uploaded CV files
- `cv_analyses` - CV analysis results

### Step 6: Create Upload Directory
```bash
New-Item -ItemType Directory -Force -Path "uploads/cvs"
```

## Running the Application

### Development Mode
```bash
python run.py
```

Or using uvicorn directly:
```bash
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

The API will be available at: http://127.0.0.1:8000

### Interactive API Documentation
- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

## API Endpoints

### Authentication Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/auth/register` | Register new user |
| POST | `/api/v1/auth/login` | Login user |
| POST | `/api/v1/auth/refresh` | Refresh access token |
| POST | `/api/v1/auth/validate` | Validate access token |
| POST | `/api/v1/auth/logout` | Logout user |

### CV Analyzer Endpoints
| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/v1/cv/upload` | Upload CV file | ✅ |
| GET | `/api/v1/cv/status/{cv_id}` | Get CV status | ✅ |
| GET | `/api/v1/cv/analysis/{cv_id}` | Get analysis results | ✅ |
| GET | `/api/v1/cv/{cv_id}` | Get CV details | ✅ |
| GET | `/api/v1/cv/` | Get CV history | ✅ |
| DELETE | `/api/v1/cv/{cv_id}` | Delete CV | ✅ |

### Health Check
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Check API status |

## Usage Examples

### 1. Register a User
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "SecurePass123"}'
```

### 2. Login
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "SecurePass123"}'
```

Response:
```json
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

### 3. Upload CV
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/cv/upload" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "file=@/path/to/resume.pdf"
```

### 4. Get Analysis
```bash
curl -X GET "http://127.0.0.1:8000/api/v1/cv/analysis/{cv_id}" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Database Schema

### Users Table
```sql
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### CVs Table
```sql
CREATE TABLE cvs (
    id VARCHAR(36) PRIMARY KEY,
    user_id INT NOT NULL,
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size INT NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    status VARCHAR(20) DEFAULT 'uploaded',
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);
```

### CV Analyses Table
```sql
CREATE TABLE cv_analyses (
    id INT PRIMARY KEY AUTO_INCREMENT,
    cv_id VARCHAR(36) NOT NULL,
    summary TEXT,
    key_skills JSON,
    experience_years INT,
    education JSON,
    strengths JSON,
    recommendations JSON,
    analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (cv_id) REFERENCES cvs(id) ON DELETE CASCADE
);
```

## Configuration

### Environment Variables (Optional)
Create a `.env` file in the project root:

```env
# Database
DATABASE_URL=mysql+pymysql://root:root1234@localhost:3306/auth_db

# Security
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Application
APP_NAME=FastAPI CV Analyzer
DEBUG=True
```

## File Upload Specifications

### Supported Formats
- PDF (`.pdf`)
- Microsoft Word (`.docx`)

### File Size Limit
- Maximum: 10MB per file

### Storage
- Development: Local filesystem (`uploads/cvs/`)
- Production: Consider AWS S3, Azure Blob Storage, or similar

## CV Analysis Features

The system analyzes CVs and extracts:

1. **Summary**: Concise overview of the CV
2. **Key Skills**: Technical and soft skills
3. **Experience Years**: Estimated professional experience
4. **Education**: Academic qualifications
5. **Strengths**: Key competencies
6. **Recommendations**: Improvement suggestions

## Security Features

- ✅ Password hashing with bcrypt
- ✅ JWT token-based authentication
- ✅ Token refresh mechanism
- ✅ CORS protection
- ✅ File type validation
- ✅ File size limits
- ✅ User-specific data access control

## CORS Configuration

The application is configured to allow requests from:
- `http://localhost:3000`
- `http://127.0.0.1:3000`

Update `app/main.py` to add more origins if needed.

## Testing

### Manual Testing
Use the interactive API documentation at http://127.0.0.1:8000/docs

### Testing with Postman
1. Import the API endpoints
2. Set up environment variables for tokens
3. Test each endpoint sequentially

## Troubleshooting

### Common Issues

**1. Database Connection Error**
```
Solution: Verify MySQL is running and credentials are correct
```

**2. Module Import Errors**
```
Solution: Ensure you're running from the BOB directory, not the app directory
```

**3. File Upload Fails**
```
Solution: Check file size (<10MB) and format (PDF/DOCX only)
```

**4. CORS Errors**
```
Solution: Add your frontend URL to the CORS allowed origins in main.py
```

**5. Token Expired**
```
Solution: Use the refresh token endpoint to get a new access token
```

## Development

### Adding New Features

1. **New Model**: Add to `app/models/`
2. **New Schema**: Add to `app/schemas/`
3. **New Service**: Add to `app/services/`
4. **New Route**: Add to `app/api/`
5. **Register Route**: Update `app/main.py`

### Code Style
- Follow PEP 8 guidelines
- Use type hints
- Add docstrings to functions
- Keep functions focused and small

## Production Deployment

### Checklist
- [ ] Change `SECRET_KEY` to a strong random value
- [ ] Set `DEBUG=False`
- [ ] Use environment variables for sensitive data
- [ ] Set up HTTPS
- [ ] Configure proper CORS origins
- [ ] Use a production database (not root user)
- [ ] Set up file storage (S3, Azure Blob, etc.)
- [ ] Implement rate limiting
- [ ] Set up logging and monitoring
- [ ] Configure backup strategy
- [ ] Use a process manager (systemd, supervisor)
- [ ] Set up reverse proxy (nginx, Apache)

## Future Enhancements

- [ ] Real-time analysis status with WebSockets
- [ ] Advanced AI/ML integration (OpenAI API)
- [ ] Job matching based on CV
- [ ] ATS compatibility scoring
- [ ] Multiple language support
- [ ] CV comparison feature
- [ ] Export analysis as PDF
- [ ] Email notifications
- [ ] Admin dashboard
- [ ] Analytics and reporting

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is proprietary and confidential.

## Support

For questions or issues:
- Check the API documentation
- Review the troubleshooting section
- Contact the development team

---

**Version**: 1.0.0  
**Last Updated**: May 23, 2026  
**Author**: Development Team