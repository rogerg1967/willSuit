import uuid
import json
import aiofiles
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path
from app.models.document import TrainingDocuments, UploadedDocument, TrainingStatus, DocumentType
from app.models.analysis import (
    AnalysisResult, AnalysisStatus, AnswerCorrection, CorrectedAnswer, RegenerateAnswerRequest,
    TestAnalysisRequest, TestQuestionAnswer, TestResult, FeedbackRequest, FeedbackResponse,
    TestValidationStatus, ValidationApprovalRequest
)
from app.services.anthropic_service import AnthropicService
from app.services.pdf_encoder import PDFEncoder
from app.services.database_service import get_database_service
from app.utils.file_manager import FileManager
from app.utils.context_logger import get_context_logger


class DocumentAnalyzer:
    """Main service for orchestrating document analysis workflow."""
    
    def __init__(self, file_manager: FileManager):
        self.file_manager = file_manager
        self.pdf_encoder = PDFEncoder(file_manager)
        self.anthropic_service = AnthropicService(self.pdf_encoder)
        self.context_logger = get_context_logger()
        
        # In-memory storage for session data (in production, use Redis or database)
        self.training_sessions: Dict[str, TrainingDocuments] = {}
        self.analysis_sessions: Dict[str, Dict[str, Any]] = {}
        self.analysis_results: Dict[str, AnalysisResult] = {}
        
        # Storage for individually uploaded training documents
        self.individual_training_docs: Dict[str, UploadedDocument] = {
            "sample": None,
            "reference": None,
            "template": None
        }
        
        # Database service for training state management
        self.database_service = get_database_service()
        
        self.context_logger.log_system_event('document_analyzer_initialized', {
            'database_service_available': self.database_service is not None
        })
    
    async def initialize(self) -> bool:
        """Initialize the document analyzer service."""
        try:
            self.context_logger.log_system_event('document_analyzer_init_start', {})
            
            # Try to load training state from database
            await self.load_training_state()
            
            # Initialize Anthropic service
            client_initialized = await self.anthropic_service.initialize_client()
            
            self.context_logger.log_system_event('document_analyzer_init_complete', {
                'client_initialized': client_initialized
            })
            
            return client_initialized
        except Exception as e:
            self.context_logger.log_error('system_events', 'system', 'initialization_failed', str(e))
            return False
    
    async def save_training_state(self) -> bool:
        """Save training state to database."""
        try:
            self.context_logger.log_system_event('training_state_save_start', {})
            
            # Always create a new training session for each training completion
            sample_file_id = None
            reference_file_id = None
            template_file_id = None
            
            # Get file IDs from individual training documents
            if self.individual_training_docs.get("sample"):
                sample_doc = self.individual_training_docs["sample"]
                if sample_doc.file_uuid:
                    sample_file_metadata = await self.database_service.get_file_metadata(sample_doc.file_uuid)
                    if sample_file_metadata:
                        sample_file_id = sample_file_metadata.id
                        self.context_logger.log_system_event('sample_file_found', {
                            'file_uuid': sample_doc.file_uuid,
                            'file_id': sample_file_metadata.id,
                            'filename': sample_file_metadata.original_filename
                        })
            
            if self.individual_training_docs.get("reference"):
                reference_doc = self.individual_training_docs["reference"]
                if reference_doc.file_uuid:
                    reference_file_metadata = await self.database_service.get_file_metadata(reference_doc.file_uuid)
                    if reference_file_metadata:
                        reference_file_id = reference_file_metadata.id
                        self.context_logger.log_system_event('reference_file_found', {
                            'file_uuid': reference_doc.file_uuid,
                            'file_id': reference_file_metadata.id,
                            'filename': reference_file_metadata.original_filename
                        })
            
            if self.individual_training_docs.get("template"):
                template_doc = self.individual_training_docs["template"]
                if template_doc.file_uuid:
                    template_file_metadata = await self.database_service.get_file_metadata(template_doc.file_uuid)
                    if template_file_metadata:
                        template_file_id = template_file_metadata.id
                        self.context_logger.log_system_event('template_file_found', {
                            'file_uuid': template_doc.file_uuid,
                            'file_id': template_file_metadata.id,
                            'filename': template_file_metadata.original_filename
                        })
            
            # Create new training session
            training_session = await self.database_service.create_training_session(
                session_name=f"Training Session {datetime.now().isoformat()}",
                sample_file_id=sample_file_id,
                reference_file_id=reference_file_id,
                template_file_id=template_file_id
            )
            
            # Update training session status
            if self.anthropic_service.training_context:
                await self.database_service.update_training_session_status(
                    training_session.session_uuid,
                    status="completed",
                    is_successful=True,
                    training_context=self.anthropic_service.training_context
                )
                
                self.context_logger.log_system_event('training_state_saved', {
                    'session_uuid': training_session.session_uuid,
                    'context_size': len(self.anthropic_service.training_context),
                    'sample_file_id': sample_file_id,
                    'reference_file_id': reference_file_id,
                    'template_file_id': template_file_id
                })
            
            return True
        except Exception as e:
            self.context_logger.log_error('system_events', 'system', 'training_state_save_failed', str(e))
            return False
    
    async def load_training_state(self) -> bool:
        """Load training state from database."""
        try:
            self.context_logger.log_system_event('training_state_load_start', {})
            
            # Get active training session
            training_session = await self.database_service.get_active_training_session()
            
            if not training_session:
                self.context_logger.log_system_event('no_active_training_session', {})
                return True
            
            # Load training documents from database
            loaded_docs = {}
            
            if training_session.sample_file_id and training_session.sample_file:
                sample_file = training_session.sample_file
                if sample_file and sample_file.local_file_path and Path(sample_file.local_file_path).exists():
                    self.individual_training_docs["sample"] = UploadedDocument(
                        filename=sample_file.original_filename,
                        file_size=sample_file.file_size,
                        content_type=sample_file.content_type,
                        document_type=DocumentType(sample_file.document_type),
                        upload_timestamp=sample_file.created_at.isoformat(),
                        file_path=sample_file.local_file_path,
                        file_id=sample_file.anthropic_file_id or "",
                        file_created_at=sample_file.anthropic_uploaded_at.isoformat() if sample_file.anthropic_uploaded_at else "",
                        file_uuid=sample_file.file_uuid
                    )
                    loaded_docs["sample"] = sample_file.original_filename
            
            if training_session.reference_file_id and training_session.reference_file:
                reference_file = training_session.reference_file
                if reference_file and reference_file.local_file_path and Path(reference_file.local_file_path).exists():
                    self.individual_training_docs["reference"] = UploadedDocument(
                        filename=reference_file.original_filename,
                        file_size=reference_file.file_size,
                        content_type=reference_file.content_type,
                        document_type=DocumentType(reference_file.document_type),
                        upload_timestamp=reference_file.created_at.isoformat(),
                        file_path=reference_file.local_file_path,
                        file_id=reference_file.anthropic_file_id or "",
                        file_created_at=reference_file.anthropic_uploaded_at.isoformat() if reference_file.anthropic_uploaded_at else "",
                        file_uuid=reference_file.file_uuid
                    )
                    loaded_docs["reference"] = reference_file.original_filename
            
            if training_session.template_file_id and training_session.template_file:
                template_file = training_session.template_file
                if template_file and template_file.local_file_path and Path(template_file.local_file_path).exists():
                    self.individual_training_docs["template"] = UploadedDocument(
                        filename=template_file.original_filename,
                        file_size=template_file.file_size,
                        content_type=template_file.content_type,
                        document_type=DocumentType(template_file.document_type),
                        upload_timestamp=template_file.created_at.isoformat(),
                        file_path=template_file.local_file_path,
                        file_id=template_file.anthropic_file_id or "",
                        file_created_at=template_file.anthropic_uploaded_at.isoformat() if template_file.anthropic_uploaded_at else "",
                        file_uuid=template_file.file_uuid
                    )
                    loaded_docs["template"] = template_file.original_filename
            
            self.context_logger.log_system_event('training_documents_loaded', {
                'loaded_documents': loaded_docs,
                'session_uuid': training_session.session_uuid
            })
            
            # If we have all documents and training was previously completed, rebuild training context
            if (self.has_all_training_documents() and 
                training_session.status == "completed" and 
                training_session.is_successful):
                
                training_docs = TrainingDocuments(
                    sample_document=self.individual_training_docs["sample"],
                    reference_document=self.individual_training_docs["reference"],
                    template_document=self.individual_training_docs["template"]
                )
                
                # Rebuild the training context in AnthropicService
                self.context_logger.log_system_event('training_context_rebuild_start', {})
                context_created = await self.anthropic_service.create_training_context(training_docs)
                
                if context_created:
                    self.context_logger.log_system_event('training_context_rebuild_success', {})
                else:
                    self.context_logger.log_error('system_events', 'system', 'training_context_rebuild_failed', 'Failed to restore training context from database')
            
            return True
        except Exception as e:
            self.context_logger.log_error('system_events', 'system', 'training_state_load_failed', str(e))
            return False
    
    async def store_training_document(self, document: UploadedDocument) -> bool:
        """Store an individually uploaded training document."""
        try:
            doc_type = document.document_type.value
            if doc_type in self.individual_training_docs:
                self.individual_training_docs[doc_type] = document
                
                self.context_logger.log_system_event('training_document_stored', {
                    'document_type': doc_type,
                    'filename': document.filename,
                    'file_size': document.file_size
                })
                
                return True
            return False
        except Exception as e:
            self.context_logger.log_error('system_events', 'system', 'training_document_store_failed', str(e), {
                'document_type': getattr(document, 'document_type', 'unknown'),
                'filename': getattr(document, 'filename', 'unknown')
            })
            return False
    
    def has_all_training_documents(self) -> bool:
        """Check if all three training documents are available."""
        return (self.individual_training_docs["sample"] is not None and
                self.individual_training_docs["reference"] is not None and
                self.individual_training_docs["template"] is not None)
    
    async def process_individual_training_documents(self) -> TrainingStatus:
        """Process individually uploaded training documents."""
        try:
            # Check if all documents are available
            if not self.has_all_training_documents():
                return TrainingStatus(
                    status="failed",
                    message="Not all training documents are uploaded. Please upload sample, reference, and template documents.",
                    progress=0,
                    completed=False
                )
            
            # Create TrainingDocuments object from individual documents
            training_docs = TrainingDocuments(
                sample_document=self.individual_training_docs["sample"],
                reference_document=self.individual_training_docs["reference"],
                template_document=self.individual_training_docs["template"]
            )
            
            # Process training using the existing method
            return await self.process_training_documents(training_docs)
            
        except Exception as e:
            return TrainingStatus(
                status="failed",
                message=f"Training failed: {str(e)}",
                progress=0,
                completed=False
            )
    
    async def process_training_documents(self, training_docs: TrainingDocuments) -> TrainingStatus:
        """Process training documents and train the AI model."""
        try:
            # Generate session ID for training
            session_id = str(uuid.uuid4())
            
            # Store training documents
            self.training_sessions[session_id] = training_docs
            
            # Update status to processing
            status = TrainingStatus(
                status="processing",
                message="Training AI model with provided documents...",
                progress=25,
                completed=False
            )
            
            # Train the AI with documents
            training_success = await self.anthropic_service.train_answering_style(training_docs)
            
            if training_success:
                # Save training state to database after successful training
                await self.save_training_state()
                
                status = TrainingStatus(
                    status="completed",
                    message="Training completed successfully. AI is ready for document analysis.",
                    progress=100,
                    completed=True
                )
            else:
                status = TrainingStatus(
                    status="failed",
                    message="Training failed. Please check your documents and try again.",
                    progress=0,
                    completed=False
                )
            
            return status
            
        except Exception as e:
            return TrainingStatus(
                status="failed",
                message=f"Training failed: {str(e)}",
                progress=0,
                completed=False
            )
    
    async def analyze_document(self, document: UploadedDocument) -> AnalysisStatus:
        """Analyze a document and return structured Q&A results."""
        try:
            # Generate session ID for analysis
            session_id = str(uuid.uuid4())
            
            # Initialize analysis session
            self.analysis_sessions[session_id] = {
                "document": document,
                "start_time": datetime.now(),
                "status": "processing"
            }
            
            # Create initial status
            status = AnalysisStatus(
                session_id=session_id,
                status="processing",
                message="Analyzing document with AI...",
                progress=50,
                completed=False
            )
            
            # Get approved feedback context to improve analysis
            feedback_context = await self.get_approved_feedback_context()
            
            # Log feedback context usage
            self.context_logger.log_system_event('feedback_context_retrieved', {
                'session_id': session_id,
                'document_filename': document.filename,
                'has_feedback_context': bool(feedback_context),
                'feedback_context_length': len(feedback_context) if feedback_context else 0
            })
            
            # Perform analysis using trained model with feedback context
            analysis_result = await self.anthropic_service.analyze_document_with_training(
                document, session_id, feedback_context
            )
            
            if analysis_result:
                # Store results
                self.analysis_results[session_id] = analysis_result
                self.analysis_sessions[session_id]["status"] = "completed"
                
                status = AnalysisStatus(
                    session_id=session_id,
                    status="completed",
                    message="Document analysis completed successfully.",
                    progress=100,
                    completed=True,
                    results=analysis_result
                )
            else:
                status = AnalysisStatus(
                    session_id=session_id,
                    status="failed",
                    message="Analysis failed. Please try again.",
                    progress=0,
                    completed=False
                )
            
            return status
            
        except ValueError as e:
            # Training context not available
            return AnalysisStatus(
                session_id="",
                status="failed",
                message=str(e),
                progress=0,
                completed=False
            )
        except Exception as e:
            return AnalysisStatus(
                session_id="",
                status="failed",
                message=f"Analysis failed: {str(e)}",
                progress=0,
                completed=False
            )
    
    async def get_analysis_results(self, session_id: str) -> Optional[AnalysisResult]:
        """Retrieve analysis results for a session."""
        return self.analysis_results.get(session_id)
    
    async def correct_answer(self, correction: AnswerCorrection) -> Optional[CorrectedAnswer]:
        """Correct an answer based on user feedback."""
        try:
            # Get the analysis session
            session = self.analysis_sessions.get(correction.session_id)
            if not session:
                return None
            
            document = session["document"]
            
            # Get corrected answer from AI
            corrected_text = await self.anthropic_service.correct_answer(
                correction.session_id,
                correction.question_number,
                correction.correction_prompt,
                correction.current_answer,
                document
            )
            
            if corrected_text:
                # Update the stored results
                if correction.session_id in self.analysis_results:
                    result = self.analysis_results[correction.session_id]
                    for qa in result.questions_answers:
                        if qa.question_number == correction.question_number:
                            original_answer = qa.answer
                            qa.answer = corrected_text
                            
                            return CorrectedAnswer(
                                question_number=correction.question_number,
                                original_answer=original_answer,
                                corrected_answer=corrected_text,
                                correction_reason=correction.correction_prompt
                            )
            
            return None
            
        except Exception as e:
            print(f"Error correcting answer: {e}")
            return None
    
    async def regenerate_answer(self, request: RegenerateAnswerRequest) -> Optional[str]:
        """Regenerate an answer for a specific question."""
        try:
            # Get the analysis session
            session = self.analysis_sessions.get(request.session_id)
            if not session:
                return None
            
            document = session["document"]
            
            # Find the question
            if request.session_id in self.analysis_results:
                result = self.analysis_results[request.session_id]
                for qa in result.questions_answers:
                    if qa.question_number == request.question_number:
                        # Regenerate answer
                        new_answer = await self.anthropic_service.regenerate_answer(
                            request.session_id,
                            request.question_number,
                            qa.question,
                            document,
                            request.additional_context
                        )
                        
                        if new_answer:
                            # Update the stored result
                            qa.answer = new_answer
                            return new_answer
            
            return None
            
        except Exception as e:
            print(f"Error regenerating answer: {e}")
            return None
    
    def get_training_status(self) -> TrainingStatus:
        """Get current training status."""
        # Check if we have training context
        has_training_context = self.anthropic_service.training_context is not None
        has_training_messages = len(self.anthropic_service.training_messages) > 0
        has_all_docs = self.has_all_training_documents()
        
        # Debug logging
        print(f"Training status check:")
        print(f"  - Has training context: {has_training_context}")
        print(f"  - Has training messages: {has_training_messages}")
        print(f"  - Has all documents: {has_all_docs}")
        
        # Check if we have training context and messages
        if has_training_context and has_training_messages:
            return TrainingStatus(
                status="completed",
                message="Training is ready. You can now analyze documents.",
                progress=100,
                completed=True
            )
        elif has_all_docs:
            return TrainingStatus(
                status="ready_for_training",
                message="All training documents are uploaded. Ready to start training.",
                progress=75,
                completed=False
            )
        else:
            missing_docs = []
            if not self.individual_training_docs["sample"]:
                missing_docs.append("sample")
            if not self.individual_training_docs["reference"]:
                missing_docs.append("reference")
            if not self.individual_training_docs["template"]:
                missing_docs.append("template")
            
            return TrainingStatus(
                status="not_started",
                message=f"Missing training documents: {', '.join(missing_docs)}. Please upload all required documents.",
                progress=0,
                completed=False
            )
    
    def get_analysis_status(self, session_id: str) -> Optional[AnalysisStatus]:
        """Get analysis status for a session."""
        if session_id not in self.analysis_sessions:
            return None
        
        session = self.analysis_sessions[session_id]
        
        if session["status"] == "completed" and session_id in self.analysis_results:
            return AnalysisStatus(
                session_id=session_id,
                status="completed",
                message="Analysis completed successfully.",
                progress=100,
                completed=True,
                results=self.analysis_results[session_id]
            )
        elif session["status"] == "processing":
            return AnalysisStatus(
                session_id=session_id,
                status="processing",
                message="Analysis in progress...",
                progress=50,
                completed=False
            )
        else:
            return AnalysisStatus(
                session_id=session_id,
                status="failed",
                message="Analysis failed.",
                progress=0,
                completed=False
            )
    
    async def export_results(self, session_id: str, format: str, include_source_context: bool = True) -> Optional[Dict[str, Any]]:
        """Export analysis results in specified format."""
        if session_id not in self.analysis_results:
            return None
        
        result = self.analysis_results[session_id]
        
        if format == "json":
            return {
                "session_id": result.session_id,
                "document_filename": result.document_filename,
                "analysis_timestamp": result.analysis_timestamp,
                "total_questions": result.total_questions,
                "processing_time": result.processing_time,
                "questions_answers": [
                    {
                        "question_number": qa.question_number,
                        "question": qa.question,
                        "answer": qa.answer,
                        "confidence": qa.confidence,
                        "source_context": qa.source_context if include_source_context else None
                    }
                    for qa in result.questions_answers
                ]
            }
        
        # For PDF and Word formats, return structured data that can be processed by frontend
        return {
            "format": format,
            "data": {
                "title": f"Analysis Report - {result.document_filename}",
                "timestamp": result.analysis_timestamp,
                "questions_answers": result.questions_answers,
                "include_source_context": include_source_context
            }
        }

    async def reset_training_context(self) -> bool:
        """Reset all training data and clear context (soft delete)."""
        try:
            print("🔄 [DEBUG] Starting training context reset...")
            
            # Get Anthropic file IDs to delete and clean up database
            anthropic_file_ids = await self.database_service.cleanup_training_reset()
            
            # Delete files from Anthropic Files API
            deleted_count = 0
            for file_id in anthropic_file_ids:
                try:
                    success = self.pdf_encoder.delete_file_from_anthropic(file_id)
                    if success:
                        deleted_count += 1
                        print(f"✅ [DEBUG] Deleted file {file_id} from Anthropic")
                    else:
                        print(f"⚠️  [DEBUG] Failed to delete file {file_id} from Anthropic")
                except Exception as e:
                    print(f"⚠️  [DEBUG] Error deleting file {file_id} from Anthropic: {e}")
            
            print(f"🗑️  [DEBUG] Deleted {deleted_count}/{len(anthropic_file_ids)} files from Anthropic")
            
            # Clear in-memory training data
            self.individual_training_docs = {
                "sample": None,
                "reference": None,
                "template": None
            }
            
            # Clear training sessions
            self.training_sessions.clear()
            
            # Clear analysis sessions and results
            self.analysis_sessions.clear()
            self.analysis_results.clear()
            
            # Note: Test validation sessions are managed in the database, not in-memory
            
            # Clear anthropic service context
            self.anthropic_service.training_context = None
            self.anthropic_service.training_messages = []
            self.anthropic_service.cached_training_context = None
            self.anthropic_service.training_messages_cache = None
            
            # Log the reset operation
            self.context_logger.log_system_event('training_context_reset', {
                'files_deleted_from_anthropic': deleted_count,
                'total_files_found': len(anthropic_file_ids),
                'database_cleanup_completed': True
            })
            
            print("✅ [DEBUG] Training context reset completed successfully")
            return True
            
        except Exception as e:
            print(f"💥 [DEBUG] Error resetting training context: {e}")
            return False

    async def hard_reset_training(self) -> bool:
        """Completely clear all training data from database and Anthropic (hard delete).
        
        This method performs the following actions:
        1. Clear conversation_messages
        2. Clear chat_contexts
        3. Get files from file_metadata, delete them on anthropic, then clear all file_metadata
        4. Clear training_sessions
        """
        try:
            print("🔄 [DEBUG] Starting hard training reset...")
            
            # Get Anthropic file IDs to delete and completely clear database
            anthropic_file_ids = await self.database_service.hard_reset_training_data()
            
            # Delete files from Anthropic Files API
            deleted_count = 0
            for file_id in anthropic_file_ids:
                try:
                    success = self.pdf_encoder.delete_file_from_anthropic(file_id)
                    if success:
                        deleted_count += 1
                        print(f"✅ [DEBUG] Deleted file {file_id} from Anthropic")
                    else:
                        print(f"⚠️  [DEBUG] Failed to delete file {file_id} from Anthropic")
                except Exception as e:
                    print(f"⚠️  [DEBUG] Error deleting file {file_id} from Anthropic: {e}")
            
            print(f"🗑️  [DEBUG] Deleted {deleted_count}/{len(anthropic_file_ids)} files from Anthropic")
            
            # Clear in-memory training data
            self.individual_training_docs = {
                "sample": None,
                "reference": None,
                "template": None
            }
            
            # Clear training sessions
            self.training_sessions.clear()
            
            # Clear analysis sessions and results
            self.analysis_sessions.clear()
            self.analysis_results.clear()
            
            # Note: Test validation sessions are managed in the database, not in-memory
            
            # Clear anthropic service context
            self.anthropic_service.training_context = None
            self.anthropic_service.training_messages = []
            self.anthropic_service.cached_training_context = None
            self.anthropic_service.training_messages_cache = None
            
            # Log the reset operation
            self.context_logger.log_system_event('hard_training_reset', {
                'files_deleted_from_anthropic': deleted_count,
                'total_files_found': len(anthropic_file_ids),
                'database_hard_reset_completed': True
            })
            
            print("✅ [DEBUG] Hard training reset completed successfully")
            return True
            
        except Exception as e:
            print(f"💥 [DEBUG] Error in hard training reset: {e}")
            return False

    # Test validation methods
    async def analyze_test_document(self, document: UploadedDocument, expected_answers: Optional[List[Dict[str, Any]]] = None) -> TestValidationStatus:
        """Analyze a test document and store results in database."""
        
        try:
            print("🧪 [DEBUG] Starting test document analysis...")
            
            # Check if training is completed
            if not self.anthropic_service.training_context:
                return TestValidationStatus(
                    test_session_id="",
                    status="failed",
                    message="Training context not available. Please complete training first.",
                    progress=0,
                    completed=False,
                    validation_approved=False
                )
            
            # Create test document in database if not exists
            test_document_file = None
            if document.file_uuid:
                test_document_file = await self.database_service.get_file_metadata(document.file_uuid)
            
            if not test_document_file:
                # Store the test document in database
                test_document_file = await self.database_service.store_file_metadata(
                    filename=document.filename,
                    original_filename=document.filename,
                    file_size=document.file_size,
                    content_type=document.content_type,
                    document_type=DocumentType.ANALYSIS,  # Use ANALYSIS type for test documents
                    local_file_path=document.file_path,
                    anthropic_file_id=document.file_id
                )
                document.file_uuid = test_document_file.file_uuid
            
            # Get current training session
            training_session = await self.database_service.get_active_training_session()
            
            # Create test validation session in database
            test_session = await self.database_service.create_test_validation_session(
                session_name=f"Test: {document.filename}",
                test_document_id=test_document_file.id,
                test_document_filename=document.filename,
                training_session_id=training_session.id if training_session else None,
                expected_answers=expected_answers,
                session_metadata={
                    "document_type": document.document_type.value,
                    "file_size": document.file_size,
                    "content_type": document.content_type
                }
            )
            
            # Update progress to processing
            await self.database_service.update_test_validation_session(
                test_session.session_uuid,
                status="processing",
                progress_percentage=25
            )
            
            # Get ALL feedback context to improve test analysis (including non-approved)
            feedback_context = await self.get_all_feedback_context()
            
            # Log feedback context usage for test validation
            self.context_logger.log_system_event('test_validation_all_feedback_context_retrieved', {
                'session_id': test_session.session_uuid,
                'document_filename': document.filename,
                'has_feedback_context': bool(feedback_context),
                'feedback_context_length': len(feedback_context) if feedback_context else 0,
                'feedback_type': 'all_feedback_including_non_approved'
            })
            
            # Analyze the document using the trained AI with feedback context
            analysis_result = await self.anthropic_service.analyze_document_with_training(document, test_session.session_uuid, feedback_context)
            
            if not analysis_result:
                await self.database_service.update_test_validation_session(
                    test_session.session_uuid,
                    status="failed",
                    progress_percentage=0
                )
                return TestValidationStatus(
                    test_session_id=test_session.session_uuid,
                    status="failed",
                    message="Test document analysis failed.",
                    progress=0,
                    completed=False,
                    validation_approved=False
                )
            
            # Store questions and answers in database
            total_questions = len(analysis_result.questions_answers)
            overall_accuracy = 0.0
            accuracy_scores = []
            
            for qa in analysis_result.questions_answers:
                # Calculate accuracy if expected answer provided
                expected_answer = None
                accuracy_score = None
                
                if expected_answers:
                    for expected in expected_answers:
                        if expected.get("question_number") == qa.question_number:
                            expected_answer = expected.get("answer", "")
                            accuracy_score = self._calculate_answer_similarity(qa.answer, expected_answer)
                            accuracy_scores.append(accuracy_score)
                            break
                
                # Store question/answer in database
                await self.database_service.create_test_question_answer(
                    test_session_id=test_session.id,
                    question_number=qa.question_number,
                    question=qa.question,
                    ai_answer=qa.answer,
                    expected_answer=expected_answer,
                    confidence=qa.confidence,
                    accuracy_score=accuracy_score,
                    source_context=qa.source_context
                )
            
            # Calculate overall accuracy
            if accuracy_scores:
                overall_accuracy = sum(accuracy_scores) / len(accuracy_scores)
            
            # Update test session with final results
            await self.database_service.update_test_validation_session(
                test_session.session_uuid,
                status="completed",
                total_questions=total_questions,
                overall_accuracy=overall_accuracy,
                processing_time=analysis_result.processing_time,
                progress_percentage=100,
                validation_status="pending"
            )
            
            # Get the updated test session with all related data
            updated_test_session = await self.database_service.get_test_validation_session(
                test_session.session_uuid,
                include_questions=True
            )
            
            # Convert to TestResult format
            test_result = self._convert_db_session_to_test_result(updated_test_session)
            
            return TestValidationStatus(
                test_session_id=test_session.session_uuid,
                status="completed",
                message="Test analysis completed. Please review the results.",
                progress=100,
                completed=True,
                validation_approved=False,
                test_results=test_result,
                feedback_applied=False
            )
            
        except Exception as e:
            print(f"💥 [DEBUG] Error in test document analysis: {e}")
            return TestValidationStatus(
                test_session_id="",
                status="failed",
                message=f"Test analysis failed: {str(e)}",
                progress=0,
                completed=False,
                validation_approved=False
            )
    
    def _calculate_answer_similarity(self, ai_answer: str, expected_answer: str) -> float:
        """Calculate similarity between AI answer and expected answer."""
        # Simple similarity calculation - in production, use more sophisticated methods
        if not ai_answer or not expected_answer:
            return 0.0
        
        ai_words = set(ai_answer.lower().split())
        expected_words = set(expected_answer.lower().split())
        
        if not expected_words:
            return 0.0
        
        intersection = ai_words.intersection(expected_words)
        similarity = len(intersection) / len(expected_words)
        
        return min(similarity, 1.0)
    
    async def provide_feedback(self, feedback_request: FeedbackRequest) -> FeedbackResponse:
        """Process feedback and store in database."""
        try:
            print(f"📝 [DEBUG] Processing feedback for session {feedback_request.test_session_id}")
            
            # Get test session from database
            test_session = await self.database_service.get_test_validation_session(
                feedback_request.test_session_id,
                include_questions=True
            )
            
            if not test_session:
                raise ValueError("Test session not found")
            
            # Find the specific question
            target_question = None
            for question in test_session.test_questions:
                if question.question_number == feedback_request.question_number:
                    target_question = question
                    break
            
            if not target_question:
                raise ValueError(f"Question {feedback_request.question_number} not found")
            
            # Determine feedback round
            feedback_round = feedback_request.feedback_round
            if feedback_round is None:
                feedback_round = target_question.current_feedback_round + 1
            
            # Store feedback in database
            feedback_entry = await self.database_service.create_test_feedback_entry(
                question_answer_id=target_question.id,
                feedback_text=feedback_request.feedback_text,
                suggested_answer=feedback_request.suggested_answer,
                improvement_priority=feedback_request.improvement_priority,
                feedback_round=feedback_round,
                provided_by="user"  # Could be made configurable
            )
            
            # Regenerate answer with feedback if requested
            original_answer = target_question.ai_answer
            improved_answer = original_answer
            improvement_applied = False
            
            if feedback_request.suggested_answer:
                # Use the anthropic service to improve the answer
                improved_answer_result = await self.anthropic_service.improve_answer_with_feedback(
                    target_question.question,
                    original_answer,
                    feedback_request.feedback_text,
                    feedback_request.suggested_answer,
                    feedback_request.test_session_id
                )
                
                if improved_answer_result:
                    improved_answer = improved_answer_result
                    improvement_applied = True
                    
                    # Update the question answer in database
                    # Note: This would require adding an update method to database_service
                    # For now, we'll store the improvement in metadata
            
            return FeedbackResponse(
                question_number=feedback_request.question_number,
                original_answer=original_answer,
                improved_answer=improved_answer,
                improvement_applied=improvement_applied,
                feedback_reason=feedback_request.feedback_text,
                feedback_uuid=feedback_entry.feedback_uuid
            )
            
        except Exception as e:
            print(f"💥 [DEBUG] Error processing feedback: {e}")
            raise ValueError(f"Failed to process feedback: {str(e)}")
    
    async def approve_validation(self, approval_request: ValidationApprovalRequest) -> TestValidationStatus:
        """Process validation approval and update database."""
        try:
            print(f"✅ [DEBUG] Processing validation approval for {approval_request.test_session_id}")
            
            # Get test session from database
            test_session = await self.database_service.get_test_validation_session(
                approval_request.test_session_id,
                include_questions=True
            )
            
            if not test_session:
                raise ValueError("Test session not found")
            
            # Update validation status
            validation_status = "approved" if approval_request.approved else "needs_improvement"
            
            await self.database_service.update_test_validation_session(
                approval_request.test_session_id,
                validation_status=validation_status,
                validation_approved=approval_request.approved,
                approved_by="user",  # Could be made configurable
                approval_notes=approval_request.feedback_notes,
                feedback_applied=True if approval_request.approved else False
            )
            
            # Apply feedback to training context if approved
            if approval_request.approved:
                # Get all feedback for this session
                feedback_list = []
                for question in test_session.test_questions:
                    for feedback_entry in question.feedback_entries:
                        # Convert database feedback to FeedbackRequest format
                        feedback_request = FeedbackRequest(
                            test_session_id=approval_request.test_session_id,
                            question_number=question.question_number,
                            feedback_text=feedback_entry.feedback_text,
                            suggested_answer=feedback_entry.suggested_answer,
                            improvement_priority=feedback_entry.improvement_priority,
                            feedback_round=feedback_entry.feedback_round
                        )
                        feedback_list.append(feedback_request)
                
                if feedback_list:
                    await self.anthropic_service.apply_feedback_to_training_context(feedback_list)
            
            # Get updated test session
            updated_test_session = await self.database_service.get_test_validation_session(
                approval_request.test_session_id,
                include_questions=True
            )
            
            test_result = self._convert_db_session_to_test_result(updated_test_session)
            
            return TestValidationStatus(
                test_session_id=approval_request.test_session_id,
                status="approved" if approval_request.approved else "needs_improvement",
                message="Validation approved. You can now proceed to document analysis." if approval_request.approved else "Validation requires improvement.",
                progress=100,
                completed=True,
                validation_approved=approval_request.approved,
                test_results=test_result,
                feedback_applied=True
            )
            
        except Exception as e:
            print(f"💥 [DEBUG] Error in approval processing: {e}")
            raise ValueError(f"Failed to process approval: {str(e)}")
    
    def get_test_validation_status(self, test_session_id: str) -> Optional[TestValidationStatus]:
        """Get the current status of a test validation session from database."""
        import asyncio
        
        try:
            # Run async database call in sync context
            test_session = asyncio.run(
                self.database_service.get_test_validation_session(test_session_id, include_questions=True)
            )
            
            if not test_session:
                return None
            
            test_result = self._convert_db_session_to_test_result(test_session)
            
            # Determine status based on validation status
            if test_session.validation_status == "approved":
                return TestValidationStatus(
                    test_session_id=test_session_id,
                    status="approved",
                    message="Validation approved. Ready for document analysis.",
                    progress=100,
                    completed=True,
                    validation_approved=True,
                    test_results=test_result,
                    feedback_applied=test_session.feedback_applied
                )
            elif test_session.validation_status == "needs_improvement":
                return TestValidationStatus(
                    test_session_id=test_session_id,
                    status="needs_improvement",
                    message="Requires improvement. Please provide feedback.",
                    progress=75,
                    completed=False,
                    validation_approved=False,
                    test_results=test_result,
                    feedback_applied=test_session.feedback_applied
                )
            else:
                # Pending review
                return TestValidationStatus(
                    test_session_id=test_session_id,
                    status="pending_review",
                    message="Test completed. Please review results and provide feedback.",
                    progress=test_session.progress_percentage,
                    completed=test_session.status == "completed",
                    validation_approved=False,
                    test_results=test_result,
                    feedback_applied=test_session.feedback_applied
                )
                
        except Exception as e:
            print(f"💥 [DEBUG] Error getting test validation status: {e}")
            return None
    
    def get_test_results(self, test_session_id: str) -> Optional[TestResult]:
        """Get test results for a specific test session from database."""
        import asyncio
        
        try:
            test_session = asyncio.run(
                self.database_service.get_test_validation_session(test_session_id, include_questions=True)
            )
            
            if not test_session:
                return None
            
            return self._convert_db_session_to_test_result(test_session)
            
        except Exception as e:
            print(f"💥 [DEBUG] Error getting test results: {e}")
            return None
    
    async def has_approved_validation(self) -> bool:
        """Check if there are any approved validation sessions."""
        try:
            approved_sessions = await self.database_service.get_approved_test_validation_sessions()
            return len(approved_sessions) > 0
        except Exception as e:
            self.context_logger.log_error('system_events', 'system', 'approved_validation_check_failed', str(e))
            return False

    async def get_approved_feedback_context(self) -> str:
        """Get structured feedback context from approved test validation sessions."""
        try:
            feedback_data = await self.database_service.get_approved_feedback_context()
            
            if not feedback_data:
                return ""
            
            # Format the feedback context for the AI prompt
            context_lines = ["Based on previous feedback and improvements:"]
            
            for item in feedback_data:
                context_lines.append(f"\n--- Question Type: {item['question']} ---")
                context_lines.append(f"Previous AI Answer: {item['original_answer']}")
                
                if item['expected_answer']:
                    context_lines.append(f"Expected Answer: {item['expected_answer']}")
                
                if item['accuracy_score']:
                    context_lines.append(f"Accuracy Score: {item['accuracy_score']:.2f}")
                
                # Add feedback entries
                for feedback in item['feedback_entries']:
                    priority = feedback['improvement_priority']
                    context_lines.append(f"Feedback ({priority} priority): {feedback['feedback_text']}")
                    
                    if feedback['suggested_answer']:
                        context_lines.append(f"Suggested Answer: {feedback['suggested_answer']}")
                
                context_lines.append("")  # Empty line for separation
            
            # Add general guidance
            context_lines.append("\nKey Improvements to Apply:")
            context_lines.append("- Use the feedback patterns above to improve answer quality")
            context_lines.append("- Pay attention to high and critical priority feedback")
            context_lines.append("- Maintain the established style while incorporating improvements")
            context_lines.append("- Be more specific and accurate based on the feedback patterns")
            
            return "\n".join(context_lines)
            
        except Exception as e:
            self.context_logger.log_error('system_events', 'system', 'feedback_context_retrieval_failed', str(e))
            return ""
    
    async def get_all_feedback_context(self) -> str:
        """Get structured feedback context from ALL test validation sessions (including non-approved)."""
        try:
            feedback_data = await self.database_service.get_all_feedback_context()
            
            if not feedback_data:
                return ""
            
            # Format the feedback context for the AI prompt
            context_lines = ["Based on ALL previous feedback (including non-approved sessions):"]
            
            for item in feedback_data:
                session_status = "✅ APPROVED" if item['validation_approved'] else "⚠️  NOT APPROVED"
                feedback_status = "✅ APPLIED" if item['feedback_applied'] else "⚠️  NOT APPLIED"
                
                context_lines.append(f"\n--- Question Type: {item['question']} ---")
                #context_lines.append(f"Session: {item['session_name']} ({session_status}, {feedback_status})")
                context_lines.append(f"Previous AI Answer: {item['original_answer']}")
                
                if item['expected_answer']:
                    context_lines.append(f"Expected Answer: {item['expected_answer']}")
                
                if item['accuracy_score']:
                    context_lines.append(f"Accuracy Score: {item['accuracy_score']:.2f}")
                
                # Add feedback entries
                for feedback in item['feedback_entries']:
                    priority = feedback['improvement_priority']
                    processed_status = "✅ PROCESSED" if feedback['is_processed'] else "⚠️  UNPROCESSED"
                    #context_lines.append(f"Feedback ({priority} priority, {processed_status}): {feedback['feedback_text']}")
                    context_lines.append(f"Feedback ({priority} priority): {feedback['feedback_text']}")

                    
                    if feedback['suggested_answer']:
                        context_lines.append(f"Suggested Answer: {feedback['suggested_answer']}")
                
                context_lines.append("")  # Empty line for separation
            
            # Add general guidance
            context_lines.append("\nKey Improvements to Apply:")
            context_lines.append("- Use ALL feedback patterns above to improve answer quality")
            context_lines.append("- Apply learnings from both approved AND non-approved sessions")
            context_lines.append("- Pay attention to high and critical priority feedback regardless of approval status")
            context_lines.append("- Maintain the established style while incorporating ALL improvements")
            context_lines.append("- Be more specific and accurate based on ALL feedback patterns")
            
            return "\n".join(context_lines)
            
        except Exception as e:
            self.context_logger.log_error('system_events', 'system', 'all_feedback_context_retrieval_failed', str(e))
            return ""
    
    def _convert_db_session_to_test_result(self, test_session) -> TestResult:
        """Convert database test session to TestResult format."""
        # Convert database questions to TestQuestionAnswer format
        test_questions_answers = []
        
        for db_question in test_session.test_questions:
            # Convert feedback entries
            feedback_history = []
            for feedback_entry in db_question.feedback_entries:
                feedback_history.append({
                    "feedback_text": feedback_entry.feedback_text,
                    "suggested_answer": feedback_entry.suggested_answer,
                    "improvement_priority": feedback_entry.improvement_priority,
                    "timestamp": feedback_entry.created_at.isoformat(),
                    "feedback_round": feedback_entry.feedback_round
                })
            
            test_question = TestQuestionAnswer(
                question_number=db_question.question_number,
                question=db_question.question,
                ai_answer=db_question.ai_answer,
                expected_answer=db_question.expected_answer,
                confidence=db_question.confidence,
                accuracy_score=db_question.accuracy_score,
                feedback_provided=db_question.feedback_provided,
                feedback_history=feedback_history,
                current_feedback_round=db_question.current_feedback_round
            )
            test_questions_answers.append(test_question)
        
        return TestResult(
            test_session_id=test_session.session_uuid,
            test_document_filename=test_session.test_document_filename,
            test_questions_answers=test_questions_answers,
            analysis_timestamp=test_session.created_at.isoformat(),
            total_questions=test_session.total_questions,
            overall_accuracy=test_session.overall_accuracy,
            processing_time=test_session.processing_time,
            validation_status=test_session.validation_status
        ) 