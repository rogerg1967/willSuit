# AI Workflow Prompts Documentation

## Overview

This document provides comprehensive documentation for all AI prompt workflows in the AI-Powered Document Analyzer application. The system uses Anthropic Claude Sonnet 4 for document analysis with a sophisticated training and context management system.

## Architecture Overview

### System Components
- **AI Model**: Anthropic Claude Sonnet 4 (claude-sonnet-4-20250514)
- **API Version**: anthropic-version: 2023-06-01
- **Features**: anthropic-beta: files-api-2025-04-14
- **PDF Processing**: Direct file upload via Files API
- **Storage**: Persistent file storage via Anthropic Files API

## Core AI Workflows

### 1. Training Context Creation Workflow

**Purpose**: Establish AI context using sample documents to learn answering style and format.

**Process Flow**:
```
Training Documents Upload → PDF Encoding → Reference Extraction → Context Building → Cache Creation → Training Validation
```

**Key Components**:
- **Sample Document**: Example document type for style learning
- **Reference Q&A**: Document showing desired answering format
- **Template Questions**: Questions to be answered for any new document

**Training Context Structure**:
```python
training_context = f"""
You are an AI assistant specialized in document analysis. You have been provided with three reference documents:

1. SAMPLE DOCUMENT ({sample_document.filename}): 
   This is an example document that shows the type of content you'll be analyzing.

2. REFERENCE Q&A DOCUMENT ({reference_document.filename}): 
   This document contains questions and answers that demonstrate the desired answering style, format, and level of detail.

3. TEMPLATE QUESTIONS ({template_document.filename}): 
   This document contains the specific questions that should be answered for any new document.

Key requirements:
- Match the answering style from the reference document
- Be comprehensive but concise
- Provide specific details and examples when available
- Maintain consistent formatting
- Answer all template questions thoroughly
"""
```

### 2. Reference Answer Extraction Workflow

**Purpose**: Extract question-answer pairs from reference documents to establish answering patterns.

**Extraction Prompt**:
```python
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
```

### 3. Document Analysis Workflow

**Purpose**: Analyze new documents using established training context and style patterns.

**Analysis Prompt Structure**:
```python
analysis_prompt = f"""
{cached_training_context}

Now, please analyze the following new document ({document.filename}) and answer all the questions from the template document. 

Use the same style and format as demonstrated in the reference Q&A document.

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
```

### 4. Answer Correction Workflow

**Purpose**: Improve specific answers based on user feedback and correction guidance.

**Correction Prompt Structure**:
```python
correction_request = f"""
Please revise the following answer based on the correction guidance provided:

Original Answer: {current_answer}

Correction Guidance: {correction_prompt}

Please provide an improved answer that addresses the correction guidance while maintaining the established style and format.
"""
```

### 5. Answer Regeneration Workflow

**Purpose**: Generate completely new answers for specific questions with optional additional context.

**Regeneration Prompt Structure**:
```python
regenerate_prompt = f"""
Please provide a new answer for the following question:

Question: {question}

{f"Additional Context: {additional_context}" if additional_context else ""}

Please provide a comprehensive answer using the established style and format.
"""
```

### 6. Feedback Integration Workflow

**Purpose**: Apply user feedback to improve future responses and update training context.

**Feedback Prompt Structure**:
```python
improvement_prompt = f"""
Please improve the following answer based on the user feedback provided:

Question: {question}
Current Answer: {current_answer}
User Feedback: {feedback_text}
{f"User Suggested Answer: {suggested_answer}" if suggested_answer else ""}

Please provide an improved answer that:
1. Addresses the specific feedback provided
2. Maintains the established answering style and format
3. Incorporates any valid suggestions while ensuring accuracy
4. Provides comprehensive information relevant to the question

Return only the improved answer without additional commentary.
"""
```

## Message Format & Caching Strategy

### Base Message Format

All messages to Anthropic Claude follow this structure:

```python
message = {
    "role": "user",
    "content": [
        {
            "type": "document",
            "source": {
                "type": "file",
                "file_id": "file_abc123"  # Persistent file reference
            }
        },
        {
            "type": "text",
            "text": prompt_text
        }
    ]
}
```

### Training Message Structure

```python
training_messages = [
    # Sample document with Files API
    {
        "role": "user",
        "content": [
            {
                "type": "document",
                "source": {
                    "type": "file",
                    "file_id": "file_abc123"
                }
            },
            {
                "type": "text",
                "text": "This is a sample document for analysis style reference."
            }
        ]
    },
    # Additional training documents...
]
```

### Response Format Expectations

All analysis responses should follow this JSON structure:

```json
{
    "questions_answers": [
        {
            "question_number": 1,
            "question": "Question text",
            "answer": "Detailed answer text",
            "confidence": 0.95,
            "source_context": "Relevant document excerpt"
        }
    ]
}
```

## API Configuration

### Optimized Settings

```python
settings = {
    'model': 'claude-sonnet-4-20250514',
    'max_tokens': 8192,
    'temperature': 0.1,  # Low temperature for consistent analysis
    'anthropic_version': '2023-06-01',
    'anthropic_beta': 'files-api-2025-04-14'
}
```

## Logging & Monitoring

### Log File Structure

```
logs/
├── anthropic_api_messages.log     # All API requests and responses
├── training_context.log           # Training setup and context creation
├── document_analysis.log          # Document analysis sessions
├── answer_corrections.log         # Answer corrections and regenerations
├── validation_feedback.log        # Validation and feedback data
├── system_events.log             # General system events and errors
└── api_usage_stats.log           # API usage statistics and costs
```

### Error Handling Patterns

```python
try:
    response = await self._make_anthropic_request(messages)
    self.context_logger.log_anthropic_response(session_id, operation_type, response_data)
    return process_response(response)
except Exception as e:
    self.context_logger.log_error('anthropic_api', session_id, 'operation_failed', str(e))
    return None
```

## API Endpoints

### Training Endpoints
```
POST /api/training/upload-documents    # Upload training documents
POST /api/training/process             # Process training documents
GET  /api/training/status              # Get training status
POST /api/training/reset               # Reset training context
```

### Analysis Endpoints
```
POST /api/analysis/upload-document     # Upload document for analysis
GET  /api/analysis/results/{session_id} # Get analysis results
PUT  /api/analysis/correct-answer      # Correct specific answer
POST /api/analysis/regenerate-answer   # Regenerate specific answer
POST /api/analysis/export              # Export results in various formats
```

### Validation Endpoints
```
POST /api/validation/test-document     # Upload test document
GET  /api/validation/status/{test_id}  # Get validation status
POST /api/validation/feedback          # Provide feedback on results
POST /api/validation/approve           # Approve validation results
```

## Implementation Details

### Key Classes

1. **AnthropicService** (`backend/app/services/anthropic_service.py`)
   - Handles all Claude API interactions
   - Manages prompt caching and context
   - Implements all AI workflows

2. **DocumentAnalyzer** (`backend/app/services/document_analyzer.py`)
   - Orchestrates document analysis workflow
   - Manages training context persistence
   - Handles session management

3. **PDFEncoder** (`backend/app/services/pdf_encoder.py`)
   - Encodes PDFs to base64 for Claude
   - Prepares Anthropic message format
   - Handles document validation

### Context Management

Training context is persisted across application restarts:

```python
# Cache file structure
cache_dir/
├── training_context.json      # Training completion status
└── training_documents.json    # Document metadata and paths
```

### Performance Optimization

- **Files API**: Training documents uploaded once and reused via file_id references
- **Context Reuse**: Training context reused across multiple analysis requests
- **Structured Responses**: JSON format for reliable parsing
- **Error Recovery**: Graceful fallbacks for failed requests

## Troubleshooting

### Common Issues

**"Training context not available"**
- Cause: Training documents not processed or cache cleared
- Solution: Re-upload and process training documents

**"API request failed"**
- Cause: Network issues, API key problems, or rate limiting
- Solution: Check API key, network connectivity, and rate limits

**"Invalid JSON response"**
- Cause: Claude returned malformed JSON
- Solution: Review prompt structure and request format

### Debug Mode

Enable detailed logging for troubleshooting:
```python
# Enable debug logging
LOG_LEVEL = "DEBUG"
ENABLE_CONTEXT_LOGGING = True
```

View logs in real-time:
```bash
tail -f logs/anthropic_api_messages.log
tail -f logs/system_events.log
```

---

This documentation provides a comprehensive guide to all AI prompt workflows in the document analyzer application. The system leverages sophisticated prompt engineering, context management, and Files API integration to deliver consistent, high-quality document analysis results. 