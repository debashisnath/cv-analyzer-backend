from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class CVUploadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    original_filename: str
    file_size: int
    file_type: str
    status: str
    uploaded_at: datetime


class CVStatusResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: str
    uploaded_at: datetime


class CVAnalysisResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cv_id: str
    summary: str | None = None
    key_skills: list[str] | None = None
    experience_years: int | None = None
    education: list[dict[str, Any]] | None = None
    strengths: list[str] | None = None
    recommendations: list[str] | None = None
    analyzed_at: datetime


class CVDetailResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    filename: str
    original_filename: str
    file_size: int
    file_type: str
    status: str
    uploaded_at: datetime
    analysis: CVAnalysisResponse | None = None


class CVHistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    original_filename: str
    file_size: int
    file_type: str
    status: str
    uploaded_at: datetime
    has_analysis: bool = Field(default=False)


class CVHistoryResponse(BaseModel):
    cvs: list[CVHistoryItem]
    total: int
    page: int
    page_size: int

# Made with Bob
