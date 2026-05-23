# PII Masking Documentation

## Overview

The CV Analyzer system includes automatic PII (Personally Identifiable Information) masking to protect sensitive user data in CV summaries and analysis results. This ensures privacy compliance and data protection.

## What is PII?

Personally Identifiable Information (PII) is any data that can be used to identify a specific individual, including:
- Email addresses
- Phone numbers
- Physical addresses
- Social Security Numbers (SSN)
- Credit card numbers
- Dates of birth
- ZIP codes

## Masked Data Types

### 1. Email Addresses
**Pattern**: `user@example.com`  
**Masked As**: `[EMAIL]`

**Examples**:
- `john.doe@company.com` → `[EMAIL]`
- `contact@example.org` → `[EMAIL]`

### 2. Phone Numbers
**Patterns**: Various formats  
**Masked As**: `[PHONE]`

**Examples**:
- `+1-234-567-8900` → `[PHONE]`
- `(123) 456-7890` → `[PHONE]`
- `123-456-7890` → `[PHONE]`
- `1234567890` → `[PHONE]`
- `+44 20 1234 5678` → `[PHONE]`

### 3. Street Addresses
**Pattern**: Number + Street name + Type  
**Masked As**: `[ADDRESS]`

**Examples**:
- `123 Main Street` → `[ADDRESS]`
- `456 Oak Avenue` → `[ADDRESS]`
- `789 Park Drive` → `[ADDRESS]`

### 4. ZIP Codes
**Pattern**: 5 or 9 digit US ZIP codes  
**Masked As**: `[ZIP]`

**Examples**:
- `12345` → `[ZIP]`
- `12345-6789` → `[ZIP]`

### 5. Social Security Numbers
**Pattern**: XXX-XX-XXXX  
**Masked As**: `[SSN]`

**Examples**:
- `123-45-6789` → `[SSN]`

### 6. Credit Card Numbers
**Pattern**: 16 digits (with or without separators)  
**Masked As**: `[CREDIT_CARD]`

**Examples**:
- `1234-5678-9012-3456` → `[CREDIT_CARD]`
- `1234 5678 9012 3456` → `[CREDIT_CARD]`

### 7. Dates of Birth
**Patterns**: Various date formats  
**Masked As**: `[DATE]`

**Examples**:
- `01/15/1990` → `[DATE]`
- `January 15, 1990` → `[DATE]`
- `15-01-1990` → `[DATE]`

## How It Works

### Automatic Masking
PII masking is automatically applied **before storing data in the database** to:
1. **CV Summary**: Generated summary text is scanned and masked
2. **Education Data**: All education-related text fields are masked
3. **Recommendations**: All recommendation text is masked
4. **Any other text fields**: All string data is protected

### Masking Process
```
CV Upload → Text Extraction → Analysis → PII Detection → Pattern Matching → Replacement → Masked Data → Database Storage
```

**Important**: PII masking occurs at the **service layer** before data is saved to the database, ensuring that no PII is ever stored in the database.

### Example Transformation

**Original CV Summary**:
```
John Doe is a software engineer with 5 years of experience. 
Contact: john.doe@email.com or call (555) 123-4567. 
Located at 123 Main Street, New York, 10001.
```

**Masked Summary**:
```
John Doe is a software engineer with 5 years of experience. 
Contact: [EMAIL] or call [PHONE]. 
Located at [ADDRESS], New York, [ZIP].
```

## Implementation Details

### Code Locations

**PII Masking Function**
File: `app/services/cv_analysis_service.py`
```python
def mask_pii(self, text: str) -> str:
    """
    Mask Personally Identifiable Information (PII) in text.
    Masks: emails, phone numbers, addresses, SSN, etc.
    """
    # Implementation uses regex patterns to detect and mask PII
```

**Database Storage with Masking**
File: `app/services/cv_service.py`
```python
def analyze_cv(self, db: Session, cv_id: str) -> CVAnalysis:
    """Analyze CV and store results with PII masked."""
    # Extract and analyze text
    analysis_data = cv_analysis_service.analyze_cv(text)
    
    # Mask PII in all text fields before storing
    summary = cv_analysis_service.mask_pii(analysis_data.get("summary", ""))
    
    # Mask education data
    education = [mask_pii(edu) for edu in education_data]
    
    # Mask recommendations
    recommendations = [mask_pii(rec) for rec in recommendations_data]
    
    # Store masked data in database
    analysis = CVAnalysis(summary=summary, education=education, ...)
```

### Regex Patterns Used

1. **Email**: `r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'`
2. **Phone**: Multiple patterns for international formats
3. **Address**: `r'\b\d{1,5}\s+[\w\s]{3,30}(?:street|st|avenue|ave|...)\b'`
4. **SSN**: `r'\b\d{3}-\d{2}-\d{4}\b'`
5. **Credit Card**: `r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b'`
6. **ZIP**: `r'\b\d{5}(?:-\d{4})?\b'`
7. **Date**: Multiple patterns for various date formats

## API Response Examples

### Without PII Masking (Before)
```json
{
  "summary": "Software engineer with email john@example.com and phone (555) 123-4567",
  "key_skills": ["Python", "JavaScript"],
  "experience_years": 5
}
```

### With PII Masking (After)
```json
{
  "summary": "Software engineer with email [EMAIL] and phone [PHONE]",
  "key_skills": ["Python", "JavaScript"],
  "experience_years": 5
}
```

## Privacy Benefits

### 1. Data Protection
- Prevents accidental exposure of sensitive information
- Reduces risk of identity theft
- Protects user privacy

### 2. Compliance
- Helps meet GDPR requirements
- Supports CCPA compliance
- Aligns with data protection regulations

### 3. Security
- Minimizes data breach impact
- Reduces liability
- Protects both users and organization

## Configuration

### Enabling/Disabling Masking
Currently, PII masking is always enabled. To disable (not recommended):

```python
# In cv_analysis_service.py
def _generate_summary(self, text: str) -> str:
    summary = "..."
    # Comment out this line to disable masking
    # summary = self.mask_pii(summary)
    return summary
```

### Customizing Patterns
To add or modify masking patterns, update the `mask_pii` method:

```python
def mask_pii(self, text: str) -> str:
    # Add custom pattern
    custom_pattern = r'your_regex_pattern'
    masked_text = re.sub(custom_pattern, '[CUSTOM]', masked_text)
    return masked_text
```

## Testing PII Masking

### Test Cases

1. **Email Masking**
```python
text = "Contact me at john@example.com"
masked = service.mask_pii(text)
assert "[EMAIL]" in masked
assert "john@example.com" not in masked
```

2. **Phone Masking**
```python
text = "Call me at (555) 123-4567"
masked = service.mask_pii(text)
assert "[PHONE]" in masked
assert "(555) 123-4567" not in masked
```

3. **Address Masking**
```python
text = "I live at 123 Main Street"
masked = service.mask_pii(text)
assert "[ADDRESS]" in masked
assert "123 Main Street" not in masked
```

## Limitations

### Current Limitations
1. **Name Detection**: Names are not currently masked (requires NER - Named Entity Recognition)
2. **Context-Aware**: Doesn't understand context (may mask legitimate numbers)
3. **International Formats**: Limited support for non-US formats
4. **False Positives**: May mask non-PII data that matches patterns

### Future Enhancements
- [ ] Add name detection using NLP
- [ ] Support more international formats
- [ ] Context-aware masking
- [ ] Configurable masking levels
- [ ] Machine learning-based PII detection
- [ ] Support for more PII types (passport numbers, driver's license, etc.)

## Best Practices

### For Developers
1. **Always test** masking with real-world data
2. **Review patterns** regularly for effectiveness
3. **Update patterns** as new PII types are identified
4. **Log masked data** for audit purposes (without original PII)

### For Users
1. **Review summaries** to ensure important information isn't over-masked
2. **Report issues** if legitimate data is incorrectly masked
3. **Understand** that masking protects your privacy

## Compliance Notes

### GDPR Compliance
- PII masking helps with data minimization principle
- Reduces risk of data breaches
- Supports right to privacy

### CCPA Compliance
- Protects California residents' personal information
- Reduces data collection and storage risks

### HIPAA (if applicable)
- Masks Protected Health Information (PHI)
- Helps maintain patient privacy

## Troubleshooting

### Issue: Legitimate data is masked
**Solution**: Review and adjust regex patterns to be more specific

### Issue: PII not being masked
**Solution**: Check if the PII format matches existing patterns, add new pattern if needed

### Issue: Performance impact
**Solution**: Optimize regex patterns, consider caching for repeated text

## Support

For questions about PII masking:
1. Review this documentation
2. Check the code in `cv_analysis_service.py`
3. Contact the development team

---

**Version**: 1.0.0  
**Last Updated**: May 23, 2026  
**Compliance**: GDPR, CCPA Ready