from typing import Optional, List
from pydantic import BaseModel, Field
from enum import Enum


class DocumentType(str, Enum):
    SAMPLE = "sample"
    REFERENCE = "reference"
    TEMPLATE = "template"
    ANALYSIS = "analysis"


class UploadedDocument(BaseModel):
    filename: str
    file_size: int
    content_type: str
    document_type: DocumentType
    upload_timestamp: str
    file_path: Optional[str] = None  # Path where the file is saved on disk
    file_id: str  # Anthropic Files API file ID (required)
    file_created_at: str  # Timestamp when file was uploaded to Anthropic
    file_uuid: Optional[str] = None  # Database UUID for file metadata


class TrainingDocuments(BaseModel):
    sample_document: UploadedDocument
    reference_document: UploadedDocument
    template_document: UploadedDocument


class DocumentUploadResponse(BaseModel):
    success: bool
    message: str
    document_id: Optional[str] = None
    filename: Optional[str] = None


class TrainingStatus(BaseModel):
    status: str = Field(..., description="Status of training process")
    message: str = Field(..., description="Status message")
    progress: int = Field(..., ge=0, le=100, description="Progress percentage")
    completed: bool = Field(default=False, description="Whether training is complete")


class DocumentMetadata(BaseModel):
    filename: str
    file_size: int
    content_type: str
    upload_timestamp: str
    document_type: DocumentType 