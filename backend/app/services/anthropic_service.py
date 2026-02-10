import asyncio
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from anthropic import Anthropic
from anthropic.types import Message

from app.config.settings import get_settings
from app.models.document import TrainingDocuments, UploadedDocument
from app.models.analysis import QuestionAnswer, AnalysisResult
from app.services.pdf_encoder import PDFEncoder
from app.services.database_service import get_database_service
from app.utils.context_logger import get_context_logger

settings = get_settings()


class AnthropicService:
    """Service for integrating with Anthropic Claude API with PDF support and Files API."""
    
    def __init__(self, pdf_encoder: PDFEncoder):
        self.context_logger = get_context_logger()
        self.database_service = get_database_service()
        self.context_logger.log_system_event('anthropic_service_init', {
            'anthropic_model': settings.anthropic_model,
            'max_tokens': settings.max_tokens,
            'temperature': settings.temperature
        })
        
        self.client = Anthropic(
            api_key=settings.anthropic_api_key,
            default_headers={
                "anthropic-version": "2023-06-01",
                "anthropic-beta": "files-api-2025-04-14"
            }
        )
        self.pdf_encoder = pdf_encoder
        self.training_context: Optional[str] = None
        self.training_messages: List[Dict[str, Any]] = []
        self.reference_answers: Dict[int, str] = {}  # Store reference answers by question number
        
        # Cache attributes for compatibility
        self.cached_training_context: Optional[str] = None
        self.training_messages_cache: Optional[List[Dict[str, Any]]] = None
        
        self.context_logger.log_system_event('anthropic_service_initialized', {
            'success': True
        })
    
    async def save_chat_context(self, session_id: str, context_type: str, 
                               messages: List[Dict[str, Any]], 
                               response: Optional[Message] = None,
                               file_metadata_id: Optional[int] = None,
                               training_session_id: Optional[int] = None) -> None:
        """Save chat context and messages to the database."""
        try:
            # Create or get existing chat context
            chat_context = await self.database_service.get_chat_context_by_session(session_id)
            
            if not chat_context:
                chat_context = await self.database_service.create_chat_context(
                    session_id=session_id,
                    context_type=context_type,
                    file_metadata_id=file_metadata_id,
                    training_session_id=training_session_id,
                    context_data={
                        'total_messages': len(messages),
                        'context_type': context_type,
                        'timestamp': datetime.now().isoformat()
                    }
                )
            
            # Get current message count for sequencing
            existing_messages = await self.database_service.get_conversation_messages(chat_context.id)
            sequence_start = len(existing_messages)
            
            # Save all messages
            for i, message in enumerate(messages):
                content = ""
                if isinstance(message.get('content'), list):
                    # Handle structured content
                    content = json.dumps(message['content'])
                else:
                    content = str(message.get('content', ''))
                
                await self.database_service.add_conversation_message(
                    chat_context_id=chat_context.id,
                    role=message.get('role', 'user'),
                    content=content,
                    sequence_number=sequence_start + i,
                    content_type="structured" if isinstance(message.get('content'), list) else "text",
                    message_type=context_type,
                    model_used=settings.anthropic_model if message.get('role') == 'user' else None
                )
            
            # Save response if provided
            if response:
                response_content = ""
                if response.content:
                    response_content = response.content[0].text if response.content else ""
                
                token_usage = response.usage.dict() if response.usage else {}
                
                await self.database_service.add_conversation_message(
                    chat_context_id=chat_context.id,
                    role="assistant",
                    content=response_content,
                    sequence_number=sequence_start + len(messages),
                    content_type="text",
                    message_type=context_type,
                    anthropic_message_id=response.id if hasattr(response, 'id') else None,
                    model_used=response.model if hasattr(response, 'model') else settings.anthropic_model,
                    token_usage=token_usage
                )
                
                # Log API usage
                if response.usage:
                    await self.database_service.log_api_usage(
                        session_id=session_id,
                        operation_type=context_type,
                        input_tokens=response.usage.input_tokens,
                        output_tokens=response.usage.output_tokens,
                        cache_creation_input_tokens=getattr(response.usage, 'cache_creation_input_tokens', 0),
                        cache_read_input_tokens=getattr(response.usage, 'cache_read_input_tokens', 0),
                        model_used=response.model if hasattr(response, 'model') else settings.anthropic_model
                    )
            
        except Exception as e:
            self.context_logger.log_error('system_events', session_id, 'chat_context_save_failed', str(e))
    
    async def initialize_client(self) -> bool:
        """Initialize and test Anthropic client connection."""
        try:
            self.context_logger.log_system_event('anthropic_client_test_start', {})
            
            # Test connection with a simple request
            response = await self._make_simple_request("Hello")
            is_connected = response is not None
            
            self.context_logger.log_system_event('anthropic_client_test_result', {
                'connected': is_connected
            })
            
            return is_connected
        except Exception as e:
            self.context_logger.log_error('anthropic_api', 'system', 'client_init_failed', str(e))
            return False

    async def _make_simple_request(self, text: str) -> Optional[str]:
        """Make a simple request to test the connection."""
        try:
            session_id = 'connection_test'
            
            messages = [{
                "role": "user",
                "content": [{"type": "text", "text": text}]
            }]
            
            self.context_logger.log_anthropic_request(
                session_id, 'connection_test', messages, 
                settings.anthropic_model, 200, settings.temperature
            )
            
            message = self.client.messages.create(
                model=settings.anthropic_model,
                max_tokens=200,
                temperature=settings.temperature,
                messages=messages
            )
            
            response_data = {
                'model': message.model,
                'usage': message.usage.dict() if message.usage else {},
                'content': [content.dict() if hasattr(content, 'dict') else str(content) for content in message.content] if message.content else []
            }
            
            self.context_logger.log_anthropic_response(session_id, 'connection_test', response_data)
            
            response_text = message.content[0].text if message.content else None
            return response_text
            
        except Exception as e:
            self.context_logger.log_error('anthropic_api', 'connection_test', 'simple_request_failed', str(e))
            return None
    
    async def send_pdf_documents(self, documents: List[UploadedDocument], system_prompt: str) -> Optional[Message]:
        """Send PDF documents directly to Claude using Files API."""
        try:
            session_id = f"pdf_docs_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            self.context_logger.log_system_event('pdf_documents_send_start', {
                'session_id': session_id,
                'document_count': len(documents),
                'system_prompt_length': len(system_prompt)
            })
            
            # Validate PDF requirements first
            is_valid, validation_message = self.validate_pdf_requirements(documents)
            if not is_valid:
                self.context_logger.log_error('anthropic_api', session_id, 'pdf_validation_failed', validation_message)
                return None
            
            # Prepare messages with PDF documents using file_id
            messages = []
            for i, doc in enumerate(documents):
                self.context_logger.log_system_event('pdf_document_prepare', {
                    'session_id': session_id,
                    'document_index': i,
                    'filename': doc.filename,
                    'file_size': doc.file_size,
                    'file_id': doc.file_id
                })
                
                # Use Files API approach
                message = self.pdf_encoder.prepare_anthropic_message_with_file_id(
                    doc.file_id,
                    f"This is a {doc.document_type.value} document: {doc.filename}"
                )
                messages.append(message)
            
            # Add the main prompt as a separate message
            messages.append({
                "role": "user",
                "content": [{
                    "type": "text",
                    "text": system_prompt
                }]
            })
            
            self.context_logger.log_anthropic_request(
                session_id, 'pdf_documents_analysis', messages,
                settings.anthropic_model, settings.max_tokens, settings.temperature
            )
            
            response = self.client.messages.create(
                model=settings.anthropic_model,
                max_tokens=settings.max_tokens,
                temperature=settings.temperature,
                messages=messages
            )
            
            response_data = {
                'model': response.model,
                'usage': response.usage.dict() if response.usage else {},
                'content': [content.dict() if hasattr(content, 'dict') else str(content) for content in response.content] if response.content else []
            }
            
            self.context_logger.log_anthropic_response(session_id, 'pdf_documents_analysis', response_data)
            
            if response.usage:
                self.context_logger.log_api_usage_stats(session_id, 'pdf_documents_analysis', response.usage.dict())
            
            return response
        except Exception as e:
            self.context_logger.log_error('anthropic_api', session_id, 'pdf_documents_send_failed', str(e))
            return None
    
    async def create_training_context(self, training_docs: TrainingDocuments) -> bool:
        """Create training context for training documents using Files API."""
        try:
            session_id = f"training_context_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            training_docs_info = {
                'sample': {'filename': training_docs.sample_document.filename},
                'reference': {'filename': training_docs.reference_document.filename},
                'template': {'filename': training_docs.template_document.filename}
            }
            
            self.context_logger.log_system_event('training_context_creation_start', {
                'session_id': session_id,
                'training_documents': training_docs_info
            })
            
            # Extract reference answers from the reference Q&A document
            await self._extract_reference_answers(training_docs.reference_document)
            
            # Prepare training context messages
            training_context = self._build_training_context(training_docs)
            
            # Prepare training messages using Files API
            self.training_messages = []
            
            # Sample document
            sample_msg = self.pdf_encoder.prepare_anthropic_message_with_file_id(
                training_docs.sample_document.file_id,
                "This is a sample document for analysis style reference."
            )
            self.training_messages.append(sample_msg)
            
            # Reference document
            reference_msg = self.pdf_encoder.prepare_anthropic_message_with_file_id(
                training_docs.reference_document.file_id,
                "This document contains reference questions and answers that show the desired answering style."
            )
            self.training_messages.append(reference_msg)
            
            # Template document
            template_msg = self.pdf_encoder.prepare_anthropic_message_with_file_id(
                training_docs.template_document.file_id,
                "This document contains the template questions that should be answered for any new document."
            )
            self.training_messages.append(template_msg)
            
            self.training_context = training_context
            
            self.context_logger.log_training_context_creation(
                training_docs_info, len(training_context)
            )
            
            return True
        except Exception as e:
            self.context_logger.log_error('training_context', session_id, 'training_context_creation_failed', str(e))
            return False

    async def _extract_reference_answers(self, reference_document: UploadedDocument):
        """Extract reference answers from the Q&A document."""
        try:
            session_id = f"ref_extract_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            self.context_logger.log_system_event('reference_extraction_start', {
                'session_id': session_id,
                'document': reference_document.filename
            })
            
            extraction_prompt = """
            Please extract all question-answer pairs from this reference document.
            Return them as a JSON object with the following structure:
            {
                "questions_answers": [
                    {
                        "question_number": 1,
                        "question": "Question text",
                        "answer": "Answer text"
                    }
                ]
            }
            Only return the JSON, no additional text.
            """
            
            message = self.pdf_encoder.prepare_anthropic_message_with_file_id(
                reference_document.file_id,
                extraction_prompt
            )
            
            self.context_logger.log_anthropic_request(
                session_id, 'reference_extraction', [message],
                settings.anthropic_model, 4000, settings.temperature
            )
            
            response = self.client.messages.create(
                model=settings.anthropic_model,
                max_tokens=4000,
                temperature=settings.temperature,
                messages=[message]
            )
            
            response_data = {
                'model': response.model,
                'usage': response.usage.dict() if response.usage else {},
                'content': [content.dict() if hasattr(content, 'dict') else str(content) for content in response.content] if response.content else []
            }
            
            self.context_logger.log_anthropic_response(session_id, 'reference_extraction', response_data)
            
            # Save chat context to database
            await self.save_chat_context(
                session_id=session_id,
                context_type='reference_extraction',
                messages=[message],
                response=response
            )
            
            if response and response.content:
                response_text = response.content[0].text
                
                # Try to extract JSON from the response
                try:
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1
                    if json_start != -1 and json_end != 0:
                        json_str = response_text[json_start:json_end]
                        parsed_data = json.loads(json_str)
                        
                        # Store reference answers
                        if 'questions_answers' in parsed_data:
                            for qa in parsed_data['questions_answers']:
                                question_num = qa.get('question_number')
                                answer = qa.get('answer')
                                if question_num and answer:
                                    self.reference_answers[question_num] = answer
                        
                        self.context_logger.log_system_event('reference_extraction_success', {
                            'session_id': session_id,
                            'extracted_answers': len(self.reference_answers)
                        })
                        
                except json.JSONDecodeError as e:
                    self.context_logger.log_error('training_context', session_id, 'json_parse_failed', str(e), {
                        'response_preview': response_text[:500]
                    })
            else:
                self.context_logger.log_error('training_context', session_id, 'no_response_content', 'No response received for reference extraction')
                
        except Exception as e:
            self.context_logger.log_error('training_context', session_id, 'reference_extraction_failed', str(e))

    def _build_training_context(self, training_docs: TrainingDocuments) -> str:
        """Build training context from uploaded documents."""
        return f"""
        You are an AI assistant specialized in document analysis. You have been provided with three reference documents:

        1. SAMPLE DOCUMENT ({training_docs.sample_document.filename}): 
           This is an example document that shows the type of content you'll be analyzing.

        2. REFERENCE Q&A DOCUMENT ({training_docs.reference_document.filename}): 
           This document contains questions and answers that demonstrate the desired answering style, format, and level of detail.

        3. TEMPLATE QUESTIONS ({training_docs.template_document.filename}): 
           This document contains the specific questions that should be answered for any new document.

        Your task is to analyze new documents using the same style and approach demonstrated in the reference Q&A document, answering the questions from the template document.

        Key requirements:
        - Match the answering style from the reference document
        - Be comprehensive but concise
        - Provide specific details and examples when available
        - Maintain consistent formatting
        - Answer all template questions thoroughly
        """
    
    async def train_answering_style(self, training_docs: TrainingDocuments) -> bool:
        """Train the AI with the provided documents to learn answering style."""
        try:
            session_id = f"training_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            with self.context_logger.session_context(session_id, 'training_process'):
                # Create training context first
                context_created = await self.create_training_context(training_docs)
                if not context_created:
                    self.context_logger.log_error('training_context', session_id, 'context_creation_failed', 'Failed to create training context')
                    return False
                
                # Test the training with a sample query
                test_prompt = """
                Based on the reference documents provided, please confirm you understand the task:
                1. Analyze documents in the style shown in the reference Q&A
                2. Answer questions from the template document
                3. Maintain consistency with the reference answering style
                
                Please respond with 'Training completed' if you understand the requirements.
                """
                
                # Use training messages
                messages = self.training_messages.copy()
                messages.append({
                    "role": "user",
                    "content": [{
                        "type": "text",
                        "text": test_prompt
                    }]
                })
                
                self.context_logger.log_anthropic_request(
                    session_id, 'training_test', messages,
                    settings.anthropic_model, 200, settings.temperature
                )
                
                response = self.client.messages.create(
                    model=settings.anthropic_model,
                    max_tokens=200,
                    temperature=settings.temperature,
                    messages=messages
                )
                
                response_data = {
                    'model': response.model,
                    'usage': response.usage.dict() if response.usage else {},
                    'content': [content.dict() if hasattr(content, 'dict') else str(content) for content in response.content] if response.content else []
                }
                
                self.context_logger.log_anthropic_response(session_id, 'training_test', response_data)
                
                # Save chat context to database
                await self.save_chat_context(
                    session_id=session_id,
                    context_type='training_test',
                    messages=messages,
                    response=response
                )
                
                if response and response.content:
                    response_text = response.content[0].text
                    is_training_complete = "training completed" in response_text.lower()
                    
                    self.context_logger.log_system_event('training_completion_check', {
                        'session_id': session_id,
                        'training_complete': is_training_complete,
                        'response_text': response_text
                    })
                    
                    return is_training_complete
                
                self.context_logger.log_error('training_context', session_id, 'no_response_content', 'No response content received')
                return False
        except Exception as e:
            self.context_logger.log_error('training_context', session_id, 'training_failed', str(e))
            return False
    
    async def analyze_document_with_training(self, document: UploadedDocument, session_id: str, feedback_context: str = "") -> Optional[AnalysisResult]:
        """Analyze a document using the trained context and approved feedback."""
        if not self.training_context or not self.training_messages:
            self.context_logger.log_error('document_analysis', session_id, 'training_context_not_available', 'Training context not available. Please complete training first.')
            raise ValueError("Training context not available. Please complete training first.")
        
        try:
            with self.context_logger.session_context(session_id, 'document_analysis'):
                self.context_logger.log_document_analysis_start(session_id, document.filename, document.file_size)
                start_time = datetime.now()
                
                # Log feedback context usage
                if feedback_context:
                    self.context_logger.log_system_event('feedback_context_applied', {
                        'session_id': session_id,
                        'feedback_context_length': len(feedback_context),
                        'document_filename': document.filename
                    })
                
                # Prepare analysis prompt with feedback context
                analysis_prompt = f"""
                {self.training_context}

                {feedback_context}

                Now, please analyze the following new document ({document.filename}) and answer all the questions from the template document. 
                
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
                
                # Prepare messages with training context + new document
                messages = self.training_messages.copy()
                document_message = self.pdf_encoder.prepare_anthropic_message_with_file_id(
                    document.file_id,
                    analysis_prompt
                )
                messages.append(document_message)
                
                self.context_logger.log_anthropic_request(
                    session_id, 'document_analysis', messages,
                    settings.anthropic_model, settings.max_tokens, settings.temperature
                )
                
                response = self.client.messages.create(
                    model=settings.anthropic_model,
                    max_tokens=settings.max_tokens,
                    temperature=settings.temperature,
                    messages=messages
                )
                
                response_data = {
                    'model': response.model,
                    'usage': response.usage.dict() if response.usage else {},
                    'content': [content.dict() if hasattr(content, 'dict') else str(content) for content in response.content] if response.content else []
                }
                
                self.context_logger.log_anthropic_response(session_id, 'document_analysis', response_data)
                
                # Save chat context to database
                await self.save_chat_context(
                    session_id=session_id,
                    context_type='document_analysis',
                    messages=messages,
                    response=response
                )
                
                if response.usage:
                    self.context_logger.log_api_usage_stats(session_id, 'document_analysis', response.usage.dict())
                
                if not response or not response.content:
                    self.context_logger.log_error('document_analysis', session_id, 'no_response_content', 'No response content received')
                    return None
                
                response_text = response.content[0].text
                
                # Parse JSON response
                try:
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1
                    if json_start != -1 and json_end != 0:
                        json_str = response_text[json_start:json_end]
                        parsed_data = json.loads(json_str)
                        questions_answers = parsed_data.get('questions_answers', [])
                    else:
                        questions_answers = []
                except json.JSONDecodeError:
                    questions_answers = []
                
                # Create QuestionAnswer objects
                qa_objects = []
                for qa_data in questions_answers:
                    qa_obj = QuestionAnswer(
                        question_number=qa_data.get('question_number', 0),
                        question=qa_data.get('question', ''),
                        answer=qa_data.get('answer', ''),
                        confidence=qa_data.get('confidence', 0.0),
                        source_context=qa_data.get('source_context', '')
                    )
                    qa_objects.append(qa_obj)
                
                end_time = datetime.now()
                processing_time = (end_time - start_time).total_seconds()
                
                result = AnalysisResult(
                    session_id=session_id,
                    document_filename=document.filename,
                    questions_answers=qa_objects,
                    analysis_timestamp=end_time.isoformat(),
                    total_questions=len(qa_objects),
                    processing_time=processing_time
                )
                
                result_data = {
                    'total_questions': len(qa_objects),
                    'success': True
                }
                
                self.context_logger.log_document_analysis_complete(session_id, result_data, processing_time)
                
                return result
                
        except Exception as e:
            self.context_logger.log_error('document_analysis', session_id, 'analysis_failed', str(e))
            return None
    
    def validate_pdf_requirements(self, documents: List[UploadedDocument]) -> tuple[bool, str]:
        """Validate PDF documents against Anthropic requirements."""
        print(f"🔍 [DEBUG] Validating {len(documents)} PDF documents...")
        
        MAX_REQUEST_SIZE = 32 * 1024 * 1024  # 32MB
        MAX_PAGES = 100
        
        total_size = 0
        total_pages = 0
        
        for doc in documents:
            total_size += doc.file_size
            # Estimate pages based on file size (rough estimate: 100KB per page)
            estimated_pages = doc.file_size // (100 * 1024) or 1
            total_pages += estimated_pages
            print(f"📄 [DEBUG] Document {doc.filename}: {doc.file_size} bytes, ~{estimated_pages} pages")
        
        print(f"📊 [DEBUG] Total size: {total_size / (1024*1024):.1f}MB, Total pages: ~{total_pages}")
        
        if total_size > MAX_REQUEST_SIZE:
            error_msg = f"Total request size ({total_size / (1024*1024):.1f}MB) exceeds maximum allowed ({MAX_REQUEST_SIZE / (1024*1024)}MB)"
            print(f"❌ [DEBUG] {error_msg}")
            return False, error_msg
        
        if total_pages > MAX_PAGES:
            error_msg = f"Estimated total pages ({total_pages}) exceeds maximum allowed ({MAX_PAGES})"
            print(f"❌ [DEBUG] {error_msg}")
            return False, error_msg
        
        success_msg = "PDF requirements validated successfully"
        print(f"✅ [DEBUG] {success_msg}")
        return True, success_msg

    async def correct_answer(self, session_id: str, question_number: int, 
                           correction_prompt: str, current_answer: str, 
                           document: UploadedDocument) -> Optional[str]:
        """Generate a corrected answer based on user feedback."""
        try:
            correction_session_id = f"{session_id}_correction_{question_number}"
            
            with self.context_logger.session_context(correction_session_id, 'answer_correction'):
                correction_request = f"""
                Please revise the following answer based on the correction guidance provided:

                Original Answer: {current_answer}
                
                Correction Guidance: {correction_prompt}
                
                Please provide an improved answer that addresses the correction guidance while maintaining the established style and format.
                """
                
                messages = self.training_messages.copy()
                correction_message = self.pdf_encoder.prepare_anthropic_message_with_file_id(
                    document.file_id,
                    correction_request
                )
                messages.append(correction_message)
                
                self.context_logger.log_anthropic_request(
                    correction_session_id, 'answer_correction', messages,
                    settings.anthropic_model, 1000, settings.temperature
                )
                
                response = self.client.messages.create(
                    model=settings.anthropic_model,
                    max_tokens=1000,
                    temperature=settings.temperature,
                    messages=messages
                )
                
                response_data = {
                    'model': response.model,
                    'usage': response.usage.dict() if response.usage else {},
                    'content': [content.dict() if hasattr(content, 'dict') else str(content) for content in response.content] if response.content else []
                }
                
                self.context_logger.log_anthropic_response(correction_session_id, 'answer_correction', response_data)
                
                if response.usage:
                    self.context_logger.log_api_usage_stats(correction_session_id, 'answer_correction', response.usage.dict())
                
                if response and response.content:
                    corrected_answer = response.content[0].text
                    
                    self.context_logger.log_answer_correction(
                        session_id, question_number, correction_prompt,
                        current_answer, corrected_answer
                    )
                    
                    return corrected_answer
                
                self.context_logger.log_error('answer_corrections', correction_session_id, 'no_response_content', 'No response content received for correction')
                return None
                
        except Exception as e:
            self.context_logger.log_error('answer_corrections', session_id, 'correction_failed', str(e))
            return None
    
    async def regenerate_answer(self, session_id: str, question_number: int, question: str, 
                              document: UploadedDocument, additional_context: Optional[str] = None) -> Optional[str]:
        """Regenerate an answer for a specific question."""
        
        try:
            regeneration_session_id = f"{session_id}_regenerate_{question_number}"
            
            with self.context_logger.session_context(regeneration_session_id, 'answer_regeneration'):
                regenerate_prompt = f"""
                Please provide a new answer for the following question:
                
                Question: {question}
                
                {f"Additional Context: {additional_context}" if additional_context else ""}
                
                Please provide a comprehensive answer using the established style and format.
                """
                
                messages = self.training_messages.copy()
                regenerate_message = self.pdf_encoder.prepare_anthropic_message_with_file_id(
                    document.file_id,
                    regenerate_prompt
                )
                messages.append(regenerate_message)
                
                self.context_logger.log_anthropic_request(
                    regeneration_session_id, 'answer_regeneration', messages,
                    settings.anthropic_model, 1000, settings.temperature
                )
                
                response = self.client.messages.create(
                    model=settings.anthropic_model,
                    max_tokens=1000,
                    temperature=settings.temperature,
                    messages=messages
                )
                
                response_data = {
                    'model': response.model,
                    'usage': response.usage.dict() if response.usage else {},
                    'content': [content.dict() if hasattr(content, 'dict') else str(content) for content in response.content] if response.content else []
                }
                
                self.context_logger.log_anthropic_response(regeneration_session_id, 'answer_regeneration', response_data)
                
                if response.usage:
                    self.context_logger.log_api_usage_stats(regeneration_session_id, 'answer_regeneration', response.usage.dict())
                
                if response and response.content:
                    regenerated_answer = response.content[0].text
                    
                    self.context_logger.log_system_event('answer_regenerated', {
                        'session_id': session_id,
                        'question_number': question_number,
                        'question': question[:100] + "..." if len(question) > 100 else question,
                        'regenerated_answer_length': len(regenerated_answer),
                        'additional_context_provided': additional_context is not None
                    })
                    
                    return regenerated_answer
                
                self.context_logger.log_error('answer_corrections', regeneration_session_id, 'no_response_content', 'No response content received for regeneration')
                return None
                
        except Exception as e:
            self.context_logger.log_error('answer_corrections', session_id, 'regeneration_failed', str(e))
            return None

    # Test validation and feedback methods
    async def improve_answer_with_feedback(self, question: str, current_answer: str, 
                                         feedback_text: str, suggested_answer: Optional[str] = None,
                                         test_session_id: Optional[str] = None) -> Optional[str]:
        """Improve an answer based on user feedback."""
        try:
            print(f"💡 [DEBUG] Improving answer with feedback")
            print(f"❓ [DEBUG] Question: {question[:200]}...")
            print(f"📝 [DEBUG] Feedback: {feedback_text[:200]}...")
            if suggested_answer:
                print(f"💭 [DEBUG] Suggested answer: {suggested_answer[:200]}...")
            
            # Construct improvement prompt
            improvement_prompt = f"""
            Please improve the following answer based on the user feedback provided:

            Question: {question}
            
            Current Answer: {current_answer}
            
            User Feedback: {feedback_text}
            
            {f"User Suggested Answer: {suggested_answer}" if suggested_answer else ""}
            
            Please provide an improved answer that:
            1. Addresses the specific feedback provided
            2. Maintains the established answering style and format
            3. If a suggested answer is provided, consider incorporating relevant parts while ensuring accuracy
            4. Provides comprehensive information relevant to the question
            5. Builds upon previous feedback rounds to create the best possible answer
            
            Return only the improved answer without additional commentary.
            """
            
            # Use training context if available
            if not self.training_messages:
                print("❌ [DEBUG] No training context available for answer improvement")
                return None
            
            messages = self.training_messages.copy()
            feedback_message = {
                "role": "user",
                "content": [{
                    "type": "text",
                    "text": improvement_prompt
                }]
            }
            messages.append(feedback_message)
            
            print(f"🚀 [DEBUG] Sending improvement request with {len(messages)} messages...")
            response = self.client.messages.create(
                model=settings.anthropic_model,
                max_tokens=1500,
                temperature=0.3,  # Lower temperature for more consistent improvements
                messages=messages
            )
            
            print(f"📥 [DEBUG] Improvement response:")
            print(f"  - Model: {response.model}")
            print(f"  - Usage: {response.usage}")
            
            if response and response.content:
                improved_answer = response.content[0].text.strip()
                print(f"✅ [DEBUG] Improved answer ({len(improved_answer)} chars): {improved_answer[:500]}...")
                
                # Save the feedback conversation to context messages if test_session_id is provided
                if test_session_id:
                    try:
                        await self.save_chat_context(
                            session_id=test_session_id,
                            context_type='feedback_improvement',
                            messages=[feedback_message],
                            response=response
                        )
                        print(f"✅ [DEBUG] Feedback conversation saved to context for session {test_session_id}")
                    except Exception as context_error:
                        print(f"⚠️  [DEBUG] Failed to save feedback context: {context_error}")
                        # Don't fail the improvement if context saving fails
                
                return improved_answer
            
            print("❌ [DEBUG] No response content received for improvement")
            return None
            
        except Exception as e:
            print(f"💥 [DEBUG] Error improving answer with feedback: {e}")
            return None
    
    async def apply_feedback_to_training_context(self, feedback_list: List) -> bool:
        """Apply accumulated feedback to enhance the training context."""
        try:
            print(f"🎯 [DEBUG] Applying {len(feedback_list)} feedback items to training context")
            
            if not feedback_list:
                print("ℹ️  [DEBUG] No feedback to apply")
                return True
            
            # Prepare feedback summary for context enhancement
            feedback_summary = "Based on user feedback during testing, please incorporate the following improvements:\n\n"
            
            for i, feedback in enumerate(feedback_list, 1):
                feedback_summary += f"{i}. Question {feedback.question_number}: {feedback.feedback_text}\n"
                if feedback.suggested_answer:
                    feedback_summary += f"   Suggested approach: {feedback.suggested_answer}\n"
                feedback_summary += f"   Priority: {feedback.improvement_priority}\n\n"
            
            # Create enhanced training context
            enhanced_context_prompt = f"""
            {self.training_context}
            
            FEEDBACK INTEGRATION:
            {feedback_summary}
            
            Please incorporate this feedback into your future responses to improve accuracy and user satisfaction.
            When analyzing similar documents, apply these learnings to provide better answers.
            """
            
            # Update the training context
            self.training_context = enhanced_context_prompt
            
            # Add feedback summary to training messages if they exist
            if self.training_messages:
                feedback_message = {
                    "role": "user",
                    "content": [{
                        "type": "text",
                        "text": f"Please acknowledge and integrate this feedback for future improvements:\n\n{feedback_summary}"
                    }]
                }
                
                acknowledgment_message = {
                    "role": "assistant",
                    "content": [{
                        "type": "text",
                        "text": "I acknowledge the feedback and will incorporate these improvements into my future responses. I'll apply these learnings to provide more accurate and helpful answers when analyzing similar documents."
                    }]
                }
                
                # Add feedback integration to training messages
                self.training_messages.extend([feedback_message, acknowledgment_message])
            
            print("✅ [DEBUG] Feedback successfully applied to training context")
            return True
            
        except Exception as e:
            print(f"💥 [DEBUG] Error applying feedback to training context: {e}")
            return False 