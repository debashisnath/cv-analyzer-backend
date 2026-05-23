from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.db.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.cv import (
    CVAnalysisResponse,
    CVDetailResponse,
    CVHistoryItem,
    CVHistoryResponse,
    CVStatusResponse,
    CVUploadResponse,
)
from app.services.cv_service import cv_service

router = APIRouter()


@router.post("/upload", response_model=CVUploadResponse, status_code=status.HTTP_201_CREATED)
def upload_cv(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CVUploadResponse:
    """Upload a CV file for analysis."""
    try:
        cv = cv_service.upload_cv(db, current_user.id, file)
        return CVUploadResponse.model_validate(cv)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e)) from e


@router.get("/status/{cv_id}", response_model=CVStatusResponse)
def get_cv_status(
    cv_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CVStatusResponse:
    """Get the status of a CV analysis."""
    cv = cv_service.get_cv(db, cv_id, current_user.id)
    if not cv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CV not found")
    
    return CVStatusResponse.model_validate(cv)


@router.get("/analysis/{cv_id}", response_model=CVAnalysisResponse)
def get_cv_analysis(
    cv_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CVAnalysisResponse:
    """Get the analysis results for a CV."""
    analysis = cv_service.get_cv_analysis(db, cv_id, current_user.id)
    if not analysis:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Analysis not found or not yet completed",
        )
    
    return CVAnalysisResponse.model_validate(analysis)


@router.get("/{cv_id}", response_model=CVDetailResponse)
def get_cv_detail(
    cv_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CVDetailResponse:
    """Get detailed information about a CV including analysis if available."""
    cv = cv_service.get_cv(db, cv_id, current_user.id)
    if not cv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CV not found")
    
    # Convert to response model
    response_data = {
        "id": cv.id,
        "filename": cv.filename,
        "original_filename": cv.original_filename,
        "file_size": cv.file_size,
        "file_type": cv.file_type,
        "status": cv.status,
        "uploaded_at": cv.uploaded_at,
        "analysis": cv.analysis if cv.analysis else None,
    }
    
    return CVDetailResponse.model_validate(response_data)


@router.get("/", response_model=CVHistoryResponse)
def get_cv_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CVHistoryResponse:
    """Get user's CV upload history with pagination."""
    skip = (page - 1) * page_size
    cvs, total = cv_service.get_user_cvs(db, current_user.id, skip=skip, limit=page_size)
    
    # Convert to response items
    cv_items = []
    for cv in cvs:
        cv_items.append(
            CVHistoryItem(
                id=cv.id,
                original_filename=cv.original_filename,
                file_size=cv.file_size,
                file_type=cv.file_type,
                status=cv.status,
                uploaded_at=cv.uploaded_at,
                has_analysis=cv.analysis is not None,
            )
        )
    
    return CVHistoryResponse(
        cvs=cv_items,
        total=total,
        page=page,
        page_size=page_size,
    )


@router.delete("/{cv_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cv(
    cv_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> None:
    """Delete a CV and its analysis."""
    success = cv_service.delete_cv(db, cv_id, current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="CV not found")

# Made with Bob
