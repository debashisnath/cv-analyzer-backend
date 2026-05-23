from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes_auth import router as auth_router
from app.api.routes_cv import router as cv_router

app = FastAPI(title="FastAPI Auth Backend with CV Analyzer", version="1.0.0")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(cv_router, prefix="/api/v1/cv", tags=["cv"])


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
