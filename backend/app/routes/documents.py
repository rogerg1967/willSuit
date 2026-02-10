from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Form
from typing import List, Optional, Dict, Any
from app.models.document import DocumentUploadResponse, TrainingStatus, DocumentType, TrainingDocuments
from app.models.analysis import (
    TestValidationStatus, TestResult, FeedbackRequest, FeedbackResponse, 
    ValidationApprovalRequest, FeedbackUpdateRequest, FeedbackDeleteRequest,
    FeedbackUpdateResponse, FeedbackDeleteResponse
)
from app.services.document_analyzer import DocumentAnalyzer
from app.services.pdf_encoder import PDFEncoder
from app.utils.file_manager import get_file_manager, FileManager
from app.dependencies import get_analyzer

router = APIRouter(prefix="/api/training", tags=["training"])


@router.post("/upload-document", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    document_type: DocumentType = Form(...),
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Upload a single training document (sample, reference, or template)."""
    try:
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed"
            )
        
        # Read file content
        file_content = await file.read()
        
        # Process the document
        pdf_encoder = PDFEncoder(analyzer.file_manager)
        processed_doc = await pdf_encoder.process_uploaded_document(
            file_content, file.filename, document_type
        )
        
        # Store in analyzer for later use
        stored = await analyzer.store_training_document(processed_doc)
        if not stored:
            raise HTTPException(
                status_code=500,
                detail="Failed to store training document"
            )
        
        document_id = f"{document_type.value}_{file.filename}"
        
        return DocumentUploadResponse(
            success=True,
            message=f"{document_type.value.title()} document uploaded successfully",
            document_id=document_id,
            filename=file.filename
        )
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/upload-documents", response_model=DocumentUploadResponse)
async def upload_all_training_documents(
    sample_file: UploadFile = File(...),
    reference_file: UploadFile = File(...),
    template_file: UploadFile = File(...),
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Upload all three training documents at once."""
    try:
        # Validate all files
        files = [
            (sample_file, DocumentType.SAMPLE),
            (reference_file, DocumentType.REFERENCE),
            (template_file, DocumentType.TEMPLATE)
        ]
        
        for file, doc_type in files:
            if not file.filename.lower().endswith('.pdf'):
                raise HTTPException(
                    status_code=400,
                    detail=f"{doc_type.value} file must be a PDF"
                )
        
        # Process all documents
        pdf_encoder = PDFEncoder(analyzer.file_manager)
        processed_docs = {}
        
        for file, doc_type in files:
            file_content = await file.read()
            processed_doc = await pdf_encoder.process_uploaded_document(
                file_content, file.filename, doc_type
            )
            processed_docs[doc_type.value] = processed_doc
        
        # Create training documents object
        training_docs = TrainingDocuments(
            sample_document=processed_docs["sample"],
            reference_document=processed_docs["reference"],
            template_document=processed_docs["template"]
        )
        
        # Process training
        training_status = await analyzer.process_training_documents(training_docs)
        
        if training_status.completed:
            return DocumentUploadResponse(
                success=True,
                message="All training documents uploaded and processed successfully",
                document_id="training_complete"
            )
        else:
            raise HTTPException(
                status_code=500,
                detail=f"Training failed: {training_status.message}"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.post("/process", response_model=TrainingStatus)
async def process_training(
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Process the uploaded training documents to train the AI."""
    try:
        # Process individually uploaded training documents
        status = await analyzer.process_individual_training_documents()
        return status
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")


@router.get("/status", response_model=TrainingStatus)
async def get_training_status(
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get the current training status."""
    try:
        status = analyzer.get_training_status()
        return status
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get status: {str(e)}")


@router.post("/initialize")
async def initialize_analyzer(
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Initialize the document analyzer service."""
    try:
        success = await analyzer.initialize()
        if success:
            return {"message": "Analyzer initialized successfully"}
        else:
            raise HTTPException(status_code=500, detail="Failed to initialize analyzer")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Initialization failed: {str(e)}")


@router.delete("/reset", response_model=dict)
async def reset_training(
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Reset all training data and clear context (soft delete)."""
    try:
        # Clear all training context and documents
        await analyzer.reset_training_context()
        
        return {
            "success": True,
            "message": "Training data and context have been reset successfully (soft delete)"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Reset failed: {str(e)}")


@router.delete("/hard-reset", response_model=dict)
async def hard_reset_training(
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Completely clear all training data from database and Anthropic (hard delete).
    
    This endpoint performs the following actions:
    1. Clear conversation_messages
    2. Clear chat_contexts
    3. Get files from file_metadata, delete them on anthropic, then clear all file_metadata
    4. Clear training_sessions
    """
    try:
        # Perform hard reset of all training data
        success = await analyzer.hard_reset_training()
        
        if success:
            return {
                "success": True,
                "message": "All training data has been completely cleared from database and Anthropic"
            }
        else:
            raise HTTPException(status_code=500, detail="Hard reset failed")
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Hard reset failed: {str(e)}")


@router.post("/force-training", response_model=TrainingStatus)
async def force_training(
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Force training process even if training context already exists."""
    try:
        # Check if we have all documents
        if not analyzer.has_all_training_documents():
            raise HTTPException(
                status_code=400,
                detail="Cannot force training: not all training documents are uploaded"
            )
        
        # Create training documents object
        training_docs = TrainingDocuments(
            sample_document=analyzer.individual_training_docs["sample"],
            reference_document=analyzer.individual_training_docs["reference"],
            template_document=analyzer.individual_training_docs["template"]
        )
        
        # Force training
        training_status = await analyzer.process_training_documents(training_docs)
        return training_status
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Force training failed: {str(e)}")


@router.get("/debug", response_model=dict)
async def debug_training_status(
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Debug endpoint to check training status and context."""
    try:
        # Get training status
        training_status = analyzer.get_training_status()
        
        # Get context information
        has_cached_context = analyzer.anthropic_service.cached_training_context is not None
        has_message_cache = analyzer.anthropic_service.training_messages_cache is not None
        has_all_docs = analyzer.has_all_training_documents()
        
        return {
            "training_status": training_status.dict(),
            "context_debug": {
                "has_cached_context": has_cached_context,
                "has_message_cache": has_message_cache,
                "has_all_documents": has_all_docs,
                "individual_docs": {
                    "sample": analyzer.individual_training_docs["sample"] is not None,
                    "reference": analyzer.individual_training_docs["reference"] is not None,
                    "template": analyzer.individual_training_docs["template"] is not None,
                }
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Debug failed: {str(e)}")


# Test validation endpoints
@router.post("/test-document", response_model=TestValidationStatus)
async def upload_test_document(
    file: UploadFile = File(...),
    expected_answers: Optional[str] = Form(None),
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Upload a test document for validation after training completion."""
    try:
        # Check if training is completed
        training_status = analyzer.get_training_status()
        if not training_status.completed:
            raise HTTPException(
                status_code=400,
                detail="Training must be completed before test validation"
            )
        
        # Validate file type
        if not file.filename.lower().endswith('.pdf'):
            raise HTTPException(
                status_code=400,
                detail="Only PDF files are allowed"
            )
        
        # Parse expected answers if provided
        expected_answers_data = None
        if expected_answers:
            try:
                import json
                expected_answers_data = json.loads(expected_answers)
            except json.JSONDecodeError:
                raise HTTPException(
                    status_code=400,
                    detail="Invalid expected answers format. Must be valid JSON."
                )
        
        # Read file content
        file_content = await file.read()
        
        # Process the test document
        pdf_encoder = PDFEncoder(analyzer.file_manager)
        processed_doc = await pdf_encoder.process_uploaded_document(
            file_content, file.filename, DocumentType.SAMPLE  # Use SAMPLE type for test docs
        )
        
        # Analyze test document
        validation_status = await analyzer.analyze_test_document(
            processed_doc, 
            expected_answers_data
        )
        
        return validation_status
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Test document analysis failed: {str(e)}")


@router.get("/test-status/{test_session_id}", response_model=TestValidationStatus)
async def get_test_validation_status(
    test_session_id: str,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get the current status of a test validation session."""
    try:
        status = analyzer.get_test_validation_status(test_session_id)
        if not status:
            raise HTTPException(
                status_code=404,
                detail="Test validation session not found"
            )
        return status
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get test status: {str(e)}")


@router.get("/test-results/{test_session_id}", response_model=TestResult)
async def get_test_results(
    test_session_id: str,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get detailed test results for a specific test session."""
    try:
        results = analyzer.get_test_results(test_session_id)
        if not results:
            raise HTTPException(
                status_code=404,
                detail="Test results not found"
            )
        return results
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get test results: {str(e)}")


@router.post("/provide-feedback", response_model=FeedbackResponse)
async def provide_feedback(
    feedback_request: FeedbackRequest,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Provide feedback on a test answer to improve AI responses."""
    try:
        feedback_response = await analyzer.provide_feedback(feedback_request)
        return feedback_response
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process feedback: {str(e)}")


@router.post("/approve-validation", response_model=TestValidationStatus)
async def approve_validation(
    approval_request: ValidationApprovalRequest,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Approve or reject the test validation results."""
    try:
        validation_status = await analyzer.approve_validation(approval_request)
        return validation_status
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process validation approval: {str(e)}")


@router.get("/validation-ready", response_model=Dict[str, bool])
async def check_validation_ready(
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Check if the system is ready for document analysis (validation approved)."""
    try:
        training_completed = analyzer.get_training_status().completed
        validation_approved = await analyzer.has_approved_validation()
        
        return {
            "training_completed": training_completed,
            "validation_approved": validation_approved,
            "ready_for_analysis": training_completed and validation_approved
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to check validation status: {str(e)}")


# Additional test validation session management endpoints

@router.get("/test-sessions", response_model=Dict[str, Any])
async def list_test_validation_sessions(
    limit: int = 50,
    offset: int = 0,
    status_filter: Optional[str] = None,
    validation_status_filter: Optional[str] = None,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get list of test validation sessions with filtering options."""
    try:
        # Get sessions from database
        sessions = await analyzer.database_service.get_test_validation_sessions(
            limit=limit,
            offset=offset,
            status_filter=status_filter,
            validation_status_filter=validation_status_filter
        )
        
        # Convert to response format
        session_list = []
        for session in sessions:
            session_info = {
                "session_id": session.session_uuid,
                "session_name": session.session_name,
                "test_document_filename": session.test_document_filename,
                "status": session.status,
                "validation_status": session.validation_status,
                "validation_approved": session.validation_approved,
                "total_questions": session.total_questions,
                "overall_accuracy": session.overall_accuracy,
                "processing_time": session.processing_time,
                "progress_percentage": session.progress_percentage,
                "feedback_applied": session.feedback_applied,
                "created_at": session.created_at.isoformat(),
                "completed_at": session.completed_at.isoformat() if session.completed_at else None,
                "approved_at": session.approved_at.isoformat() if session.approved_at else None,
                "approved_by": session.approved_by
            }
            session_list.append(session_info)
        
        return {
            "sessions": session_list,
            "total_sessions": len(session_list),
            "limit": limit,
            "offset": offset,
            "filters": {
                "status_filter": status_filter,
                "validation_status_filter": validation_status_filter
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get test sessions: {str(e)}")


@router.get("/test-statistics", response_model=Dict[str, Any])
async def get_test_validation_statistics(
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get statistics about test validation sessions."""
    try:
        # Get all sessions for statistics
        all_sessions = await analyzer.database_service.get_test_validation_sessions(limit=1000)
        approved_sessions = await analyzer.database_service.get_approved_test_validation_sessions()
        
        # Calculate statistics
        total_sessions = len(all_sessions)
        completed_sessions = len([s for s in all_sessions if s.status == "completed"])
        failed_sessions = len([s for s in all_sessions if s.status == "failed"])
        processing_sessions = len([s for s in all_sessions if s.status == "processing"])
        approved_count = len(approved_sessions)
        pending_review = len([s for s in all_sessions if s.validation_status == "pending"])
        needs_improvement = len([s for s in all_sessions if s.validation_status == "needs_improvement"])
        
        # Calculate average accuracy for completed sessions
        completed_with_accuracy = [s for s in all_sessions if s.overall_accuracy is not None]
        average_accuracy = None
        if completed_with_accuracy:
            average_accuracy = sum(s.overall_accuracy for s in completed_with_accuracy) / len(completed_with_accuracy)
        
        # Calculate average processing time
        sessions_with_time = [s for s in all_sessions if s.processing_time is not None]
        average_processing_time = None
        if sessions_with_time:
            average_processing_time = sum(s.processing_time for s in sessions_with_time) / len(sessions_with_time)
        
        return {
            "total_sessions": total_sessions,
            "session_status": {
                "completed": completed_sessions,
                "failed": failed_sessions,
                "processing": processing_sessions
            },
            "validation_status": {
                "approved": approved_count,
                "pending_review": pending_review,
                "needs_improvement": needs_improvement
            },
            "performance_metrics": {
                "average_accuracy": round(average_accuracy, 3) if average_accuracy else None,
                "average_processing_time": round(average_processing_time, 2) if average_processing_time else None
            },
            "approval_rate": round(approved_count / total_sessions * 100, 1) if total_sessions > 0 else 0,
            "completion_rate": round(completed_sessions / total_sessions * 100, 1) if total_sessions > 0 else 0
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get test statistics: {str(e)}")


@router.delete("/test-session/{test_session_id}", response_model=Dict[str, Any])
async def delete_test_validation_session(
    test_session_id: str,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Delete a test validation session and all related data."""
    try:
        # Check if session exists
        session = await analyzer.database_service.get_test_validation_session(test_session_id, include_questions=False)
        if not session:
            raise HTTPException(
                status_code=404,
                detail="Test validation session not found"
            )
        
        # Delete the session
        success = await analyzer.database_service.delete_test_validation_session(test_session_id)
        
        if success:
            return {
                "success": True,
                "message": f"Test validation session {test_session_id} deleted successfully",
                "deleted_session_id": test_session_id
            }
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to delete test validation session"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete session: {str(e)}")


@router.get("/test-session-details/{test_session_id}", response_model=Dict[str, Any])
async def get_test_session_details(
    test_session_id: str,
    include_feedback: bool = True,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get detailed information about a specific test validation session."""
    try:
        # Get session with full details
        session = await analyzer.database_service.get_test_validation_session(
            test_session_id, 
            include_questions=True
        )
        
        if not session:
            raise HTTPException(
                status_code=404,
                detail="Test validation session not found"
            )
        
        # Build detailed response
        session_details = {
            "session_info": {
                "session_id": session.session_uuid,
                "session_name": session.session_name,
                "test_document_filename": session.test_document_filename,
                "status": session.status,
                "validation_status": session.validation_status,
                "validation_approved": session.validation_approved,
                "total_questions": session.total_questions,
                "overall_accuracy": session.overall_accuracy,
                "processing_time": session.processing_time,
                "progress_percentage": session.progress_percentage,
                "feedback_applied": session.feedback_applied,
                "created_at": session.created_at.isoformat(),
                "started_at": session.started_at.isoformat() if session.started_at else None,
                "completed_at": session.completed_at.isoformat() if session.completed_at else None,
                "approved_at": session.approved_at.isoformat() if session.approved_at else None,
                "approved_by": session.approved_by,
                "approval_notes": session.approval_notes
            },
            "test_document": {
                "filename": session.test_document.original_filename if session.test_document else None,
                "file_size": session.test_document.file_size if session.test_document else None,
                "content_type": session.test_document.content_type if session.test_document else None
            },
            "questions_and_answers": [],
            "feedback_summary": {
                "total_feedback_entries": 0,
                "questions_with_feedback": 0,
                "feedback_by_priority": {"low": 0, "medium": 0, "high": 0, "critical": 0}
            }
        }
        
        # Add questions and answers
        total_feedback_entries = 0
        questions_with_feedback = 0
        feedback_by_priority = {"low": 0, "medium": 0, "high": 0, "critical": 0}
        
        for question in session.test_questions:
            question_data = {
                "question_number": question.question_number,
                "question": question.question,
                "ai_answer": question.ai_answer,
                "expected_answer": question.expected_answer,
                "confidence": question.confidence,
                "accuracy_score": question.accuracy_score,
                "feedback_provided": question.feedback_provided,
                "current_feedback_round": question.current_feedback_round
            }
            
            if include_feedback and question.feedback_entries:
                question_data["feedback_history"] = []
                questions_with_feedback += 1
                
                for feedback in question.feedback_entries:
                    total_feedback_entries += 1
                    feedback_by_priority[feedback.improvement_priority] += 1
                    
                    feedback_data = {
                        "feedback_uuid": feedback.feedback_uuid,
                        "feedback_text": feedback.feedback_text,
                        "suggested_answer": feedback.suggested_answer,
                        "improvement_priority": feedback.improvement_priority,
                        "feedback_round": feedback.feedback_round,
                        "provided_by": feedback.provided_by,
                        "created_at": feedback.created_at.isoformat(),
                        "is_processed": feedback.is_processed
                    }
                    question_data["feedback_history"].append(feedback_data)
            
            session_details["questions_and_answers"].append(question_data)
        
        # Update feedback summary
        session_details["feedback_summary"]["total_feedback_entries"] = total_feedback_entries
        session_details["feedback_summary"]["questions_with_feedback"] = questions_with_feedback
        session_details["feedback_summary"]["feedback_by_priority"] = feedback_by_priority
        
        return session_details
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get session details: {str(e)}")


@router.put("/feedback", response_model=FeedbackUpdateResponse)
async def update_feedback(
    update_request: FeedbackUpdateRequest,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Update an existing feedback entry."""
    try:
        # Check if feedback entry exists
        feedback_entry = await analyzer.database_service.get_feedback_entry(update_request.feedback_uuid)
        if not feedback_entry:
            raise HTTPException(
                status_code=404,
                detail="Feedback entry not found"
            )
        
        # Update the feedback entry
        updated_feedback = await analyzer.database_service.update_feedback_entry(
            feedback_uuid=update_request.feedback_uuid,
            feedback_text=update_request.feedback_text,
            suggested_answer=update_request.suggested_answer,
            improvement_priority=update_request.improvement_priority
        )
        
        if updated_feedback:
            # Convert to FeedbackEntry format for response
            from app.models.analysis import FeedbackEntry
            feedback_entry_response = FeedbackEntry(
                feedback_text=updated_feedback.feedback_text,
                suggested_answer=updated_feedback.suggested_answer,
                improvement_priority=updated_feedback.improvement_priority,
                timestamp=updated_feedback.created_at.isoformat(),
                feedback_round=updated_feedback.feedback_round
            )
            
            return FeedbackUpdateResponse(
                feedback_uuid=update_request.feedback_uuid,
                updated=True,
                message="Feedback updated successfully",
                updated_feedback=feedback_entry_response
            )
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to update feedback entry"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to update feedback: {str(e)}")


@router.delete("/feedback", response_model=FeedbackDeleteResponse)
async def delete_feedback(
    delete_request: FeedbackDeleteRequest,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Delete a feedback entry."""
    try:
        # Check if feedback entry exists
        feedback_entry = await analyzer.database_service.get_feedback_entry(delete_request.feedback_uuid)
        if not feedback_entry:
            raise HTTPException(
                status_code=404,
                detail="Feedback entry not found"
            )
        
        # Delete the feedback entry
        deleted = await analyzer.database_service.delete_feedback_entry(delete_request.feedback_uuid)
        
        if deleted:
            return FeedbackDeleteResponse(
                feedback_uuid=delete_request.feedback_uuid,
                deleted=True,
                message="Feedback deleted successfully"
            )
        else:
            raise HTTPException(
                status_code=500,
                detail="Failed to delete feedback entry"
            )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete feedback: {str(e)}")


@router.get("/feedback/{feedback_uuid}", response_model=Dict[str, Any])
async def get_feedback_details(
    feedback_uuid: str,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get detailed information about a specific feedback entry."""
    try:
        feedback_entry = await analyzer.database_service.get_feedback_entry(feedback_uuid)
        
        if not feedback_entry:
            raise HTTPException(
                status_code=404,
                detail="Feedback entry not found"
            )
        
        return {
            "feedback_uuid": feedback_entry.feedback_uuid,
            "feedback_text": feedback_entry.feedback_text,
            "suggested_answer": feedback_entry.suggested_answer,
            "improvement_priority": feedback_entry.improvement_priority,
            "feedback_round": feedback_entry.feedback_round,
            "provided_by": feedback_entry.provided_by,
            "is_processed": feedback_entry.is_processed,
            "processing_notes": feedback_entry.processing_notes,
            "created_at": feedback_entry.created_at.isoformat(),
            "processed_at": feedback_entry.processed_at.isoformat() if feedback_entry.processed_at else None,
            "feedback_metadata": feedback_entry.feedback_metadata
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get feedback details: {str(e)}")


@router.get("/question-feedback-history", response_model=Dict[str, Any])
async def get_question_feedback_history(
    question: str,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get all feedback history for questions with similar text across all sessions."""
    try:
        if not question or not question.strip():
            raise HTTPException(
                status_code=400,
                detail="Question text is required"
            )
        
        # Get all feedback for questions with similar text
        feedback_history = await analyzer.database_service.get_all_feedback_for_question(question.strip())
        
        return {
            "question": question,
            "total_feedback_entries": len(feedback_history),
            "feedback_history": feedback_history,
            "sessions_with_feedback": len(set(fb["session_info"]["session_uuid"] for fb in feedback_history))
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get question feedback history: {str(e)}")


@router.get("/test-prompt", response_model=Dict[str, Any])
async def get_test_prompt(
    filename: Optional[str] = None,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get the complete prompt that would be sent to the LLM for validation testing."""
    try:
        # Check if training is completed
        if not analyzer.anthropic_service.training_context or not analyzer.anthropic_service.training_messages:
            raise HTTPException(
                status_code=400,
                detail="Training context not available. Please complete training first."
            )
        
        # Get approved feedback context
        feedback_context = await analyzer.get_all_feedback_context()
        
        # Build the analysis prompt (same as used in analyze_document_with_training)
        test_filename = filename or "test-document.pdf"
        analysis_prompt = f"""
                {analyzer.anthropic_service.training_context}

                {feedback_context}

                Now, please analyze the following new document ({test_filename}) and answer all the questions from the template document. 
                
                Use the same style and format as demonstrated in the reference Q&A document.
                Apply the learned patterns from the feedback above to generate better answers.

                Return your response as a JSON object with the following structure:
                {{
                    "questions_answers": [
                        {{
                            "question_number": 1,
                            "question": "Question text here",
                            "answer": "Your detailed answer here",
                            "confidence": 0.95,
                            "source_context": "Relevant excerpt from the document"
                        }}
                    ]
                }}

                Make sure to include all questions from the template document and provide thorough, well-researched answers.
                """
        
        # Get training messages info (without actual file content for security)
        training_messages_info = []
        for i, msg in enumerate(analyzer.anthropic_service.training_messages):
            training_messages_info.append({
                "message_index": i + 1,
                "role": msg.get("role", "user"),
                "has_content": bool(msg.get("content")),
                "content_blocks": len(msg.get("content", [])) if isinstance(msg.get("content"), list) else 1,
                "message_type": "training_document"
            })
        
        return {
            "training_context": analyzer.anthropic_service.training_context,
            "feedback_context": feedback_context,
            "analysis_prompt": analysis_prompt.strip(),
            "training_messages_info": training_messages_info,
            "total_messages": len(analyzer.anthropic_service.training_messages) + 1,  # +1 for the analysis prompt
            "has_feedback_context": bool(feedback_context.strip()),
            "test_filename": test_filename,
            "prompt_components": {
                "training_context_length": len(analyzer.anthropic_service.training_context) if analyzer.anthropic_service.training_context else 0,
                "feedback_context_length": len(feedback_context),
                "analysis_prompt_length": len(analysis_prompt.strip()),
                "total_prompt_length": len(analyzer.anthropic_service.training_context or "") + len(feedback_context) + len(analysis_prompt.strip())
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get test prompt: {str(e)}") 