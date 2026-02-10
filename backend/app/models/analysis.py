from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


class QuestionAnswer(BaseModel):
    question_number: int
    question: str
    answer: str
    reference_answer: Optional[str] = Field(None, description="Reference answer from training data for comparison")
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    source_context: Optional[str] = None


class AnalysisRequest(BaseModel):
    document_id: str
    session_id: Optional[str] = None


class AnalysisResult(BaseModel):
    session_id: str
    document_filename: str
    questions_answers: List[QuestionAnswer]
    analysis_timestamp: str
    total_questions: int
    processing_time: Optional[float] = None


class AnswerCorrection(BaseModel):
    session_id: str
    question_number: int
    correction_prompt: str
    current_answer: str


class CorrectedAnswer(BaseModel):
    question_number: int
    original_answer: str
    corrected_answer: str
    correction_reason: str


class RegenerateAnswerRequest(BaseModel):
    session_id: str
    question_number: int
    additional_context: Optional[str] = None


class AnalysisStatus(BaseModel):
    session_id: str
    status: str = Field(..., description="Status of analysis process")
    message: str = Field(..., description="Status message")
    progress: int = Field(..., ge=0, le=100, description="Progress percentage")
    completed: bool = Field(default=False, description="Whether analysis is complete")
    results: Optional[AnalysisResult] = None


class ExportRequest(BaseModel):
    session_id: str
    format: str = Field(..., pattern="^(pdf|word|json)$")
    include_source_context: bool = True


# New models for testing and validation functionality
class TestAnalysisRequest(BaseModel):
    test_document_id: str
    expected_answers: Optional[List[Dict[str, Any]]] = Field(None, description="Expected answers for comparison")


class FeedbackEntry(BaseModel):
    feedback_text: str
    suggested_answer: Optional[str] = Field(None, description="User's suggested correct answer")
    improvement_priority: str = Field(default="medium", pattern="^(low|medium|high|critical)$")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    feedback_round: int = Field(default=1, description="Which round of feedback this is")


class TestQuestionAnswer(BaseModel):
    question_number: int
    question: str
    ai_answer: str
    expected_answer: Optional[str] = Field(None, description="Expected correct answer")
    confidence: Optional[float] = Field(None, ge=0.0, le=1.0)
    accuracy_score: Optional[float] = Field(None, ge=0.0, le=1.0, description="Comparison score with expected answer")
    feedback_provided: bool = Field(default=False, description="Whether user has provided feedback")
    feedback_history: List[FeedbackEntry] = Field(default_factory=list, description="History of all feedback provided")
    current_feedback_round: int = Field(default=0, description="Current feedback round number")
    
    @property
    def latest_feedback(self) -> Optional[FeedbackEntry]:
        """Get the most recent feedback entry."""
        return self.feedback_history[-1] if self.feedback_history else None


class TestResult(BaseModel):
    test_session_id: str
    test_document_filename: str
    test_questions_answers: List[TestQuestionAnswer]
    analysis_timestamp: str
    total_questions: int
    overall_accuracy: Optional[float] = Field(None, ge=0.0, le=1.0)
    processing_time: Optional[float] = None
    validation_status: str = Field(default="pending", description="pending, in_review, approved, needs_improvement")


class FeedbackRequest(BaseModel):
    test_session_id: str
    question_number: int
    feedback_text: str
    suggested_answer: Optional[str] = Field(None, description="User's suggested correct answer")
    improvement_priority: str = Field(default="medium", pattern="^(low|medium|high|critical)$")
    feedback_round: Optional[int] = Field(None, description="Feedback round number (auto-assigned if not provided)")


class FeedbackResponse(BaseModel):
    question_number: int
    original_answer: str
    improved_answer: str
    improvement_applied: bool
    feedback_reason: str
    feedback_uuid: Optional[str] = Field(None, description="UUID of the created feedback entry")


class TestValidationStatus(BaseModel):
    test_session_id: str
    status: str = Field(..., description="Status of test validation process")
    message: str = Field(..., description="Status message")
    progress: int = Field(..., ge=0, le=100, description="Progress percentage")
    completed: bool = Field(default=False, description="Whether test validation is complete")
    validation_approved: bool = Field(default=False, description="Whether user approved the test results")
    test_results: Optional[TestResult] = None
    feedback_applied: bool = Field(default=False, description="Whether feedback has been applied")


class ValidationApprovalRequest(BaseModel):
    test_session_id: str
    approved: bool
    feedback_notes: Optional[str] = Field(None, description="Additional notes from user")


class FeedbackUpdateRequest(BaseModel):
    feedback_uuid: str
    feedback_text: Optional[str] = Field(None, description="Updated feedback text")
    suggested_answer: Optional[str] = Field(None, description="Updated suggested answer")
    improvement_priority: Optional[str] = Field(None, pattern="^(low|medium|high|critical)$", description="Updated priority")


class FeedbackDeleteRequest(BaseModel):
    feedback_uuid: str


class FeedbackUpdateResponse(BaseModel):
    feedback_uuid: str
    updated: bool
    message: str
    updated_feedback: Optional[FeedbackEntry] = None


class FeedbackDeleteResponse(BaseModel):
    feedback_uuid: str
    deleted: bool
    message: str 