import os
import base64
import magic
import aiofiles
from typing import Optional, Tuple
from datetime import datetime
from pathlib import Path

from app.config.settings import get_settings

settings = get_settings()


class FileManager:
    def __init__(self):
        self.upload_dir = Path(settings.upload_directory)
        self.cache_dir = Path(settings.cache_directory)
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Ensure upload and cache directories exist."""
        self.upload_dir.mkdir(exist_ok=True)
        self.cache_dir.mkdir(exist_ok=True)
    
    async def validate_file(self, file_content: bytes, filename: str) -> Tuple[bool, str]:
        """Validate file type and size."""
        # Check file size
        if len(file_content) > settings.max_file_size:
            return False, f"File size exceeds maximum allowed size of {settings.max_file_size / (1024*1024):.1f}MB"
        
        # Check file type using python-magic
        try:
            mime_type = magic.from_buffer(file_content, mime=True)
            if mime_type not in settings.allowed_file_types:
                return False, f"File type '{mime_type}' not allowed. Only PDF files are supported."
        except Exception as e:
            return False, f"Error detecting file type: {str(e)}"
        
        # Check file extension
        if not filename.lower().endswith('.pdf'):
            return False, "File must have .pdf extension"
        
        return True, "File validation successful"
    
    async def save_file(self, file_content: bytes, filename: str, document_type: str) -> str:
        """Save file to upload directory and return file path."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"{timestamp}_{document_type}_{filename}"
        file_path = self.upload_dir / safe_filename
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)
        
        return str(file_path)
    
    def encode_file_to_base64(self, file_content: bytes) -> str:
        """Encode file content to base64."""
        return base64.b64encode(file_content).decode('utf-8')
    
    async def read_file_content(self, file_path: str) -> bytes:
        """Read file content from path."""
        async with aiofiles.open(file_path, 'rb') as f:
            return await f.read()
    
    def cleanup_file(self, file_path: str) -> bool:
        """Remove file from filesystem."""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False
    
    def get_file_info(self, file_content: bytes, filename: str) -> dict:
        """Get file metadata."""
        return {
            "filename": filename,
            "file_size": len(file_content),
            "content_type": magic.from_buffer(file_content, mime=True),
            "upload_timestamp": datetime.now().isoformat()
        }


# Global file manager instance
file_manager = FileManager()


def get_file_manager() -> FileManager:
    return file_manager 