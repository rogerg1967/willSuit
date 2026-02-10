import logging
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, List
from contextlib import contextmanager

class ContextLogger:
    """Structured logger for capturing all context messages data in the document analyzer."""
    
    def __init__(self, base_log_dir: str = "./logs"):
        self.base_log_dir = Path(base_log_dir)
        self.base_log_dir.mkdir(exist_ok=True)
        
        # Create separate log files for different types of context data
        self.loggers = {}
        self._setup_loggers()
    
    def _setup_loggers(self):
        """Set up different loggers for different types of context messages."""
        
        # Define different log categories
        log_categories = {
            'anthropic_api': 'anthropic_api_messages.log',
            'training_context': 'training_context.log', 
            'document_analysis': 'document_analysis.log',
            'answer_corrections': 'answer_corrections.log',
            'validation_feedback': 'validation_feedback.log',
            'system_events': 'system_events.log',
            'api_usage': 'api_usage_stats.log'
        }
        
        for category, filename in log_categories.items():
            logger = logging.getLogger(f'context_logger.{category}')
            logger.setLevel(logging.DEBUG)
            
            # Remove existing handlers to avoid duplicates
            logger.handlers.clear()
            
            # Create file handler
            log_file = self.base_log_dir / filename
            file_handler = logging.FileHandler(log_file, mode='a', encoding='utf-8')
            
            # Create detailed formatter
            formatter = logging.Formatter(
                '%(asctime)s | %(levelname)s | %(name)s | %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(formatter)
            
            logger.addHandler(file_handler)
            logger.propagate = False  # Prevent propagation to root logger
            
            self.loggers[category] = logger
    
    def log_anthropic_request(self, session_id: str, request_type: str, messages: List[Dict], 
                             model: str, max_tokens: int, temperature: float):
        """Log Anthropic API request data."""
        data = {
            'session_id': session_id,
            'request_type': request_type,
            'timestamp': datetime.now().isoformat(),
            'model': model,
            'max_tokens': max_tokens,
            'temperature': temperature,
            'message_count': len(messages),
            'messages_summary': self._summarize_messages(messages)
        }
        
        self.loggers['anthropic_api'].info(f"REQUEST | {json.dumps(data, indent=2)}")
    
    def log_anthropic_response(self, session_id: str, request_type: str, response_data: Dict):
        """Log Anthropic API response data."""
        data = {
            'session_id': session_id,
            'request_type': request_type,
            'timestamp': datetime.now().isoformat(),
            'response_model': response_data.get('model'),
            'usage': response_data.get('usage'),
            'content_length': len(str(response_data.get('content', ''))),
            'content_preview': str(response_data.get('content', ''))[:500] + "..." if len(str(response_data.get('content', ''))) > 500 else str(response_data.get('content', ''))
        }
        
        self.loggers['anthropic_api'].info(f"RESPONSE | {json.dumps(data, indent=2)}")
    
    def log_training_context_creation(self, training_docs: Dict, context_size: int):
        """Log training context creation."""
        data = {
            'timestamp': datetime.now().isoformat(),
            'event': 'training_context_created',
            'documents': {
                'sample': training_docs.get('sample', {}).get('filename') if training_docs.get('sample') else None,
                'reference': training_docs.get('reference', {}).get('filename') if training_docs.get('reference') else None,
                'template': training_docs.get('template', {}).get('filename') if training_docs.get('template') else None
            },
            'context_size_chars': context_size,
            'cache_enabled': True
        }
        
        self.loggers['training_context'].info(f"CONTEXT_CREATED | {json.dumps(data, indent=2)}")
    
    def log_document_analysis_start(self, session_id: str, document_filename: str, document_size: int):
        """Log start of document analysis."""
        data = {
            'session_id': session_id,
            'timestamp': datetime.now().isoformat(),
            'event': 'analysis_started',
            'document_filename': document_filename,
            'document_size_bytes': document_size
        }
        
        self.loggers['document_analysis'].info(f"ANALYSIS_START | {json.dumps(data, indent=2)}")
    
    def log_document_analysis_complete(self, session_id: str, result_data: Dict, processing_time: float):
        """Log completion of document analysis."""
        data = {
            'session_id': session_id,
            'timestamp': datetime.now().isoformat(),
            'event': 'analysis_completed',
            'processing_time_seconds': processing_time,
            'questions_answered': result_data.get('total_questions', 0),
            'success': result_data.get('success', False)
        }
        
        self.loggers['document_analysis'].info(f"ANALYSIS_COMPLETE | {json.dumps(data, indent=2)}")
    
    def log_answer_correction(self, session_id: str, question_number: int, correction_prompt: str, 
                             original_answer: str, corrected_answer: str):
        """Log answer correction data."""
        data = {
            'session_id': session_id,
            'timestamp': datetime.now().isoformat(),
            'event': 'answer_corrected',
            'question_number': question_number,
            'correction_prompt': correction_prompt,
            'original_answer_length': len(original_answer),
            'corrected_answer_length': len(corrected_answer),
            'original_answer_preview': original_answer[:200] + "..." if len(original_answer) > 200 else original_answer,
            'corrected_answer_preview': corrected_answer[:200] + "..." if len(corrected_answer) > 200 else corrected_answer
        }
        
        self.loggers['answer_corrections'].info(f"CORRECTION | {json.dumps(data, indent=2)}")
    
    def log_validation_feedback(self, test_session_id: str, feedback_data: Dict):
        """Log validation and feedback data."""
        data = {
            'test_session_id': test_session_id,
            'timestamp': datetime.now().isoformat(),
            'event': 'validation_feedback',
            'feedback_count': len(feedback_data.get('feedback_items', [])),
            'validation_approved': feedback_data.get('approved', False),
            'feedback_summary': feedback_data.get('summary', '')
        }
        
        self.loggers['validation_feedback'].info(f"FEEDBACK | {json.dumps(data, indent=2)}")
    
    def log_system_event(self, event_type: str, details: Dict):
        """Log general system events."""
        data = {
            'timestamp': datetime.now().isoformat(),
            'event_type': event_type,
            'details': details
        }
        
        self.loggers['system_events'].info(f"SYSTEM_EVENT | {json.dumps(data, indent=2)}")
    
    def log_api_usage_stats(self, session_id: str, operation: str, usage_data: Dict):
        """Log API usage statistics."""
        data = {
            'session_id': session_id,
            'timestamp': datetime.now().isoformat(),
            'operation': operation,
            'input_tokens': usage_data.get('input_tokens', 0),
            'output_tokens': usage_data.get('output_tokens', 0),
            'cache_creation_input_tokens': usage_data.get('cache_creation_input_tokens', 0),
            'cache_read_input_tokens': usage_data.get('cache_read_input_tokens', 0)
        }
        
        self.loggers['api_usage'].info(f"USAGE | {json.dumps(data, indent=2)}")
    
    def log_error(self, category: str, session_id: str, error_type: str, error_message: str, 
                  context: Optional[Dict] = None):
        """Log errors with context."""
        data = {
            'session_id': session_id,
            'timestamp': datetime.now().isoformat(),
            'error_type': error_type,
            'error_message': error_message,
            'context': context or {}
        }
        
        if category in self.loggers:
            self.loggers[category].error(f"ERROR | {json.dumps(data, indent=2)}")
        else:
            self.loggers['system_events'].error(f"ERROR | {json.dumps(data, indent=2)}")
    
    def _summarize_messages(self, messages: List[Dict]) -> List[Dict]:
        """Create a summary of messages for logging."""
        summaries = []
        for i, msg in enumerate(messages):
            role = msg.get('role', 'unknown')
            content = msg.get('content', [])
            
            if isinstance(content, list):
                content_types = [item.get('type', 'unknown') for item in content]
                content_summary = f"Types: {', '.join(content_types)}"
                
                # Get text preview if available
                text_items = [item for item in content if item.get('type') == 'text']
                if text_items:
                    text_preview = text_items[0].get('text', '')[:100]
                    content_summary += f" | Text preview: {text_preview}..."
            else:
                content_summary = str(content)[:100] + "..." if len(str(content)) > 100 else str(content)
            
            summaries.append({
                'index': i,
                'role': role,
                'content_summary': content_summary
            })
        
        return summaries
    
    @contextmanager
    def session_context(self, session_id: str, operation: str):
        """Context manager to track session operations."""
        start_time = datetime.now()
        self.log_system_event('session_start', {
            'session_id': session_id,
            'operation': operation,
            'start_time': start_time.isoformat()
        })
        
        try:
            yield
            
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            self.log_system_event('session_complete', {
                'session_id': session_id,
                'operation': operation,
                'duration_seconds': duration,
                'end_time': end_time.isoformat()
            })
            
        except Exception as e:
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            self.log_error('system_events', session_id, 'session_error', str(e), {
                'operation': operation,
                'duration_seconds': duration
            })
            raise

# Global logger instance
_context_logger: Optional[ContextLogger] = None

def get_context_logger() -> ContextLogger:
    """Get the global context logger instance."""
    global _context_logger
    if _context_logger is None:
        _context_logger = ContextLogger()
    return _context_logger

def init_context_logger(log_dir: str = "./logs") -> ContextLogger:
    """Initialize the context logger with a specific directory."""
    global _context_logger
    _context_logger = ContextLogger(log_dir)
    return _context_logger 