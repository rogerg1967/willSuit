"""Database models for the AI Document Analyzer.

This module defines SQLAlchemy models for:
- File metadata and storage tracking
- Chat context and conversation messages
- Training session management
"""

from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional, Dict, Any
import uuid

from app.config.database import Base


class FileMetadata(Base):
    """Model for storing uploaded file metadata and tracking."""
    
    __tablename__ = "file_metadata"
    
    id = Column(Integer, primary_key=True, index=True)
    file_uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    
    # File information
    filename = Column(String, nullable=False)
    original_filename = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    content_type = Column(String, nullable=False)
    
    # File storage information
    local_file_path = Column(String, nullable=True)  # Local storage path
    anthropic_file_id = Column(String, nullable=True, index=True)  # Anthropic Files API ID
    
    # Document classification
    document_type = Column(String, nullable=False)  # sample, reference, template, analysis
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    deleted_at = Column(DateTime(timezone=True), nullable=True)  # Soft delete
    
    # Status tracking
    is_active = Column(Boolean, default=True)
    is_uploaded_to_anthropic = Column(Boolean, default=False)
    anthropic_uploaded_at = Column(DateTime(timezone=True), nullable=True)
    
    # Additional metadata
    file_metadata = Column(JSON, nullable=True)  # Store additional file metadata
    
    # Relationships
    chat_contexts = relationship("ChatContext", back_populates="file_metadata")
    
    def __repr__(self):
        return f"<FileMetadata(id={self.id}, filename='{self.filename}', type='{self.document_type}')>"


class TrainingSession(Base):
    """Model for tracking training sessions and associated files."""
    
    __tablename__ = "training_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    
    # Session information
    session_name = Column(String, nullable=True)
    status = Column(String, nullable=False, default="created")  # created, processing, completed, failed
    
    # Training files (JSON array of file UUIDs)
    sample_file_id = Column(Integer, ForeignKey("file_metadata.id"), nullable=True)
    reference_file_id = Column(Integer, ForeignKey("file_metadata.id"), nullable=True)
    template_file_id = Column(Integer, ForeignKey("file_metadata.id"), nullable=True)
    
    # Training results
    is_successful = Column(Boolean, default=False)
    error_message = Column(Text, nullable=True)
    training_context = Column(Text, nullable=True)  # Cached training context
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    sample_file = relationship("FileMetadata", foreign_keys=[sample_file_id])
    reference_file = relationship("FileMetadata", foreign_keys=[reference_file_id])
    template_file = relationship("FileMetadata", foreign_keys=[template_file_id])
    chat_contexts = relationship("ChatContext", back_populates="training_session")
    
    def __repr__(self):
        return f"<TrainingSession(id={self.id}, status='{self.status}')>"


class ChatContext(Base):
    """Model for storing chat context and conversation history."""
    
    __tablename__ = "chat_contexts"
    
    id = Column(Integer, primary_key=True, index=True)
    context_uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    
    # Context identification
    session_id = Column(String, nullable=False, index=True)
    context_type = Column(String, nullable=False)  # training, analysis, correction, etc.
    
    # Associated resources
    file_metadata_id = Column(Integer, ForeignKey("file_metadata.id"), nullable=True)
    training_session_id = Column(Integer, ForeignKey("training_sessions.id"), nullable=True)
    
    # Context data
    context_data = Column(JSON, nullable=True)  # Store context-specific data
    
    # Status and metadata
    is_active = Column(Boolean, default=True)
    context_metadata = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    file_metadata = relationship("FileMetadata", back_populates="chat_contexts")
    training_session = relationship("TrainingSession", back_populates="chat_contexts")
    messages = relationship("ConversationMessage", back_populates="chat_context", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<ChatContext(id={self.id}, session_id='{self.session_id}', type='{self.context_type}')>"


class ConversationMessage(Base):
    """Model for storing individual conversation messages."""
    
    __tablename__ = "conversation_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    message_uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    
    # Message association
    chat_context_id = Column(Integer, ForeignKey("chat_contexts.id"), nullable=False)
    
    # Message content
    role = Column(String, nullable=False)  # user, assistant, system
    content = Column(Text, nullable=False)
    content_type = Column(String, default="text")  # text, json, file_reference
    
    # Message metadata
    message_type = Column(String, nullable=True)  # request, response, training, etc.
    sequence_number = Column(Integer, nullable=False)
    
    # Anthropic API metadata
    anthropic_message_id = Column(String, nullable=True)
    model_used = Column(String, nullable=True)
    token_usage = Column(JSON, nullable=True)  # Store token usage stats
    
    # Performance metrics
    response_time_ms = Column(Float, nullable=True)
    confidence_score = Column(Float, nullable=True)
    
    # Additional metadata
    message_metadata = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    chat_context = relationship("ChatContext", back_populates="messages")
    
    def __repr__(self):
        return f"<ConversationMessage(id={self.id}, role='{self.role}', sequence={self.sequence_number})>"


class ApiUsageLog(Base):
    """Model for tracking API usage and costs."""
    
    __tablename__ = "api_usage_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # Session information
    session_id = Column(String, nullable=False, index=True)
    operation_type = Column(String, nullable=False)  # training, analysis, correction
    
    # Usage metrics
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    cache_creation_input_tokens = Column(Integer, default=0)
    cache_read_input_tokens = Column(Integer, default=0)
    
    # Cost tracking (if available)
    estimated_cost = Column(Float, nullable=True)
    
    # API details
    model_used = Column(String, nullable=True)
    api_provider = Column(String, default="anthropic")
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    def __repr__(self):
        return f"<ApiUsageLog(id={self.id}, session_id='{self.session_id}', operation='{self.operation_type}')>"


class TestValidationSession(Base):
    """Model for tracking test validation sessions."""
    
    __tablename__ = "test_validation_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    session_uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    
    # Session information
    session_name = Column(String, nullable=True)
    status = Column(String, nullable=False, default="processing")  # processing, completed, failed, approved, needs_improvement
    
    # Associated resources
    test_document_id = Column(Integer, ForeignKey("file_metadata.id"), nullable=False)
    training_session_id = Column(Integer, ForeignKey("training_sessions.id"), nullable=True)
    
    # Test document information
    test_document_filename = Column(String, nullable=False)
    
    # Test configuration
    expected_answers = Column(JSON, nullable=True)  # Store expected answers for comparison
    
    # Test results summary
    total_questions = Column(Integer, default=0)
    overall_accuracy = Column(Float, nullable=True)
    processing_time = Column(Float, nullable=True)
    
    # Validation status
    validation_status = Column(String, default="pending")  # pending, in_review, approved, needs_improvement
    validation_approved = Column(Boolean, default=False)
    feedback_applied = Column(Boolean, default=False)
    
    # Approval information
    approved_by = Column(String, nullable=True)  # User who approved/rejected
    approval_notes = Column(Text, nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=True)
    
    # Progress tracking
    progress_percentage = Column(Integer, default=0)
    
    # Additional metadata
    session_metadata = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    test_document = relationship("FileMetadata", foreign_keys=[test_document_id])
    training_session = relationship("TrainingSession", foreign_keys=[training_session_id])
    test_questions = relationship("TestQuestionAnswer", back_populates="test_session", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<TestValidationSession(id={self.id}, status='{self.status}', filename='{self.test_document_filename}')>"


class TestQuestionAnswer(Base):
    """Model for storing individual test question and answer pairs."""
    
    __tablename__ = "test_question_answers"
    
    id = Column(Integer, primary_key=True, index=True)
    question_uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    
    # Association with test session
    test_session_id = Column(Integer, ForeignKey("test_validation_sessions.id"), nullable=False)
    
    # Question information
    question_number = Column(Integer, nullable=False)
    question = Column(Text, nullable=False)
    
    # Answer information
    ai_answer = Column(Text, nullable=False)
    expected_answer = Column(Text, nullable=True)
    
    # Quality metrics
    confidence = Column(Float, nullable=True)  # AI confidence score
    accuracy_score = Column(Float, nullable=True)  # Comparison score with expected answer
    
    # Feedback tracking
    feedback_provided = Column(Boolean, default=False)
    current_feedback_round = Column(Integer, default=0)
    
    # Source context
    source_context = Column(Text, nullable=True)
    
    # Additional metadata
    question_metadata = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    test_session = relationship("TestValidationSession", back_populates="test_questions")
    feedback_entries = relationship("TestFeedbackEntry", back_populates="question_answer", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<TestQuestionAnswer(id={self.id}, question_num={self.question_number}, session={self.test_session_id})>"


class TestFeedbackEntry(Base):
    """Model for storing feedback provided on test answers."""
    
    __tablename__ = "test_feedback_entries"
    
    id = Column(Integer, primary_key=True, index=True)
    feedback_uuid = Column(String, unique=True, index=True, default=lambda: str(uuid.uuid4()))
    
    # Association with question/answer
    question_answer_id = Column(Integer, ForeignKey("test_question_answers.id"), nullable=False)
    
    # Feedback content
    feedback_text = Column(Text, nullable=False)
    suggested_answer = Column(Text, nullable=True)
    improvement_priority = Column(String, default="medium")  # low, medium, high, critical
    
    # Feedback round tracking
    feedback_round = Column(Integer, default=1)
    
    # Feedback provider information
    provided_by = Column(String, nullable=True)  # User who provided feedback
    
    # Processing status
    is_processed = Column(Boolean, default=False)
    processing_notes = Column(Text, nullable=True)
    
    # Additional metadata
    feedback_metadata = Column(JSON, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    processed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Relationships
    question_answer = relationship("TestQuestionAnswer", back_populates="feedback_entries")
    
    def __repr__(self):
        return f"<TestFeedbackEntry(id={self.id}, question={self.question_answer_id}, round={self.feedback_round})>" 