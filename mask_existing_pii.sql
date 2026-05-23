-- Script to mask PII in existing CV analysis records
-- This script should be run to clean up any existing PII data in the database

-- Backup recommendation: Create a backup before running this script
-- pg_dump -U your_user -d your_database -t cv_analyses > cv_analyses_backup.sql

-- Update summary field to mask PII
-- Note: This is a PostgreSQL-specific approach using regex functions
-- For other databases, you may need to adjust the syntax

-- Create a temporary function to mask PII in text
CREATE OR REPLACE FUNCTION mask_pii_in_text(input_text TEXT) 
RETURNS TEXT AS $$
DECLARE
    masked_text TEXT;
BEGIN
    IF input_text IS NULL OR input_text = '' THEN
        RETURN input_text;
    END IF;
    
    masked_text := input_text;
    
    -- Mask email addresses (improved pattern to handle emails starting with numbers)
    masked_text := regexp_replace(masked_text,
        '[A-Za-z0-9][A-Za-z0-9._%+-]*@[A-Za-z0-9][A-Za-z0-9.-]*\.[A-Za-z]{2,}',
        '[EMAIL]', 'g');
    
    -- Mask phone numbers (10 digits)
    masked_text := regexp_replace(masked_text, 
        '\m\d{10}\M', 
        '[PHONE]', 'g');
    
    -- Mask phone numbers with separators
    masked_text := regexp_replace(masked_text, 
        '\+?\d{1,3}[-.\s]?\(?\d{3,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{4}', 
        '[PHONE]', 'g');
    
    -- Mask potential names at the beginning (capitalized words)
    masked_text := regexp_replace(masked_text, 
        '^([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})', 
        '[NAME]', 'gm');
    
    -- Mask city, state combinations (e.g., "Bangalore,KA")
    masked_text := regexp_replace(masked_text, 
        '\m[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z]{2}\M', 
        '[LOCATION]', 'g');
    
    -- Mask SSN
    masked_text := regexp_replace(masked_text, 
        '\m\d{3}-\d{2}-\d{4}\M', 
        '[SSN]', 'g');
    
    -- Mask Aadhaar numbers (Indian ID)
    masked_text := regexp_replace(masked_text, 
        '\m\d{4}\s?\d{4}\s?\d{4}\M', 
        '[ID_NUMBER]', 'g');
    
    -- Mask PAN numbers (Indian tax ID)
    masked_text := regexp_replace(masked_text, 
        '\m[A-Z]{5}\d{4}[A-Z]\M', 
        '[PAN]', 'g');
    
    -- Mask ZIP/PIN codes
    masked_text := regexp_replace(masked_text, 
        '\m\d{5,6}(?:-\d{4})?\M', 
        '[POSTAL_CODE]', 'g');
    
    -- Mask dates
    masked_text := regexp_replace(masked_text, 
        '\m\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\M', 
        '[DATE]', 'g');
    
    RETURN masked_text;
END;
$$ LANGUAGE plpgsql;

-- Update all existing summary fields
UPDATE cv_analyses 
SET summary = mask_pii_in_text(summary)
WHERE summary IS NOT NULL AND summary != '';

-- Update education field (JSON field)
-- This updates the 'degree' field within the JSON array
UPDATE cv_analyses
SET education = (
    SELECT jsonb_agg(
        CASE 
            WHEN jsonb_typeof(elem) = 'object' THEN
                jsonb_set(
                    elem,
                    '{degree}',
                    to_jsonb(mask_pii_in_text(elem->>'degree'))
                )
            ELSE elem
        END
    )
    FROM jsonb_array_elements(education::jsonb) AS elem
)
WHERE education IS NOT NULL 
  AND jsonb_typeof(education::jsonb) = 'array';

-- Update recommendations field (JSON array of strings)
UPDATE cv_analyses
SET recommendations = (
    SELECT jsonb_agg(
        to_jsonb(mask_pii_in_text(elem::text))
    )
    FROM jsonb_array_elements_text(recommendations::jsonb) AS elem
)
WHERE recommendations IS NOT NULL 
  AND jsonb_typeof(recommendations::jsonb) = 'array';

-- Drop the temporary function
DROP FUNCTION IF EXISTS mask_pii_in_text(TEXT);

-- Verify the changes
SELECT 
    id,
    cv_id,
    LEFT(summary, 100) as summary_preview,
    education,
    recommendations,
    analyzed_at
FROM cv_analyses
ORDER BY analyzed_at DESC
LIMIT 10;

-- Output message
DO $$
BEGIN
    RAISE NOTICE 'PII masking completed successfully!';
    RAISE NOTICE 'Please review the results above to ensure PII has been properly masked.';
    RAISE NOTICE 'If you need to restore data, use the backup created before running this script.';
END $$;

-- Made with Bob
