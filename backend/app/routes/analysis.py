from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from typing import Optional, Dict, Any
from app.models.analysis import (
    AnalysisResult, AnalysisStatus, AnswerCorrection, CorrectedAnswer,
    RegenerateAnswerRequest, ExportRequest
)
from app.models.document import DocumentType
from app.services.document_analyzer import DocumentAnalyzer
from app.services.pdf_encoder import PDFEncoder
from app.utils.file_manager import get_file_manager
from app.dependencies import get_analyzer

router = APIRouter(prefix="/api/analysis", tags=["analysis"])


@router.post("/upload-document", response_model=AnalysisStatus)
async def upload_document_for_analysis(
    file: UploadFile = File(...),
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Upload a document for analysis."""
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
            file_content, file.filename, DocumentType.ANALYSIS
        )
        
        # Analyze the document
        analysis_status = await analyzer.analyze_document(processed_doc)
        
        return analysis_status
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@router.post("/process", response_model=AnalysisStatus)
async def process_document_analysis(
    file: UploadFile = File(...),
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Process document analysis (alternative endpoint)."""
    return await upload_document_for_analysis(file, analyzer)


@router.get("/results/{session_id}", response_model=AnalysisResult)
async def get_analysis_results(
    session_id: str,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get analysis results for a specific session."""
    try:
        results = await analyzer.get_analysis_results(session_id)
        if results is None:
            raise HTTPException(
                status_code=404,
                detail="Analysis results not found for this session"
            )
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get results: {str(e)}")


@router.get("/status/{session_id}", response_model=AnalysisStatus)
async def get_analysis_status(
    session_id: str,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get analysis status for a specific session."""
    try:
        status = analyzer.get_analysis_status(session_id)
        if status is None:
            raise HTTPException(
                status_code=404,
                detail="Analysis session not found"
            )
        return status
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get status: {str(e)}")


@router.put("/correct-answer", response_model=CorrectedAnswer)
async def correct_answer(
    correction: AnswerCorrection,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Correct an answer based on user feedback."""
    try:
        corrected_answer = await analyzer.correct_answer(correction)
        if corrected_answer is None:
            raise HTTPException(
                status_code=400,
                detail="Failed to correct answer. Please check session ID and question number."
            )
        return corrected_answer
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to correct answer: {str(e)}")


@router.post("/regenerate-answer", response_model=Dict[str, str])
async def regenerate_answer(
    request: RegenerateAnswerRequest,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Regenerate an answer for a specific question."""
    try:
        new_answer = await analyzer.regenerate_answer(request)
        if new_answer is None:
            raise HTTPException(
                status_code=400,
                detail="Failed to regenerate answer. Please check session ID and question number."
            )
        return {
            "question_number": str(request.question_number),
            "new_answer": new_answer,
            "session_id": request.session_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to regenerate answer: {str(e)}")


@router.post("/export", response_model=Dict[str, Any])
async def export_results(
    export_request: ExportRequest,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Export analysis results in the specified format."""
    try:
        exported_data = await analyzer.export_results(
            export_request.session_id,
            export_request.format,
            export_request.include_source_context
        )
        
        if exported_data is None:
            raise HTTPException(
                status_code=404,
                detail="Analysis results not found for this session"
            )
        
        return {
            "success": True,
            "format": export_request.format,
            "data": exported_data
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to export results: {str(e)}")


@router.get("/sessions", response_model=Dict[str, Any])
async def get_active_sessions(
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Get list of active analysis sessions."""
    try:
        sessions = []
        for session_id, session_data in analyzer.analysis_sessions.items():
            session_info = {
                "session_id": session_id,
                "document_filename": session_data["document"].filename,
                "start_time": session_data["start_time"].isoformat(),
                "status": session_data["status"]
            }
            sessions.append(session_info)
        
        return {
            "active_sessions": sessions,
            "total_sessions": len(sessions)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get sessions: {str(e)}")


@router.delete("/session/{session_id}")
async def delete_analysis_session(
    session_id: str,
    analyzer: DocumentAnalyzer = Depends(get_analyzer)
):
    """Delete an analysis session and its results."""
    try:
        # Remove from sessions
        if session_id in analyzer.analysis_sessions:
            del analyzer.analysis_sessions[session_id]
        
        # Remove from results
        if session_id in analyzer.analysis_results:
            del analyzer.analysis_results[session_id]
        
        return {"message": f"Session {session_id} deleted successfully"}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete session: {str(e)}") 