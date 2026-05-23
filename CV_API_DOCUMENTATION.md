# CV Analyzer API Documentation

## Base URL
```
http://127.0.0.1:8000
```

## Authentication
All CV endpoints require authentication. Include the access token in the Authorization header:
```
Authorization: Bearer <access_token>
```

---

## CV Analyzer Endpoints

### 1. Upload CV
Upload a CV file for analysis.

**Endpoint:** `POST /api/v1/cv/upload`

**Headers:**
```
Authorization: Bearer <access_token>
Content-Type: multipart/form-data
```

**Request Body (Form Data):**
- `file`: CV file (PDF or DOCX, max 10MB)

**Success Response (201 Created):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "a1b2c3d4-e5f6-7890-abcd-ef1234567890.pdf",
  "original_filename": "john_doe_resume.pdf",
  "file_size": 245678,
  "file_type": "application/pdf",
  "status": "completed",
  "uploaded_at": "2026-05-23T10:30:00.000Z"
}
```

**Error Responses:**
- `400 Bad Request`: Invalid file type or size
- `401 Unauthorized`: Missing or invalid token

**Supported File Types:**
- PDF (`.pdf`)
- Microsoft Word (`.docx`)

**File Size Limit:** 10MB

---

### 2. Get CV Status
Check the processing status of an uploaded CV.

**Endpoint:** `GET /api/v1/cv/status/{cv_id}`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "uploaded_at": "2026-05-23T10:30:00.000Z"
}
```

**Status Values:**
- `uploaded`: File uploaded, waiting for analysis
- `processing`: Analysis in progress
- `completed`: Analysis completed successfully
- `failed`: Analysis failed

**Error Responses:**
- `404 Not Found`: CV not found
- `401 Unauthorized`: Missing or invalid token

---

### 3. Get CV Analysis
Retrieve the analysis results for a CV.

**Endpoint:** `GET /api/v1/cv/analysis/{cv_id}`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "id": 1,
  "cv_id": "550e8400-e29b-41d4-a716-446655440000",
  "summary": "Experienced software engineer with 5+ years in full-stack development...",
  "key_skills": [
    "Python",
    "Javascript",
    "React",
    "Node",
    "SQL",
    "Docker",
    "AWS"
  ],
  "experience_years": 5,
  "education": [
    {
      "degree": "Bachelor of Science in Computer Science"
    },
    {
      "degree": "Master of Science in Software Engineering"
    }
  ],
  "strengths": [
    "Leadership",
    "Problem Solving",
    "Team Player",
    "Analytical",
    "Communication"
  ],
  "recommendations": [
    "Highlight specific achievements and quantifiable results",
    "Include metrics and numbers to demonstrate impact"
  ],
  "analyzed_at": "2026-05-23T10:30:15.000Z"
}
```

**Error Responses:**
- `404 Not Found`: Analysis not found or not yet completed
- `401 Unauthorized`: Missing or invalid token

---

### 4. Get CV Details
Get detailed information about a CV including analysis if available.

**Endpoint:** `GET /api/v1/cv/{cv_id}`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (200 OK):**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "filename": "a1b2c3d4-e5f6-7890-abcd-ef1234567890.pdf",
  "original_filename": "john_doe_resume.pdf",
  "file_size": 245678,
  "file_type": "application/pdf",
  "status": "completed",
  "uploaded_at": "2026-05-23T10:30:00.000Z",
  "analysis": {
    "id": 1,
    "cv_id": "550e8400-e29b-41d4-a716-446655440000",
    "summary": "Experienced software engineer...",
    "key_skills": ["Python", "Javascript", "React"],
    "experience_years": 5,
    "education": [...],
    "strengths": [...],
    "recommendations": [...],
    "analyzed_at": "2026-05-23T10:30:15.000Z"
  }
}
```

**Error Responses:**
- `404 Not Found`: CV not found
- `401 Unauthorized`: Missing or invalid token

---

### 5. Get CV History
List all CVs uploaded by the current user with pagination.

**Endpoint:** `GET /api/v1/cv/`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Query Parameters:**
- `page` (optional): Page number (default: 1, min: 1)
- `page_size` (optional): Items per page (default: 10, min: 1, max: 100)

**Example:** `GET /api/v1/cv/?page=1&page_size=10`

**Success Response (200 OK):**
```json
{
  "cvs": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "original_filename": "john_doe_resume.pdf",
      "file_size": 245678,
      "file_type": "application/pdf",
      "status": "completed",
      "uploaded_at": "2026-05-23T10:30:00.000Z",
      "has_analysis": true
    },
    {
      "id": "660e8400-e29b-41d4-a716-446655440001",
      "original_filename": "jane_smith_cv.docx",
      "file_size": 189234,
      "file_type": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
      "status": "processing",
      "uploaded_at": "2026-05-23T09:15:00.000Z",
      "has_analysis": false
    }
  ],
  "total": 15,
  "page": 1,
  "page_size": 10
}
```

**Error Responses:**
- `401 Unauthorized`: Missing or invalid token

---

### 6. Delete CV
Delete a CV and its analysis.

**Endpoint:** `DELETE /api/v1/cv/{cv_id}`

**Headers:**
```
Authorization: Bearer <access_token>
```

**Success Response (204 No Content)**
- No response body

**Error Responses:**
- `404 Not Found`: CV not found
- `401 Unauthorized`: Missing or invalid token

---

## Complete Workflow Example

### Step 1: Login
```javascript
const loginResponse = await fetch('http://127.0.0.1:8000/api/v1/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    email: 'user@example.com',
    password: 'password123'
  })
});

const { access_token } = await loginResponse.json();
```

### Step 2: Upload CV
```javascript
const formData = new FormData();
formData.append('file', cvFile); // cvFile is a File object

const uploadResponse = await fetch('http://127.0.0.1:8000/api/v1/cv/upload', {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${access_token}`
  },
  body: formData
});

const cvData = await uploadResponse.json();
const cvId = cvData.id;
```

### Step 3: Check Status (Optional)
```javascript
const statusResponse = await fetch(
  `http://127.0.0.1:8000/api/v1/cv/status/${cvId}`,
  {
    headers: {
      'Authorization': `Bearer ${access_token}`
    }
  }
);

const statusData = await statusResponse.json();
console.log('Status:', statusData.status);
```

### Step 4: Get Analysis Results
```javascript
const analysisResponse = await fetch(
  `http://127.0.0.1:8000/api/v1/cv/analysis/${cvId}`,
  {
    headers: {
      'Authorization': `Bearer ${access_token}`
    }
  }
);

const analysis = await analysisResponse.json();
console.log('Summary:', analysis.summary);
console.log('Skills:', analysis.key_skills);
console.log('Experience:', analysis.experience_years, 'years');
```

### Step 5: View History
```javascript
const historyResponse = await fetch(
  'http://127.0.0.1:8000/api/v1/cv/?page=1&page_size=10',
  {
    headers: {
      'Authorization': `Bearer ${access_token}`
    }
  }
);

const history = await historyResponse.json();
console.log('Total CVs:', history.total);
console.log('CVs:', history.cvs);
```

---

## Error Handling

All error responses follow this format:
```json
{
  "detail": "Error message description"
}
```

### Common Error Codes
- `400 Bad Request`: Invalid request data
- `401 Unauthorized`: Authentication failed or token invalid
- `403 Forbidden`: User account inactive
- `404 Not Found`: Resource not found
- `413 Payload Too Large`: File size exceeds limit

---

## Analysis Features

The CV analysis extracts and provides:

1. **Summary**: Concise overview of the CV content
2. **Key Skills**: Technical and soft skills identified
3. **Experience Years**: Estimated years of professional experience
4. **Education**: Academic qualifications and degrees
5. **Strengths**: Key strengths and competencies
6. **Recommendations**: Suggestions for CV improvement

---

## Best Practices

### File Upload
1. **Validate file type** on the client side before uploading
2. **Check file size** (max 10MB) before upload
3. **Show upload progress** for better UX
4. **Handle upload errors** gracefully

### Analysis Retrieval
1. **Poll for status** if analysis takes time
2. **Cache analysis results** to reduce API calls
3. **Handle incomplete analysis** (status: processing/failed)

### Security
1. **Always use HTTPS** in production
2. **Store tokens securely** (httpOnly cookies recommended)
3. **Refresh tokens** before they expire
4. **Clear tokens** on logout

---

## Rate Limiting

Currently, there are no rate limits, but consider implementing:
- Max 10 uploads per hour per user
- Max 100 API calls per minute per user

---

## File Storage

- **Development**: Files stored locally in `uploads/cvs/`
- **Production**: Consider using cloud storage (AWS S3, Azure Blob, etc.)

---

## Support

For questions or issues:
- Check the interactive API docs: http://127.0.0.1:8000/docs
- Review the main API documentation: `API_DOCUMENTATION.md`

**Last Updated:** May 23, 2026