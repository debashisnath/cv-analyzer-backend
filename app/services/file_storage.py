import os
import uuid
from pathlib import Path
from typing import BinaryIO

from fastapi import UploadFile


class FileStorageService:
    def __init__(self, upload_dir: str = "uploads/cvs"):
        self.upload_dir = Path(upload_dir)
        self.upload_dir.mkdir(parents=True, exist_ok=True)

    def save_file(self, file: UploadFile) -> tuple[str, str, int]:
        """
        Save uploaded file to storage.
        
        Returns:
            tuple: (file_path, filename, file_size)
        """
        # Generate unique filename
        file_extension = Path(file.filename or "").suffix
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        file_path = self.upload_dir / unique_filename

        # Save file
        file_size = 0
        with open(file_path, "wb") as buffer:
            content = file.file.read()
            file_size = len(content)
            buffer.write(content)

        return str(file_path), unique_filename, file_size

    def delete_file(self, file_path: str) -> bool:
        """Delete a file from storage."""
        try:
            path = Path(file_path)
            if path.exists():
                path.unlink()
                return True
            return False
        except Exception:
            return False

    def get_file_path(self, filename: str) -> Path:
        """Get full path for a filename."""
        return self.upload_dir / filename

    def file_exists(self, file_path: str) -> bool:
        """Check if file exists."""
        return Path(file_path).exists()


# Singleton instance
file_storage_service = FileStorageService()

# Made with Bob
