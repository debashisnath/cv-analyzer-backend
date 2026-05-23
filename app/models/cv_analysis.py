from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, String, Text

from app.db.base import Base


class CVAnalysis(Base):
    __tablename__ = "cv_analyses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    cv_id = Column(String(36), ForeignKey("cvs.id", ondelete="CASCADE"), nullable=False)
    summary = Column(Text, nullable=True)
    key_skills = Column(JSON, nullable=True)
    experience_years = Column(Integer, nullable=True)
    education = Column(JSON, nullable=True)
    strengths = Column(JSON, nullable=True)
    recommendations = Column(JSON, nullable=True)
    analyzed_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    from sqlalchemy.orm import relationship
    cv = relationship("CV", back_populates="analysis")

# Made with Bob
