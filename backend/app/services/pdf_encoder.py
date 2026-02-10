import base64
from typing import Dict, Any, Optional
from datetime import datetime
from anthropic import Anthropic
from app.utils.file_manager import FileManager
from app.models.document import UploadedDocument, DocumentType
from app.config.settings import get_settings
from app.services.database_service import get_database_service

settings = get_settings()


class PDFEncoder:
    """Service for encoding PDF documents for Anthropic Claude API with Files API support.
    
    This service handles PDF document upload to Anthropic's Files API and message preparation
    for the Anthropic API, replacing the previous base64 encoding approach with persistent 
    file storage via file_id references.
    """
    
    def __init__(self, file_manager: FileManager):
        self.file_manager = file_manager
        self.database_service = get_database_service()
        self.anthropic_client = Anthropic(
            api_key=settings.anthropic_api_key,
            default_headers={
                "anthropic-version": "2023-06-01",
                "anthropic-beta": "files-api-2025-04-14"
            }
        )
    
    async def upload_file_to_anthropic(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Upload file to Anthropic's Files API and return file metadata."""
        try:
            # Create a temporary file-like object from bytes
            import io
            file_obj = io.BytesIO(file_content)
            file_obj.name = filename
            
            # Upload to Anthropic Files API (Beta)
            response = self.anthropic_client.beta.files.upload(
                file=file_obj
            )
            
            return {
                "file_id": response.id,
                "filename": response.filename,
                "size_bytes": response.size_bytes,
                "mime_type": response.mime_type,
                "created_at": response.created_at.isoformat() if hasattr(response.created_at, 'isoformat') else str(response.created_at),
                "success": True
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    

    
    async def validate_pdf_file(self, file_content: bytes, filename: str) -> tuple[bool, str]:
        """Validate PDF file before processing."""
        return await self.file_manager.validate_file(file_content, filename)
    
    def prepare_anthropic_message_with_file_id(self, file_id: str, user_prompt: str) -> Dict[str, Any]:
        """Prepare message format for Anthropic Claude API using file_id."""
        document_content = {
            "type": "document",
            "source": {
                "type": "file",
                "file_id": file_id
            }
        }
        
        return {
            "role": "user",
            "content": [
                document_content,
                {
                    "type": "text",
                    "text": user_prompt
                }
            ]
        }
    

    
    def prepare_training_messages(self, training_docs: Dict[str, str], prompts: Dict[str, str]) -> list[Dict[str, Any]]:
        """Prepare multiple messages for training context using Files API."""
        messages = []
        
        # Add sample document with analysis prompt
        if "sample" in training_docs and "sample_prompt" in prompts:
            messages.append(
                self.prepare_anthropic_message_with_file_id(
                    training_docs["sample"], 
                    prompts["sample_prompt"]
                )
            )
        
        # Add reference Q&A document
        if "reference" in training_docs and "reference_prompt" in prompts:
            messages.append(
                self.prepare_anthropic_message_with_file_id(
                    training_docs["reference"], 
                    prompts["reference_prompt"]
                )
            )
        
        # Add template questions document
        if "template" in training_docs and "template_prompt" in prompts:
            messages.append(
                self.prepare_anthropic_message_with_file_id(
                    training_docs["template"], 
                    prompts["template_prompt"]
                )
            )
        
        return messages
    
    async def process_uploaded_document(self, file_content: bytes, filename: str, document_type: DocumentType) -> UploadedDocument:
        """Process an uploaded PDF document and return structured data with file_id."""
        # Validate file
        is_valid, message = await self.validate_pdf_file(file_content, filename)
        if not is_valid:
            raise ValueError(f"Invalid PDF file: {message}")
        
        # Save file to disk for backup
        file_path = await self.file_manager.save_file(file_content, filename, document_type.value)
        
        # Get file metadata
        file_info = self.file_manager.get_file_info(file_content, filename)
        
        # Create file metadata record in database first
        file_metadata = await self.database_service.create_file_metadata(
            filename=file_path.split('/')[-1],  # Use the generated filename
            original_filename=filename,
            file_size=file_info["file_size"],
            content_type=file_info["content_type"],
            document_type=document_type,
            local_file_path=file_path,
            metadata={
                "upload_timestamp": file_info["upload_timestamp"],
                "document_type": document_type.value
            }
        )
        
        # Upload to Anthropic Files API
        upload_result = await self.upload_file_to_anthropic(file_content, filename)
        
        if not upload_result.get("success", False):
            raise ValueError(f"Failed to upload file to Anthropic: {upload_result.get('error', 'Unknown error')}")
        
        # Update file metadata with Anthropic information
        await self.database_service.update_file_anthropic_info(
            file_metadata.file_uuid,
            upload_result["file_id"],
            datetime.fromisoformat(upload_result["created_at"].replace('Z', '+00:00')) if upload_result["created_at"] else None
        )
        
        # Create document with file_id from Files API
        return UploadedDocument(
            filename=filename,
            file_size=file_info["file_size"],
            content_type=file_info["content_type"],
            document_type=document_type,
            upload_timestamp=file_info["upload_timestamp"],
            file_path=file_path,
            file_id=upload_result["file_id"],
            file_created_at=upload_result["created_at"],
            file_uuid=file_metadata.file_uuid
        )
    
    def create_document_cache_key(self, document: UploadedDocument) -> str:
        """Create a cache key for document caching using Files API file_id."""
        return f"{document.document_type}_{document.file_id}"
    
    async def handle_file_cleanup(self, file_path: Optional[str]) -> bool:
        """Clean up temporary files."""
        if file_path:
            return self.file_manager.cleanup_file(file_path)
        return True
    
    def get_file_info(self, file_id: str) -> Optional[Dict[str, Any]]:
        """Get file metadata from Anthropic Files API.
        
        Corresponds to: GET /v1/files/{file_id}
        Reference: https://docs.anthropic.com/en/docs/build-with-claude/files#get-file-metadata
        """
        try:
            # Use the correct method for file metadata retrieval
            response = self.anthropic_client.beta.files.retrieve_metadata(file_id)
            
            return {
                "file_id": response.id,
                "filename": response.filename,
                "size_bytes": response.size_bytes,
                "mime_type": response.mime_type,
                "created_at": response.created_at.isoformat() if hasattr(response.created_at, 'isoformat') else str(response.created_at),
                "success": True
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def delete_file_from_anthropic(self, file_id: str) -> bool:
        """Delete file from Anthropic Files API."""
        try:
            self.anthropic_client.beta.files.delete(file_id)
            return True
        except Exception as e:
            print(f"Error deleting file from Anthropic: {e}")
            return False 