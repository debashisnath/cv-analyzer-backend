import uuid
from datetime import datetime

from fastapi import UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.cv import CV, CVStatus
from app.models.cv_analysis import CVAnalysis
from app.services.cv_analysis_service import cv_analysis_service
from app.services.file_storage import file_storage_service


class CVService:
    """Service for CV operations."""

    ALLOWED_EXTENSIONS = {".pdf", ".docx"}
    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

    def validate_file(self, file: UploadFile) -> None:
        """Validate uploaded file."""
        # Check file extension
        if file.filename:
            file_ext = file.filename.lower().split(".")[-1]
            if f".{file_ext}" not in self.ALLOWED_EXTENSIONS:
                raise ValueError(f"File type not allowed. Allowed types: {', '.join(self.ALLOWED_EXTENSIONS)}")

        # Check file size (if available)
        if file.size and file.size > self.MAX_FILE_SIZE:
            raise ValueError(f"File size exceeds maximum limit of {self.MAX_FILE_SIZE / (1024*1024)}MB")

    def upload_cv(self, db: Session, user_id: int, file: UploadFile) -> CV:
        """Upload and store CV file."""
        # Validate file
        self.validate_file(file)

        # Save file to storage
        file_path, filename, file_size = file_storage_service.save_file(file)

        # Create CV record
        cv = CV(
            id=str(uuid.uuid4()),
            user_id=user_id,
            filename=filename,
            original_filename=file.filename or "unknown",
            file_path=file_path,
            file_size=file_size,
            file_type=file.content_type or "application/octet-stream",
            status=CVStatus.UPLOADED.value,
        )

        db.add(cv)
        db.commit()
        db.refresh(cv)

        # Start analysis in background (for now, we'll do it synchronously)
        try:
            self.analyze_cv(db, cv.id)
        except Exception as e:
            # If analysis fails, mark CV as failed but keep the upload
            cv.status = CVStatus.FAILED.value
            db.commit()
            raise ValueError(f"CV uploaded but analysis failed: {str(e)}")

        return cv

    def analyze_cv(self, db: Session, cv_id: str) -> CVAnalysis:
        """Analyze CV and store results."""
        # Get CV
        cv = db.get(CV, cv_id)
        if not cv:
            raise ValueError("CV not found")

        # Update status to processing
        cv.status = CVStatus.PROCESSING.value
        db.commit()

        try:
            # Extract text from file
            text = cv_analysis_service.extract_text(cv.file_path, cv.file_type)

            # Analyze text
            analysis_data = cv_analysis_service.analyze_cv(text)

            # Mask PII in all text fields before storing in database
            summary = analysis_data.get("summary", "")
            if summary:
                summary = cv_analysis_service.mask_pii(summary)

            # Mask PII in education data
            education = analysis_data.get("education", [])
            if education:
                masked_education = []
                for edu in education:
                    if isinstance(edu, dict):
                        masked_edu = {}
                        for key, value in edu.items():
                            if isinstance(value, str):
                                masked_edu[key] = cv_analysis_service.mask_pii(value)
                            else:
                                masked_edu[key] = value
                        masked_education.append(masked_edu)
                    else:
                        masked_education.append(edu)
                education = masked_education

            # Mask PII in recommendations
            recommendations = analysis_data.get("recommendations", [])
            if recommendations:
                recommendations = [
                    cv_analysis_service.mask_pii(rec) if isinstance(rec, str) else rec
                    for rec in recommendations
                ]

            # Create analysis record with masked data
            analysis = CVAnalysis(
                cv_id=cv_id,
                summary=summary,
                key_skills=analysis_data.get("key_skills"),
                experience_years=analysis_data.get("experience_years"),
                education=education,
                strengths=analysis_data.get("strengths"),
                recommendations=recommendations,
            )

            db.add(analysis)

            # Update CV status to completed
            cv.status = CVStatus.COMPLETED.value
            db.commit()
            db.refresh(analysis)

            return analysis

        except Exception as e:
            # Mark as failed
            cv.status = CVStatus.FAILED.value
            db.commit()
            raise ValueError(f"Analysis failed: {str(e)}")

    def get_cv(self, db: Session, cv_id: str, user_id: int) -> CV | None:
        """Get CV by ID for a specific user."""
        stmt = select(CV).where(CV.id == cv_id, CV.user_id == user_id)
        return db.scalar(stmt)

    def get_cv_analysis(self, db: Session, cv_id: str, user_id: int) -> CVAnalysis | None:
        """Get CV analysis for a specific user's CV."""
        cv = self.get_cv(db, cv_id, user_id)
        if not cv:
            return None

        stmt = select(CVAnalysis).where(CVAnalysis.cv_id == cv_id)
        return db.scalar(stmt)

    def get_user_cvs(
        self, db: Session, user_id: int, skip: int = 0, limit: int = 10
    ) -> tuple[list[CV], int]:
        """Get all CVs for a user with pagination."""
        # Get total count
        count_stmt = select(CV).where(CV.user_id == user_id)
        total = len(db.scalars(count_stmt).all())

        # Get paginated results
        stmt = (
            select(CV)
            .where(CV.user_id == user_id)
            .order_by(CV.uploaded_at.desc())
            .offset(skip)
            .limit(limit)
        )
        cvs = list(db.scalars(stmt).all())

        return cvs, total

    def delete_cv(self, db: Session, cv_id: str, user_id: int) -> bool:
        """Delete CV and associated files."""
        cv = self.get_cv(db, cv_id, user_id)
        if not cv:
            return False

        # Delete file from storage
        file_storage_service.delete_file(cv.file_path)

        # Delete from database (cascade will delete analysis)
        db.delete(cv)
        db.commit()

        return True


# Singleton instance
cv_service = CVService()

# Made with Bob
