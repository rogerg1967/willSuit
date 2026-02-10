"""Database service for managing file metadata and chat context.

This service provides:
- File metadata CRUD operations
- Chat context and conversation message management  
- Training session tracking
- API usage logging
- Cleanup operations for training reset
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy import select, update, delete, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.database import FileMetadata, ChatContext, ConversationMessage, TrainingSession, ApiUsageLog
from app.config.database import get_db_session
from app.models.document import DocumentType
import logging

logger = logging.getLogger(__name__)


class DatabaseService:
    """Service for managing database operations."""
    
    def __init__(self):
        self.logger = logger
    
    # File Metadata Operations
    
    async def create_file_metadata(
        self,
        filename: str,
        original_filename: str,
        file_size: int,
        content_type: str,
        document_type: DocumentType,
        local_file_path: Optional[str] = None,
        anthropic_file_id: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> FileMetadata:
        """Create a new file metadata record."""
        async with get_db_session() as session:
            file_metadata = FileMetadata(
                filename=filename,
                original_filename=original_filename,
                file_size=file_size,
                content_type=content_type,
                document_type=document_type.value,
                local_file_path=local_file_path,
                anthropic_file_id=anthropic_file_id,
                file_metadata=metadata
            )
            
            session.add(file_metadata)
            await session.commit()
            await session.refresh(file_metadata)
            
            self.logger.info(f"Created file metadata: {file_metadata.file_uuid}")
            return file_metadata
    
    async def update_file_anthropic_info(
        self,
        file_uuid: str,
        anthropic_file_id: str,
        anthropic_uploaded_at: Optional[datetime] = None
    ) -> Optional[FileMetadata]:
        """Update file with Anthropic Files API information."""
        async with get_db_session() as session:
            stmt = select(FileMetadata).where(FileMetadata.file_uuid == file_uuid)
            result = await session.execute(stmt)
            file_metadata = result.scalar_one_or_none()
            
            if file_metadata:
                file_metadata.anthropic_file_id = anthropic_file_id
                file_metadata.is_uploaded_to_anthropic = True
                file_metadata.anthropic_uploaded_at = anthropic_uploaded_at or datetime.utcnow()
                
                await session.commit()
                await session.refresh(file_metadata)
                
                self.logger.info(f"Updated file {file_uuid} with Anthropic ID: {anthropic_file_id}")
                return file_metadata
            
            return None
    
    async def get_file_metadata(self, file_uuid: str) -> Optional[FileMetadata]:
        """Get file metadata by UUID."""
        async with get_db_session() as session:
            stmt = select(FileMetadata).where(
                and_(
                    FileMetadata.file_uuid == file_uuid,
                    FileMetadata.is_active == True
                )
            )
            result = await session.execute(stmt)
            return result.scalar_one_or_none()
    
    async def get_files_by_type(self, document_type: DocumentType) -> List[FileMetadata]:
        """Get all files of a specific type."""
        async with get_db_session() as session:
            stmt = select(FileMetadata).where(
                and_(
                    FileMetadata.document_type == document_type.value,
                    FileMetadata.is_active == True
                )
            ).order_by(FileMetadata.created_at.desc())
            
            result = await session.execute(stmt)
            return result.scalars().all()
    
    async def get_files_with_anthropic_ids(self) -> List[FileMetadata]:
        """Get all files that have Anthropic file IDs."""
        async with get_db_session() as session:
            stmt = select(FileMetadata).where(
                and_(
                    FileMetadata.anthropic_file_id.is_not(None),
                    FileMetadata.is_active == True
                )
            ).order_by(FileMetadata.created_at.desc())
            
            result = await session.execute(stmt)
            return result.scalars().all()
    
    async def soft_delete_file(self, file_uuid: str) -> bool:
        """Soft delete a file (mark as inactive)."""
        async with get_db_session() as session:
            stmt = update(FileMetadata).where(
                FileMetadata.file_uuid == file_uuid
            ).values(
                is_active=False,
                deleted_at=datetime.utcnow()
            )
            
            result = await session.execute(stmt)
            await session.commit()
            
            if result.rowcount > 0:
                self.logger.info(f"Soft deleted file: {file_uuid}")
                return True
            return False
    
    # Training Session Operations
    
    async def create_training_session(
        self,
        session_name: Optional[str] = None,
        sample_file_id: Optional[int] = None,
        reference_file_id: Optional[int] = None,
        template_file_id: Optional[int] = None
    ) -> TrainingSession:
        """Create a new training session."""
        async with get_db_session() as session:
            training_session = TrainingSession(
                session_name=session_name,
                sample_file_id=sample_file_id,
                reference_file_id=reference_file_id,
                template_file_id=template_file_id
            )
            
            session.add(training_session)
            await session.commit()
            await session.refresh(training_session)
            
            self.logger.info(f"Created training session: {training_session.session_uuid}")
            return training_session
    
    async def update_training_session_status(
        self,
        session_uuid: str,
        status: str,
        is_successful: Optional[bool] = None,
        error_message: Optional[str] = None,
        training_context: Optional[str] = None
    ) -> Optional[TrainingSession]:
        """Update training session status."""
        async with get_db_session() as session:
            stmt = select(TrainingSession).where(TrainingSession.session_uuid == session_uuid)
            result = await session.execute(stmt)
            training_session = result.scalar_one_or_none()
            
            if training_session:
                training_session.status = status
                if is_successful is not None:
                    training_session.is_successful = is_successful
                if error_message is not None:
                    training_session.error_message = error_message
                if training_context is not None:
                    training_session.training_context = training_context
                
                if status == "processing" and not training_session.started_at:
                    training_session.started_at = datetime.utcnow()
                elif status in ["completed", "failed"]:
                    training_session.completed_at = datetime.utcnow()
                
                await session.commit()
                await session.refresh(training_session)
                
                self.logger.info(f"Updated training session {session_uuid} status to: {status}")
                return training_session
            
            return None
    
    async def get_active_training_session(self) -> Optional[TrainingSession]:
        """Get the most recent active training session."""
        async with get_db_session() as session:
            stmt = select(TrainingSession).options(
                selectinload(TrainingSession.sample_file),
                selectinload(TrainingSession.reference_file),
                selectinload(TrainingSession.template_file)
            ).where(
                TrainingSession.is_successful == True
            ).order_by(TrainingSession.completed_at.desc()).limit(1)
            
            result = await session.execute(stmt)
            return result.scalar_one_or_none()
    
    # Chat Context Operations
    
    async def create_chat_context(
        self,
        session_id: str,
        context_type: str,
        file_metadata_id: Optional[int] = None,
        training_session_id: Optional[int] = None,
        context_data: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ChatContext:
        """Create a new chat context."""
        async with get_db_session() as session:
            chat_context = ChatContext(
                session_id=session_id,
                context_type=context_type,
                file_metadata_id=file_metadata_id,
                training_session_id=training_session_id,
                context_data=context_data,
                context_metadata=metadata
            )
            
            session.add(chat_context)
            await session.commit()
            await session.refresh(chat_context)
            
            self.logger.info(f"Created chat context: {chat_context.context_uuid}")
            return chat_context
    
    async def add_conversation_message(
        self,
        chat_context_id: int,
        role: str,
        content: str,
        sequence_number: int,
        content_type: str = "text",
        message_type: Optional[str] = None,
        anthropic_message_id: Optional[str] = None,
        model_used: Optional[str] = None,
        token_usage: Optional[Dict[str, Any]] = None,
        response_time_ms: Optional[float] = None,
        confidence_score: Optional[float] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ConversationMessage:
        """Add a message to a chat context."""
        async with get_db_session() as session:
            message = ConversationMessage(
                chat_context_id=chat_context_id,
                role=role,
                content=content,
                content_type=content_type,
                message_type=message_type,
                sequence_number=sequence_number,
                anthropic_message_id=anthropic_message_id,
                model_used=model_used,
                token_usage=token_usage,
                response_time_ms=response_time_ms,
                confidence_score=confidence_score,
                message_metadata=metadata
            )
            
            session.add(message)
            await session.commit()
            await session.refresh(message)
            
            self.logger.debug(f"Added message to chat context {chat_context_id}")
            return message
    
    async def get_chat_context_by_session(self, session_id: str) -> Optional[ChatContext]:
        """Get chat context by session ID."""
        async with get_db_session() as session:
            stmt = select(ChatContext).options(
                selectinload(ChatContext.messages)
            ).where(
                and_(
                    ChatContext.session_id == session_id,
                    ChatContext.is_active == True
                )
            ).order_by(ChatContext.created_at.desc())
            
            result = await session.execute(stmt)
            return result.scalar_one_or_none()
    
    async def get_conversation_messages(self, chat_context_id: int) -> List[ConversationMessage]:
        """Get all messages for a chat context."""
        async with get_db_session() as session:
            stmt = select(ConversationMessage).where(
                ConversationMessage.chat_context_id == chat_context_id
            ).order_by(ConversationMessage.sequence_number.asc())
            
            result = await session.execute(stmt)
            return result.scalars().all()
    
    # API Usage Logging
    
    async def log_api_usage(
        self,
        session_id: str,
        operation_type: str,
        input_tokens: int = 0,
        output_tokens: int = 0,
        cache_creation_input_tokens: int = 0,
        cache_read_input_tokens: int = 0,
        estimated_cost: Optional[float] = None,
        model_used: Optional[str] = None,
        api_provider: str = "anthropic"
    ) -> ApiUsageLog:
        """Log API usage statistics."""
        async with get_db_session() as session:
            usage_log = ApiUsageLog(
                session_id=session_id,
                operation_type=operation_type,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cache_creation_input_tokens=cache_creation_input_tokens,
                cache_read_input_tokens=cache_read_input_tokens,
                estimated_cost=estimated_cost,
                model_used=model_used,
                api_provider=api_provider
            )
            
            session.add(usage_log)
            await session.commit()
            await session.refresh(usage_log)
            
            self.logger.debug(f"Logged API usage for session {session_id}")
            return usage_log
    
    # Cleanup Operations
    
    async def cleanup_training_reset(self) -> List[str]:
        """Clean up all training-related data and return Anthropic file IDs to delete."""
        async with get_db_session() as session:
            # Get all Anthropic file IDs before cleanup
            stmt = select(FileMetadata.anthropic_file_id).where(
                and_(
                    FileMetadata.anthropic_file_id.is_not(None),
                    FileMetadata.is_active == True
                )
            )
            result = await session.execute(stmt)
            anthropic_file_ids = [row[0] for row in result.all()]
            
            # Soft delete all files
            await session.execute(
                update(FileMetadata).values(
                    is_active=False,
                    deleted_at=datetime.utcnow()
                )
            )
            
            # Deactivate all chat contexts
            await session.execute(
                update(ChatContext).values(
                    is_active=False,
                    updated_at=datetime.utcnow()
                )
            )
            
            await session.commit()
            
            self.logger.info(f"Cleaned up training data, found {len(anthropic_file_ids)} Anthropic files to delete")
            return anthropic_file_ids

    async def hard_reset_training_data(self) -> List[str]:
        """Completely clear all training data from database and return Anthropic file IDs to delete."""
        async with get_db_session() as session:
            # Get all Anthropic file IDs before cleanup
            stmt = select(FileMetadata.anthropic_file_id).where(
                FileMetadata.anthropic_file_id.is_not(None)
            )
            result = await session.execute(stmt)
            anthropic_file_ids = [row[0] for row in result.all()]
            
            # Delete in correct order to avoid foreign key constraint violations
            # 1. Clear conversation_messages (cascade delete will handle this when we delete chat_contexts)
            await session.execute(delete(ConversationMessage))
            
            # 2. Clear chat_contexts 
            await session.execute(delete(ChatContext))
            
            # 3. Clear test_validation_sessions (must be before training_sessions due to foreign key)
            from app.models.database import TestValidationSession, TestQuestionAnswer, TestFeedbackEntry
            await session.execute(delete(TestFeedbackEntry))  # Clear feedback entries first
            await session.execute(delete(TestQuestionAnswer))  # Clear questions/answers next
            await session.execute(delete(TestValidationSession))  # Clear test sessions
            
            # 4. Clear training_sessions (after clearing test_validation_sessions)
            await session.execute(delete(TrainingSession))
            
            # 5. Clear file_metadata LAST (after clearing all references)
            await session.execute(delete(FileMetadata))
            
            await session.commit()
            
            self.logger.info(f"Hard reset complete: cleared all training data, found {len(anthropic_file_ids)} Anthropic files to delete")
            return anthropic_file_ids
    
    async def get_database_stats(self) -> Dict[str, Any]:
        """Get database statistics."""
        async with get_db_session() as session:
            # Count active files
            files_count = await session.execute(
                select(FileMetadata).where(FileMetadata.is_active == True)
            )
            active_files = len(files_count.scalars().all())
            
            # Count active chat contexts
            contexts_count = await session.execute(
                select(ChatContext).where(ChatContext.is_active == True)
            )
            active_contexts = len(contexts_count.scalars().all())
            
            # Count training sessions
            sessions_count = await session.execute(select(TrainingSession))
            total_sessions = len(sessions_count.scalars().all())
            
            return {
                "active_files": active_files,
                "active_chat_contexts": active_contexts,
                "total_training_sessions": total_sessions,
                "timestamp": datetime.utcnow().isoformat()
            }
    
    # Test Validation Session Operations
    
    async def create_test_validation_session(
        self,
        session_name: Optional[str] = None,
        test_document_id: int = None,
        test_document_filename: str = None,
        training_session_id: Optional[int] = None,
        expected_answers: Optional[List[Dict[str, Any]]] = None,
        session_metadata: Optional[Dict[str, Any]] = None
    ) -> "TestValidationSession":
        """Create a new test validation session."""
        from app.models.database import TestValidationSession
        
        async with get_db_session() as session:
            test_session = TestValidationSession(
                session_name=session_name,
                test_document_id=test_document_id,
                test_document_filename=test_document_filename,
                training_session_id=training_session_id,
                expected_answers=expected_answers,
                session_metadata=session_metadata,
                started_at=datetime.utcnow()
            )
            
            session.add(test_session)
            await session.commit()
            await session.refresh(test_session)
            
            self.logger.info(f"Created test validation session: {test_session.session_uuid}")
            return test_session
    
    async def update_test_validation_session(
        self,
        session_uuid: str,
        status: Optional[str] = None,
        total_questions: Optional[int] = None,
        overall_accuracy: Optional[float] = None,
        processing_time: Optional[float] = None,
        validation_status: Optional[str] = None,
        validation_approved: Optional[bool] = None,
        feedback_applied: Optional[bool] = None,
        progress_percentage: Optional[int] = None,
        approved_by: Optional[str] = None,
        approval_notes: Optional[str] = None
    ) -> Optional["TestValidationSession"]:
        """Update test validation session."""
        from app.models.database import TestValidationSession
        
        async with get_db_session() as session:
            stmt = select(TestValidationSession).where(TestValidationSession.session_uuid == session_uuid)
            result = await session.execute(stmt)
            test_session = result.scalar_one_or_none()
            
            if test_session:
                if status is not None:
                    test_session.status = status
                if total_questions is not None:
                    test_session.total_questions = total_questions
                if overall_accuracy is not None:
                    test_session.overall_accuracy = overall_accuracy
                if processing_time is not None:
                    test_session.processing_time = processing_time
                if validation_status is not None:
                    test_session.validation_status = validation_status
                if validation_approved is not None:
                    test_session.validation_approved = validation_approved
                    if validation_approved:
                        test_session.approved_at = datetime.utcnow()
                        test_session.approved_by = approved_by
                if feedback_applied is not None:
                    test_session.feedback_applied = feedback_applied
                if progress_percentage is not None:
                    test_session.progress_percentage = progress_percentage
                if approval_notes is not None:
                    test_session.approval_notes = approval_notes
                
                if status == "completed" and not test_session.completed_at:
                    test_session.completed_at = datetime.utcnow()
                
                await session.commit()
                await session.refresh(test_session)
                
                self.logger.info(f"Updated test validation session {session_uuid}")
                return test_session
            
            return None
    
    async def get_test_validation_session(
        self, 
        session_uuid: str,
        include_questions: bool = True
    ) -> Optional["TestValidationSession"]:
        """Get test validation session by UUID."""
        from app.models.database import TestValidationSession, TestQuestionAnswer, TestFeedbackEntry
        
        async with get_db_session() as session:
            stmt = select(TestValidationSession).options(
                selectinload(TestValidationSession.test_document),
                selectinload(TestValidationSession.training_session)
            )
            
            if include_questions:
                stmt = stmt.options(
                    selectinload(TestValidationSession.test_questions).options(
                        selectinload(TestQuestionAnswer.feedback_entries)
                    )
                )
            
            stmt = stmt.where(TestValidationSession.session_uuid == session_uuid)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()
    
    async def create_test_question_answer(
        self,
        test_session_id: int,
        question_number: int,
        question: str,
        ai_answer: str,
        expected_answer: Optional[str] = None,
        confidence: Optional[float] = None,
        accuracy_score: Optional[float] = None,
        source_context: Optional[str] = None,
        question_metadata: Optional[Dict[str, Any]] = None
    ) -> "TestQuestionAnswer":
        """Create a new test question and answer."""
        from app.models.database import TestQuestionAnswer
        
        async with get_db_session() as session:
            question_answer = TestQuestionAnswer(
                test_session_id=test_session_id,
                question_number=question_number,
                question=question,
                ai_answer=ai_answer,
                expected_answer=expected_answer,
                confidence=confidence,
                accuracy_score=accuracy_score,
                source_context=source_context,
                question_metadata=question_metadata
            )
            
            session.add(question_answer)
            await session.commit()
            await session.refresh(question_answer)
            
            self.logger.info(f"Created test question answer: {question_answer.question_uuid}")
            return question_answer
    
    async def create_test_feedback_entry(
        self,
        question_answer_id: int,
        feedback_text: str,
        suggested_answer: Optional[str] = None,
        improvement_priority: str = "medium",
        feedback_round: int = 1,
        provided_by: Optional[str] = None,
        feedback_metadata: Optional[Dict[str, Any]] = None
    ) -> "TestFeedbackEntry":
        """Create a new feedback entry for a test question."""
        from app.models.database import TestFeedbackEntry, TestQuestionAnswer
        
        async with get_db_session() as session:
            feedback_entry = TestFeedbackEntry(
                question_answer_id=question_answer_id,
                feedback_text=feedback_text,
                suggested_answer=suggested_answer,
                improvement_priority=improvement_priority,
                feedback_round=feedback_round,
                provided_by=provided_by,
                feedback_metadata=feedback_metadata,
                is_processed=True
            )
            
            session.add(feedback_entry)
            
            # Update the parent question to mark feedback as provided
            stmt = select(TestQuestionAnswer).where(TestQuestionAnswer.id == question_answer_id)
            result = await session.execute(stmt)
            question_answer = result.scalar_one_or_none()
            
            if question_answer:
                question_answer.feedback_provided = True
                question_answer.current_feedback_round = max(question_answer.current_feedback_round, feedback_round)
            
            await session.commit()
            await session.refresh(feedback_entry)
            
            self.logger.info(f"Created test feedback entry: {feedback_entry.feedback_uuid}")
            return feedback_entry
    
    async def get_test_validation_sessions(
        self,
        limit: int = 50,
        offset: int = 0,
        status_filter: Optional[str] = None,
        validation_status_filter: Optional[str] = None
    ) -> List["TestValidationSession"]:
        """Get list of test validation sessions with optional filtering."""
        from app.models.database import TestValidationSession
        
        async with get_db_session() as session:
            stmt = select(TestValidationSession).options(
                selectinload(TestValidationSession.test_document)
            ).order_by(TestValidationSession.created_at.desc())
            
            if status_filter:
                stmt = stmt.where(TestValidationSession.status == status_filter)
            if validation_status_filter:
                stmt = stmt.where(TestValidationSession.validation_status == validation_status_filter)
            
            stmt = stmt.offset(offset).limit(limit)
            result = await session.execute(stmt)
            return result.scalars().all()
    
    async def get_approved_test_validation_sessions(self) -> List["TestValidationSession"]:
        """Get all approved test validation sessions."""
        from app.models.database import TestValidationSession, TestQuestionAnswer, TestFeedbackEntry
        
        async with get_db_session() as session:
            stmt = select(TestValidationSession).where(
                and_(
                    TestValidationSession.validation_approved == True,
                    TestValidationSession.validation_status == "approved"
                )
            ).options(
                selectinload(TestValidationSession.test_questions).selectinload(TestQuestionAnswer.feedback_entries)
            ).order_by(TestValidationSession.approved_at.desc())
            
            result = await session.execute(stmt)
            return result.scalars().all()

    async def get_approved_feedback_context(self) -> List[Dict[str, Any]]:
        """Get structured feedback context from approved test validation sessions."""
        from app.models.database import TestValidationSession, TestQuestionAnswer, TestFeedbackEntry
        
        async with get_db_session() as session:
            # Query approved test validation sessions with their questions and feedback
            stmt = select(TestValidationSession).where(
                and_(
                    TestValidationSession.validation_approved == True,
                    TestValidationSession.feedback_applied == True
                )
            ).options(
                selectinload(TestValidationSession.test_questions).selectinload(TestQuestionAnswer.feedback_entries)
            ).order_by(TestValidationSession.approved_at.desc())
            
            result = await session.execute(stmt)
            approved_sessions = result.scalars().all()
            
            feedback_context = []
            
            for session in approved_sessions:
                for question_answer in session.test_questions:
                    # Only include questions that have processed feedback
                    processed_feedback = [fb for fb in question_answer.feedback_entries if fb.is_processed]
                    
                    if processed_feedback:
                        context_item = {
                            "session_id": session.session_uuid,
                            "question_number": question_answer.question_number,
                            "question": question_answer.question,
                            "original_answer": question_answer.ai_answer,
                            "expected_answer": question_answer.expected_answer,
                            "accuracy_score": question_answer.accuracy_score,
                            "feedback_entries": []
                        }
                        
                        for feedback in processed_feedback:
                            context_item["feedback_entries"].append({
                                "feedback_text": feedback.feedback_text,
                                "suggested_answer": feedback.suggested_answer,
                                "improvement_priority": feedback.improvement_priority,
                                "provided_by": feedback.provided_by,
                                "feedback_round": feedback.feedback_round
                            })
                        
                        feedback_context.append(context_item)
            
            return feedback_context
    
    async def get_all_feedback_context(self) -> List[Dict[str, Any]]:
        """Get structured feedback context from ALL test validation sessions (including non-approved)."""
        from app.models.database import TestValidationSession, TestQuestionAnswer, TestFeedbackEntry
        
        async with get_db_session() as session:
            # Query ALL test validation sessions with their questions and feedback
            # No filtering on validation_approved or feedback_applied
            stmt = select(TestValidationSession).options(
                selectinload(TestValidationSession.test_questions).selectinload(TestQuestionAnswer.feedback_entries)
            ).order_by(TestValidationSession.created_at.desc())
            
            result = await session.execute(stmt)
            all_sessions = result.scalars().all()
            
            feedback_context = []
            
            for session in all_sessions:
                for question_answer in session.test_questions:
                    # Include ALL feedback entries, not just processed ones
                    all_feedback = question_answer.feedback_entries
                    
                    if all_feedback:
                        context_item = {
                            "session_id": session.session_uuid,
                            "session_name": session.session_name,
                            "validation_approved": session.validation_approved,
                            "feedback_applied": session.feedback_applied,
                            "question_number": question_answer.question_number,
                            "question": question_answer.question,
                            "original_answer": question_answer.ai_answer,
                            "expected_answer": question_answer.expected_answer,
                            "accuracy_score": question_answer.accuracy_score,
                            "feedback_entries": []
                        }
                        
                        for feedback in all_feedback:
                            context_item["feedback_entries"].append({
                                "feedback_text": feedback.feedback_text,
                                "suggested_answer": feedback.suggested_answer,
                                "improvement_priority": feedback.improvement_priority,
                                "provided_by": feedback.provided_by,
                                "feedback_round": feedback.feedback_round,
                                "is_processed": feedback.is_processed
                            })
                        
                        feedback_context.append(context_item)
            
            return feedback_context
    
    async def delete_test_validation_session(self, session_uuid: str) -> bool:
        """Delete a test validation session and all related data."""
        from app.models.database import TestValidationSession
        
        async with get_db_session() as session:
            stmt = select(TestValidationSession).where(TestValidationSession.session_uuid == session_uuid)
            result = await session.execute(stmt)
            test_session = result.scalar_one_or_none()
            
            if test_session:
                await session.delete(test_session)  # Cascade will handle related questions and feedback
                await session.commit()
                
                self.logger.info(f"Deleted test validation session: {session_uuid}")
                return True
            
            return False
    
    async def update_feedback_entry(
        self,
        feedback_uuid: str,
        feedback_text: Optional[str] = None,
        suggested_answer: Optional[str] = None,
        improvement_priority: Optional[str] = None,
        feedback_metadata: Optional[Dict[str, Any]] = None
    ) -> Optional["TestFeedbackEntry"]:
        """Update an existing feedback entry."""
        from app.models.database import TestFeedbackEntry
        
        async with get_db_session() as session:
            stmt = select(TestFeedbackEntry).where(TestFeedbackEntry.feedback_uuid == feedback_uuid)
            result = await session.execute(stmt)
            feedback_entry = result.scalar_one_or_none()
            
            if feedback_entry:
                # Update only provided fields
                if feedback_text is not None:
                    feedback_entry.feedback_text = feedback_text
                if suggested_answer is not None:
                    feedback_entry.suggested_answer = suggested_answer
                if improvement_priority is not None:
                    feedback_entry.improvement_priority = improvement_priority
                if feedback_metadata is not None:
                    feedback_entry.feedback_metadata = feedback_metadata
                
                await session.commit()
                await session.refresh(feedback_entry)
                
                self.logger.info(f"Updated feedback entry: {feedback_uuid}")
                return feedback_entry
            
            return None
    
    async def delete_feedback_entry(self, feedback_uuid: str) -> bool:
        """Delete a feedback entry."""
        from app.models.database import TestFeedbackEntry, TestQuestionAnswer
        
        async with get_db_session() as session:
            stmt = select(TestFeedbackEntry).where(TestFeedbackEntry.feedback_uuid == feedback_uuid)
            result = await session.execute(stmt)
            feedback_entry = result.scalar_one_or_none()
            
            if feedback_entry:
                question_answer_id = feedback_entry.question_answer_id
                
                # Delete the feedback entry
                await session.delete(feedback_entry)
                
                # Check if there are any remaining feedback entries for this question
                remaining_feedback_stmt = select(TestFeedbackEntry).where(
                    TestFeedbackEntry.question_answer_id == question_answer_id
                )
                remaining_result = await session.execute(remaining_feedback_stmt)
                remaining_feedback = remaining_result.scalars().all()
                
                # Update the parent question's feedback status
                question_stmt = select(TestQuestionAnswer).where(TestQuestionAnswer.id == question_answer_id)
                question_result = await session.execute(question_stmt)
                question_answer = question_result.scalar_one_or_none()
                
                if question_answer:
                    if not remaining_feedback:
                        # No feedback left, mark as no feedback provided
                        question_answer.feedback_provided = False
                        question_answer.current_feedback_round = 0
                    else:
                        # Update to the highest remaining feedback round
                        max_round = max(fb.feedback_round for fb in remaining_feedback)
                        question_answer.current_feedback_round = max_round
                
                await session.commit()
                
                self.logger.info(f"Deleted feedback entry: {feedback_uuid}")
                return True
            
            return False
    
    async def get_feedback_entry(self, feedback_uuid: str) -> Optional["TestFeedbackEntry"]:
        """Get a feedback entry by UUID."""
        from app.models.database import TestFeedbackEntry
        
        async with get_db_session() as session:
            stmt = select(TestFeedbackEntry).where(TestFeedbackEntry.feedback_uuid == feedback_uuid)
            result = await session.execute(stmt)
            return result.scalar_one_or_none()
    
    async def get_all_feedback_for_question(self, question_text: str) -> List[Dict[str, Any]]:
        """Get all feedback entries across all sessions for questions with similar text."""
        from app.models.database import TestValidationSession, TestQuestionAnswer, TestFeedbackEntry
        
        async with get_db_session() as session:
            # Query all feedback entries for questions with similar text across all sessions
            stmt = select(TestFeedbackEntry).join(
                TestQuestionAnswer, TestFeedbackEntry.question_answer_id == TestQuestionAnswer.id
            ).join(
                TestValidationSession, TestQuestionAnswer.test_session_id == TestValidationSession.id
            ).where(
                TestQuestionAnswer.question.ilike(f"%{question_text}%")
            ).options(
                selectinload(TestFeedbackEntry.question_answer).selectinload(TestQuestionAnswer.test_session)
            ).order_by(TestFeedbackEntry.created_at.desc())
            
            result = await session.execute(stmt)
            feedback_entries = result.scalars().all()
            
            # Format the results
            feedback_history = []
            for feedback in feedback_entries:
                question_answer = feedback.question_answer
                test_session = question_answer.test_session
                
                feedback_data = {
                    "feedback_uuid": feedback.feedback_uuid,
                    "feedback_text": feedback.feedback_text,
                    "suggested_answer": feedback.suggested_answer,
                    "improvement_priority": feedback.improvement_priority,
                    "feedback_round": feedback.feedback_round,
                    "provided_by": feedback.provided_by,
                    "created_at": feedback.created_at.isoformat(),
                    "is_processed": feedback.is_processed,
                    "session_info": {
                        "session_uuid": test_session.session_uuid,
                        "session_name": test_session.session_name,
                        "test_document_filename": test_session.test_document_filename,
                        "validation_status": test_session.validation_status,
                        "created_at": test_session.created_at.isoformat()
                    },
                    "question_info": {
                        "question_number": question_answer.question_number,
                        "question": question_answer.question,
                        "ai_answer": question_answer.ai_answer,
                        "expected_answer": question_answer.expected_answer,
                        "accuracy_score": question_answer.accuracy_score
                    }
                }
                feedback_history.append(feedback_data)
            
            return feedback_history


# Global database service instance
database_service = DatabaseService()


def get_database_service() -> DatabaseService:
    """Get the database service instance."""
    return database_service 