-- Script to clean up old CV analyses that were created before PII masking was implemented
-- Run this script to remove old analyses so they can be re-analyzed with PII masking

USE auth_db;

-- Show current analyses (for reference)
SELECT cv_id, LEFT(summary, 100) as summary_preview, analyzed_at 
FROM cv_analyses 
ORDER BY analyzed_at DESC;

-- Delete all existing CV analyses
-- They will be re-created with PII masking when CVs are re-uploaded or re-analyzed
DELETE FROM cv_analyses;

-- Optionally, also delete the CV files to force re-upload
-- Uncomment the line below if you want to delete all CVs
-- DELETE FROM cvs;

-- Verify deletion
SELECT COUNT(*) as remaining_analyses FROM cv_analyses;
SELECT COUNT(*) as remaining_cvs FROM cvs;

-- Note: After running this script:
-- 1. Restart the server to load the new code with PII masking
-- 2. Re-upload CVs or trigger re-analysis
-- 3. New analyses will have PII properly masked

-- Made with Bob
