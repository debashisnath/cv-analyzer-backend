import json
import re
from pathlib import Path
from typing import Any

import PyPDF2
from docx import Document


class CVAnalysisService:
    """Service for analyzing CV content."""

    def extract_text_from_pdf(self, file_path: str) -> str:
        """Extract text from PDF file."""
        text = ""
        try:
            with open(file_path, "rb") as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise ValueError(f"Failed to extract text from PDF: {str(e)}")
        return text

    def extract_text_from_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        text = ""
        try:
            doc = Document(file_path)
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
        except Exception as e:
            raise ValueError(f"Failed to extract text from DOCX: {str(e)}")
        return text

    def extract_text(self, file_path: str, file_type: str) -> str:
        """Extract text based on file type."""
        if file_type.lower() in ["application/pdf", "pdf"]:
            return self.extract_text_from_pdf(file_path)
        elif file_type.lower() in [
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "docx",
        ]:
            return self.extract_text_from_docx(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_type}")

    def mask_pii(self, text: str) -> str:
        """
        Mask Personally Identifiable Information (PII) in text.
        Masks: emails, phone numbers, addresses, SSN, names, locations, etc.
        Order matters: More specific patterns should be matched before general ones.
        """
        if not text:
            return text
        
        masked_text = text
        
        # Mask email addresses (do this first to avoid partial masking)
        # Updated pattern to handle emails with numbers at start and various formats
        email_pattern = r'[A-Za-z0-9][A-Za-z0-9._%+-]*@[A-Za-z0-9][A-Za-z0-9.-]*\.[A-Za-z]{2,}'
        masked_text = re.sub(email_pattern, '[EMAIL]', masked_text)
        
        # Mask SSN (Social Security Number) - XXX-XX-XXXX (before general number patterns)
        ssn_pattern = r'\b\d{3}-\d{2}-\d{4}\b'
        masked_text = re.sub(ssn_pattern, '[SSN]', masked_text)
        
        # Mask Aadhaar numbers (Indian ID) - XXXX XXXX XXXX (before phone patterns)
        # This must come before phone number patterns to avoid false matches
        aadhaar_pattern = r'\b\d{4}\s\d{4}\s\d{4}\b'
        masked_text = re.sub(aadhaar_pattern, '[ID_NUMBER]', masked_text)
        
        # Mask PAN numbers (Indian tax ID) - ABCDE1234F
        pan_pattern = r'\b[A-Z]{5}\d{4}[A-Z]\b'
        masked_text = re.sub(pan_pattern, '[PAN]', masked_text)
        
        # Mask credit card numbers (basic pattern) - before phone patterns
        cc_pattern = r'\b\d{4}[-\s]\d{4}[-\s]\d{4}[-\s]\d{4}\b'
        masked_text = re.sub(cc_pattern, '[CREDIT_CARD]', masked_text)
        
        # Mask phone numbers (various formats including Indian format)
        # Matches: +91-9876543210, +1-234-567-8900, (123) 456-7890, 123-456-7890, 1234567890, etc.
        phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{3,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{4}',  # International/US/Indian format
            r'\(?\d{3,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{4}',  # US/Indian format
            r'\b\d{10}\b',  # 10 digits (Indian mobile)
            r'\+\d{1,3}\s?\d{9,12}',  # International format
            r'\b\d{3}[-.\s]\d{3}[-.\s]\d{4}\b',  # US format with separators
        ]
        for pattern in phone_patterns:
            masked_text = re.sub(pattern, '[PHONE]', masked_text)
        
        # Mask potential names at the beginning of text (common in CVs)
        # This pattern looks for capitalized words at the start, typically names
        name_pattern = r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,3})'
        masked_text = re.sub(name_pattern, '[NAME]', masked_text, flags=re.MULTILINE)
        
        # Mask city, state combinations (e.g., "Bangalore,KA" or "New York, NY")
        location_patterns = [
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z]{2}\b',  # City, ST
            r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*,\s*[A-Z][a-z]+\b',  # City, State
        ]
        for pattern in location_patterns:
            masked_text = re.sub(pattern, '[LOCATION]', masked_text)
        
        # Mask street addresses (basic pattern - number followed by street name)
        address_pattern = r'\b\d{1,5}\s+[\w\s]{3,30}(?:street|st|avenue|ave|road|rd|highway|hwy|square|sq|trail|trl|drive|dr|court|ct|parkway|pkwy|circle|cir|boulevard|blvd|lane|ln)\b'
        masked_text = re.sub(address_pattern, '[ADDRESS]', masked_text, flags=re.IGNORECASE)
        
        # Mask ZIP codes (US format) and PIN codes (Indian format)
        zip_pattern = r'\b\d{5,6}(?:-\d{4})?\b'
        masked_text = re.sub(zip_pattern, '[POSTAL_CODE]', masked_text)
        
        # Mask dates of birth (various formats)
        dob_patterns = [
            r'\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b',  # MM/DD/YYYY or DD/MM/YYYY
            r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{4}\b',  # Month DD, YYYY
        ]
        for pattern in dob_patterns:
            masked_text = re.sub(pattern, '[DATE]', masked_text, flags=re.IGNORECASE)
        
        return masked_text

    def analyze_cv(self, text: str) -> dict[str, Any]:
        """
        Analyze CV text and extract key information.
        This is a basic implementation. In production, you would use
        AI/ML services like OpenAI API for better analysis.
        """
        analysis = {
            "summary": self._generate_summary(text),
            "key_skills": self._extract_skills(text),
            "experience_years": self._estimate_experience(text),
            "education": self._extract_education(text),
            "strengths": self._identify_strengths(text),
            "recommendations": self._generate_recommendations(text),
        }
        return analysis

    def _generate_summary(self, text: str) -> str:
        """Generate a concise summary of the CV."""
        # Basic implementation - take first few sentences
        sentences = text.split(".")[:3]
        summary = ". ".join(s.strip() for s in sentences if s.strip())
        if len(summary) > 500:
            summary = summary[:497] + "..."
        
        # Note: PII masking is now done at the service layer before DB storage
        return summary or "No summary available"

    def _extract_skills(self, text: str) -> list[str]:
        """Extract skills from CV text."""
        # Common technical skills keywords
        skill_keywords = [
            "python",
            "java",
            "javascript",
            "react",
            "angular",
            "vue",
            "node",
            "sql",
            "mongodb",
            "aws",
            "azure",
            "docker",
            "kubernetes",
            "git",
            "agile",
            "scrum",
            "machine learning",
            "data analysis",
            "project management",
            "leadership",
            "communication",
            "problem solving",
        ]

        text_lower = text.lower()
        found_skills = []
        for skill in skill_keywords:
            if skill in text_lower:
                found_skills.append(skill.title())

        return found_skills[:10]  # Return top 10 skills

    def _estimate_experience(self, text: str) -> int:
        """Estimate years of experience from CV."""
        # Look for patterns like "5 years", "5+ years", etc.
        patterns = [
            r"(\d+)\+?\s*years?\s+(?:of\s+)?experience",
            r"experience\s+(?:of\s+)?(\d+)\+?\s*years?",
        ]

        years = []
        for pattern in patterns:
            matches = re.findall(pattern, text.lower())
            years.extend([int(m) for m in matches])

        return max(years) if years else 0

    def _extract_education(self, text: str) -> list[dict[str, str]]:
        """Extract education information."""
        education = []
        education_keywords = [
            "bachelor",
            "master",
            "phd",
            "diploma",
            "degree",
            "university",
            "college",
        ]

        lines = text.split("\n")
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in education_keywords):
                education.append({"degree": line.strip()})
                if len(education) >= 3:  # Limit to 3 entries
                    break

        return education

    def _identify_strengths(self, text: str) -> list[str]:
        """Identify key strengths from CV."""
        strength_keywords = [
            "leadership",
            "team player",
            "problem solving",
            "analytical",
            "creative",
            "innovative",
            "detail-oriented",
            "self-motivated",
            "adaptable",
            "communication",
        ]

        text_lower = text.lower()
        strengths = []
        for strength in strength_keywords:
            if strength in text_lower:
                strengths.append(strength.title())

        return strengths[:5]  # Return top 5 strengths

    def _generate_recommendations(self, text: str) -> list[str]:
        """Generate recommendations for CV improvement."""
        recommendations = []

        # Check for common issues
        if len(text) < 500:
            recommendations.append("Consider adding more details about your experience and achievements")

        if "achievement" not in text.lower() and "accomplished" not in text.lower():
            recommendations.append("Highlight specific achievements and quantifiable results")

        if not re.search(r"\d+", text):
            recommendations.append("Include metrics and numbers to demonstrate impact")

        if len(self._extract_skills(text)) < 5:
            recommendations.append("Add more relevant technical and soft skills")

        if not recommendations:
            recommendations.append("Your CV looks comprehensive. Keep it updated regularly.")

        return recommendations[:3]  # Return top 3 recommendations


# Singleton instance
cv_analysis_service = CVAnalysisService()

# Made with Bob
