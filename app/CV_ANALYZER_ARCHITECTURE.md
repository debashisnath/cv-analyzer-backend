# CV Analyzer - System Architecture

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (React)                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   Login/     │  │  Dashboard   │  │ CV Analyzer  │          │
│  │  Register    │→ │   (Home)     │→ │    Page      │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│                                              ↓                    │
│                    ┌─────────────────────────────────┐          │
│                    │   CV Upload Component           │          │
│                    │   - Drag & Drop                 │          │
│                    │   - File Validation             │          │
│                    │   - Progress Tracking           │          │
│                    └─────────────────────────────────┘          │
│                                ↓                                  │
│                    ┌─────────────────────────────────┐          │
│                    │   CV API Service Layer          │          │
│                    │   - uploadCV()                  │          │
│                    │   - getAnalysis()               │          │
│                    │   - getHistory()                │          │
│                    └─────────────────────────────────┘          │
│                                ↓                                  │
└────────────────────────────────┼──────────────────────────────────┘
                                 ↓
                    ┌─────────────────────────────────┐
                    │      HTTP/HTTPS (Axios)         │
                    └─────────────────────────────────┘
                                 ↓
┌─────────────────────────────────────────────────────────────────┐
│                      BACKEND API (FastAPI)                       │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Authentication Middleware                    │  │
│  │              (JWT Token Validation)                       │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                ↓                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ POST /upload │  │ GET /analysis│  │ GET /history │          │
│  │              │  │    /{cv_id}  │  │              │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│         ↓                  ↓                  ↓                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              File Processing Service                      │  │
│  │  - Validate file type & size                             │  │
│  │  - Extract text from PDF/DOCX                            │  │
│  │  - Store file metadata                                   │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                ↓                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              CV Analysis Service                          │  │
│  │  - Parse CV structure                                    │  │
│  │  - Extract key information                               │  │
│  │  - Generate summary                                      │  │
│  │  - Identify skills & experience                          │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                ↓                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              AI/ML Integration                            │  │
│  │  - OpenAI API / Custom Model                             │  │
│  │  - NLP Processing                                        │  │
│  │  - Skill Extraction                                      │  │
│  │  - Summary Generation                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                ↓                                  │
└────────────────────────────────┼──────────────────────────────────┘
                                 ↓
┌─────────────────────────────────────────────────────────────────┐
│                      DATA LAYER                                  │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐         ┌──────────────┐                      │
│  │   Database   │         │ File Storage │                      │
│  │   (MySQL)    │         │  (S3/Local)  │                      │
│  │              │         │              │                      │
│  │ - Users      │         │ - CV Files   │                      │
│  │ - CVs        │         │ - Originals  │                      │
│  │ - Analyses   │         │              │                      │
│  └──────────────┘         └──────────────┘                      │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Component Interaction Flow

### Upload Flow
```
User Action → CVUpload Component → cvApi.uploadCV()
                                         ↓
                                   POST /api/v1/cv/upload
                                         ↓
                                   Backend receives file
                                         ↓
                                   Validate & Store
                                         ↓
                                   Queue for Analysis
                                         ↓
                                   Return cv_id & status
                                         ↓
                                   Frontend polls for status
                                         ↓
                                   GET /api/v1/cv/analysis/{cv_id}
                                         ↓
                                   Display Results
```

### Analysis Flow
```
Backend Queue → Extract Text → Parse Structure
                                      ↓
                              AI/ML Processing
                                      ↓
                              Generate Summary
                                      ↓
                              Extract Skills
                                      ↓
                              Identify Experience
                                      ↓
                              Store Analysis
                                      ↓
                              Update Status
                                      ↓
                              Notify Frontend
```

---

## Database Schema

### Users Table (Existing)
```sql
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### CVs Table (New)
```sql
CREATE TABLE cvs (
    id VARCHAR(36) PRIMARY KEY,  -- UUID
    user_id INT NOT NULL,
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size INT NOT NULL,
    file_type VARCHAR(50) NOT NULL,
    status ENUM('uploaded', 'processing', 'completed', 'failed') DEFAULT 'uploaded',
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_status (status)
);
```

### CV Analyses Table (New)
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
    FOREIGN KEY (cv_id) REFERENCES cvs(id) ON DELETE CASCADE,
    INDEX idx_cv_id (cv_id)
);
```

---

## API Endpoints Summary

| Method | Endpoint | Purpose | Auth Required |
|--------|----------|---------|---------------|
| POST | `/api/v1/cv/upload` | Upload CV file | Yes |
| GET | `/api/v1/cv/analysis/{cv_id}` | Get analysis results | Yes |
| GET | `/api/v1/cv/history` | List user's CVs | Yes |
| DELETE | `/api/v1/cv/{cv_id}` | Delete CV | Yes |
| GET | `/api/v1/cv/download/{cv_id}` | Download original CV | Yes |
| GET | `/api/v1/cv/status/{cv_id}` | Check analysis status | Yes |

---

## State Management

### CV Context (Optional)
```javascript
const CVContext = {
  uploadedCVs: [],
  currentAnalysis: null,
  uploadProgress: 0,
  isUploading: false,
  isAnalyzing: false,
  error: null
}
```

### Component State
```javascript
// CVUpload Component
{
  selectedFile: null,
  isDragging: false,
  uploadProgress: 0,
  error: null
}

// CVAnalyzer Page
{
  recentAnalyses: [],
  loading: false,
  error: null
}

// CVHistory Page
{
  cvList: [],
  currentPage: 1,
  totalPages: 1,
  loading: false
}
```

---

## File Processing Pipeline

```
1. File Upload
   ↓
2. Validation
   - Check file type (PDF, DOCX)
   - Check file size (< 10MB)
   - Virus scan (optional)
   ↓
3. Storage
   - Save to file system/S3
   - Generate unique filename
   - Store metadata in database
   ↓
4. Text Extraction
   - PDF: Use PyPDF2 or pdfplumber
   - DOCX: Use python-docx
   ↓
5. Preprocessing
   - Clean text
   - Remove formatting
   - Normalize whitespace
   ↓
6. Analysis
   - Send to AI/ML service
   - Parse response
   - Structure data
   ↓
7. Storage
   - Save analysis to database
   - Update CV status
   ↓
8. Notification
   - Update frontend
   - Send email (optional)
```

---

## Security Measures

1. **Authentication**
   - JWT token validation on all endpoints
   - User can only access their own CVs

2. **File Validation**
   - Whitelist file types
   - Check magic numbers (not just extension)
   - Limit file size

3. **Storage Security**
   - Encrypt files at rest
   - Secure file paths (no directory traversal)
   - Temporary file cleanup

4. **Data Privacy**
   - No sharing without permission
   - Option to delete permanently
   - GDPR compliance

---

## Error Handling Strategy

### Frontend Errors
- File too large
- Invalid file type
- Network errors
- Upload timeout
- Analysis failed

### Backend Errors
- File processing errors
- AI/ML service errors
- Database errors
- Storage errors

### Error Response Format
```json
{
  "error": {
    "code": "FILE_TOO_LARGE",
    "message": "File size exceeds 10MB limit",
    "details": {
      "max_size": 10485760,
      "actual_size": 15728640
    }
  }
}
```

---

## Performance Considerations

1. **File Upload**
   - Chunked upload for large files
   - Progress tracking
   - Resume capability

2. **Analysis**
   - Queue system for processing
   - Background jobs
   - Caching results

3. **Frontend**
   - Lazy loading
   - Pagination
   - Optimistic updates

---

## Monitoring & Logging

### Metrics to Track
- Upload success rate
- Average analysis time
- Error rates by type
- User engagement
- Storage usage

### Logging Points
- File uploads
- Analysis requests
- Errors and exceptions
- User actions
- API calls

---

## Deployment Considerations

1. **File Storage**
   - Development: Local filesystem
   - Production: AWS S3 or similar

2. **AI/ML Service**
   - Development: Mock responses
   - Production: OpenAI API or custom model

3. **Queue System**
   - Development: In-memory
   - Production: Redis/RabbitMQ

4. **Database**
   - Development: Local MySQL
   - Production: Managed MySQL (RDS)

---

## Testing Strategy

### Unit Tests
- File validation logic
- Text extraction
- API service methods

### Integration Tests
- Upload to storage
- Database operations
- AI/ML integration

### E2E Tests
- Complete upload flow
- Analysis retrieval
- History management

---

## Future Enhancements

1. **Real-time Updates**
   - WebSocket for live status
   - Push notifications

2. **Advanced Analysis**
   - Job matching
   - Skill gap analysis
   - ATS compatibility score

3. **Collaboration**
   - Share analyses
   - Team workspaces
   - Comments

4. **Export Options**
   - PDF reports
   - JSON data
   - CSV exports