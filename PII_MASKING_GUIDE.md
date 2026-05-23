# PII Masking Implementation Guide

## Overview

This document describes the Personally Identifiable Information (PII) masking implementation in the CV Analyzer application. PII masking is crucial for protecting user privacy and complying with data protection regulations like GDPR, CCPA, and other privacy laws.

## What is PII?

Personally Identifiable Information (PII) includes any data that can be used to identify an individual, such as:
- Names
- Email addresses
- Phone numbers
- Physical addresses
- Social Security Numbers (SSN)
- Government ID numbers (Aadhaar, PAN, etc.)
- Dates of birth
- Credit card numbers
- Location information

## Implementation Details

### 1. PII Masking Function

The `mask_pii()` function in `services/cv_analysis_service.py` automatically masks PII in text before storing it in the database.

**Masked PII Types:**

| PII Type | Pattern | Replacement Token |
|----------|---------|-------------------|
| Email addresses | user@example.com | [EMAIL] |
| Phone numbers | +91-9876543210, (123) 456-7890 | [PHONE] |
| Names | Capitalized words at text start | [NAME] |
| Locations | City, State (e.g., Bangalore,KA) | [LOCATION] |
| SSN | XXX-XX-XXXX | [SSN] |
| Aadhaar (Indian ID) | XXXX XXXX XXXX | [ID_NUMBER] |
| PAN (Indian Tax ID) | ABCDE1234F | [PAN] |
| Credit Cards | XXXX XXXX XXXX XXXX | [CREDIT_CARD] |
| Addresses | Street addresses | [ADDRESS] |
| Postal Codes | ZIP/PIN codes | [POSTAL_CODE] |
| Dates | Various date formats | [DATE] |

### 2. Where PII Masking is Applied

PII masking is automatically applied to the following fields before database storage:

1. **Summary** - The CV summary text
2. **Education** - Degree information and institution names
3. **Recommendations** - Generated recommendations text

**Code Location:** `services/cv_service.py` - `analyze_cv()` method (lines 85-113)

### 3. Data Flow

```
CV Upload → Text Extraction → Analysis → PII Masking → Database Storage
```

**Step-by-step:**
1. User uploads CV file
2. Text is extracted from PDF/DOCX
3. CV is analyzed to extract information
4. **PII masking is applied to all text fields**
5. Masked data is stored in the database
6. Original file is stored securely (access controlled)

### 4. Regular Expressions Used

The implementation uses Python's `re` module with the following patterns:

```python
# Email
r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'

# Phone (Indian/International)
r'\+?\d{1,3}[-.\s]?\(?\d{3,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{4}'
r'\b\d{10}\b'

# Names (at text start)
r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})'

# Location (City, State)
r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z]{2}\b'

# And more...
```

## Cleaning Existing Data

If you have existing data in the database that contains unmasked PII, use the provided SQL script:

### Running the Cleanup Script

**⚠️ IMPORTANT: Create a backup before running this script!**

```bash
# Create backup (PostgreSQL)
pg_dump -U your_user -d your_database -t cv_analyses > cv_analyses_backup.sql

# Run the masking script
psql -U your_user -d your_database -f mask_existing_pii.sql
```

**Script Location:** `mask_existing_pii.sql`

### What the Script Does

1. Creates a temporary PostgreSQL function `mask_pii_in_text()`
2. Updates all existing `summary` fields
3. Updates JSON fields (`education`, `recommendations`)
4. Drops the temporary function
5. Shows a preview of masked data

## Testing PII Masking

### Manual Testing

1. **Upload a test CV** with known PII:
   ```
   John Doe
   Email: john.doe@example.com
   Phone: +91-9876543210
   Location: Bangalore, KA
   ```

2. **Check the analysis results:**
   ```bash
   curl -X GET "http://localhost:8000/api/cv/analysis/{cv_id}" \
        -H "Authorization: Bearer {token}"
   ```

3. **Verify masked output:**
   ```json
   {
     "summary": "[NAME] [PHONE]\nResearch and Development Engineer [LOCATION]...",
     "education": [
       {"degree": "[NAME] University..."}
     ]
   }
   ```

### Automated Testing

Create test cases in your test suite:

```python
def test_pii_masking():
    from app.services.cv_analysis_service import cv_analysis_service
    
    text = "John Doe john@example.com +91-9876543210 Bangalore,KA"
    masked = cv_analysis_service.mask_pii(text)
    
    assert "john@example.com" not in masked
    assert "[EMAIL]" in masked
    assert "+91-9876543210" not in masked
    assert "[PHONE]" in masked
    assert "Bangalore,KA" not in masked
    assert "[LOCATION]" in masked
```

## Compliance Considerations

### GDPR (General Data Protection Regulation)

- ✅ Data minimization: Only necessary data is stored
- ✅ Purpose limitation: PII is masked for analysis purposes
- ✅ Storage limitation: Original files can be deleted after analysis
- ✅ Right to erasure: Users can delete their CVs

### CCPA (California Consumer Privacy Act)

- ✅ Transparency: Users are informed about data processing
- ✅ Data security: PII is masked before storage
- ✅ Right to deletion: Users can delete their data

### Best Practices

1. **Regular Audits**: Periodically check database for unmasked PII
2. **Access Control**: Limit who can access original CV files
3. **Encryption**: Use encryption for data at rest and in transit
4. **Logging**: Log PII access for audit trails
5. **Data Retention**: Implement policies to delete old data

## Limitations

### Current Limitations

1. **Name Detection**: Only detects names at the beginning of text
2. **Context-Aware Masking**: Doesn't understand context (may mask non-PII)
3. **Language Support**: Primarily designed for English text
4. **False Positives**: May mask some non-PII data

### Future Improvements

1. **ML-Based Detection**: Use NLP models for better PII detection
2. **Multi-Language Support**: Support for non-English CVs
3. **Configurable Masking**: Allow users to configure masking rules
4. **Audit Logging**: Track when PII is accessed
5. **Differential Privacy**: Add noise to aggregated statistics

## Troubleshooting

### Issue: PII Still Visible in Database

**Solution:**
1. Check if the masking function is being called
2. Run the cleanup script: `mask_existing_pii.sql`
3. Verify regex patterns match your PII format

### Issue: Too Much Data Being Masked

**Solution:**
1. Review and adjust regex patterns in `mask_pii()` function
2. Add exceptions for specific patterns
3. Use more specific patterns to reduce false positives

### Issue: Performance Impact

**Solution:**
1. Optimize regex patterns
2. Consider caching masked results
3. Use database-level masking for large datasets

## API Response Examples

### Before PII Masking (❌ Insecure)
```json
{
  "summary": "Gaurav Suman [PHONE]\nResearch and Development Engineer Bangalore,KA\nMail2gauravsuman@gmail.com"
}
```

### After PII Masking (✅ Secure)
```json
{
  "summary": "[NAME] [PHONE]\nResearch and Development Engineer [LOCATION]\n[EMAIL]"
}
```

## Maintenance

### Regular Tasks

1. **Weekly**: Review logs for PII exposure incidents
2. **Monthly**: Run database audit to check for unmasked PII
3. **Quarterly**: Update regex patterns based on new PII formats
4. **Annually**: Review and update compliance documentation

### Updating Masking Rules

To add new PII patterns:

1. Edit `services/cv_analysis_service.py`
2. Add new regex pattern to `mask_pii()` function
3. Update this documentation
4. Run tests to verify
5. Update the SQL cleanup script if needed

## Support

For questions or issues related to PII masking:

1. Check this documentation
2. Review the code in `services/cv_analysis_service.py`
3. Check application logs for errors
4. Contact the development team

## References

- [GDPR Official Text](https://gdpr-info.eu/)
- [CCPA Official Text](https://oag.ca.gov/privacy/ccpa)
- [OWASP Data Protection Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Data_Protection_Cheat_Sheet.html)
- [Python re module documentation](https://docs.python.org/3/library/re.html)

---

**Last Updated:** 2026-05-23  
**Version:** 1.0  
**Maintained by:** Development Team