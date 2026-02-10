# Upload Document Endpoint Documentation

## Overview

The `/api/analysis/upload-document` endpoint is the primary entry point for analyzing PDF documents using the AI-powered document analyzer. This endpoint handles the complete workflow from file upload to AI analysis, providing structured question-answer results based on trained AI models.

## Endpoint Details

- **URL**: `/api/analysis/upload-document`
- **Method**: `POST`
- **Content Type**: `multipart/form-data`
- **Authentication**: None (currently)
- **Rate Limiting**: None (currently)

## Request Format

### Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `file` | File | Yes | PDF file to be analyzed (multipart form data) |

### File Requirements

- **Format**: PDF only (`.pdf` extension)
- **Size**: Maximum 32MB total request size
- **Pages**: Maximum 100 pages estimated
- **Content**: Must be readable by Anthropic's Files API

### Example Request

```bash
curl -X POST \
  http://localhost:8000/api/analysis/upload-document \
  -F "file=@/path/to/document.pdf"
```

```javascript
// Frontend JavaScript example
const formData = new FormData();
formData.append('file', fileInput.files[0]);

const response = await fetch('/api/analysis/upload-document', {
  method: 'POST',
  body: formData
});
```

## Response Format

### Success Response

```json
{
  "session_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "completed",
  "message": "Document analysis completed successfully.",
  "progress": 100,
  "completed": true,
  "results": {
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "document_filename": "invoice.pdf",
    "questions_answers": [
      {
        "question_number": 1,
        "question": "What is the invoice number?",
        "answer": "INV-2024-001",
        "confidence": 0.95,
        "source_context": "Invoice Number: INV-2024-001"
      }
    ],
    "analysis_timestamp": "2024-01-15T10:30:00Z",
    "total_questions": 10,
    "processing_time": 15.5
  }
}
```

### Error Response

```json
{
  "detail": "Only PDF files are allowed",
  "type": "validation_error"
}
```

## Complete Workflow

### 1. File Upload and Validation

The endpoint first validates the uploaded file:

```python
# Validate file type
if not file.filename.lower().endswith('.pdf'):
    raise HTTPException(
        status_code=400,
        detail="Only PDF files are allowed"
    )
```

### 2. File Content Processing

The file content is read and processed through the `PDFEncoder` service:

```python
# Read file content
file_content = await file.read()

# Process the document
pdf_encoder = PDFEncoder(analyzer.file_manager)
processed_doc = await pdf_encoder.process_uploaded_document(
    file_content, file.filename, DocumentType.ANALYSIS
)
```

### 3. Document Processing Pipeline

The `PDFEncoder.process_uploaded_document()` method performs several critical steps:

#### 3.1 PDF Validation
- Validates PDF format and content
- Checks file integrity using `FileManager`

#### 3.2 Local File Storage
- Saves file to local storage for backup
- Generates unique filename with timestamp
- Stores in `/uploads/analysis/` directory

#### 3.3 Database Record Creation
- Creates `FileMetadata` record in database
- Stores file information, paths, and metadata
- Assigns unique UUID for tracking

#### 3.4 Anthropic Files API Upload
- Uploads PDF to Anthropic's Files API
- Receives `file_id` for API references
- Updates database with Anthropic file information

#### 3.5 Document Object Creation
- Creates `UploadedDocument` object with all metadata
- Includes local path, Anthropic file_id, and database UUID

### 4. AI Analysis

The processed document is analyzed using the `DocumentAnalyzer` service:

```python
# Analyze the document
analysis_status = await analyzer.analyze_document(processed_doc)
```

#### 4.1 Session Management
- Generates unique session ID for tracking
- Stores session data in memory (Redis recommended for production)
- Manages analysis progress and status

#### 4.2 Training Context Application
- Applies pre-trained AI context from training documents
- Uses established question templates and answering style
- Requires prior training completion

#### 4.3 Feedback Integration
- Retrieves approved feedback from previous validations
- Applies learned improvements to analysis
- Enhances answer quality based on user feedback

#### 4.4 Anthropic API Communication
- Sends document to Claude using Files API
- Includes training context and feedback
- Receives structured JSON response

#### 4.5 Response Processing
- Parses JSON response from Claude
- Creates `QuestionAnswer` objects
- Calculates confidence scores and processing time

## Error Handling

### Validation Errors (400)

1. **Invalid File Type**
   ```json
   {
     "detail": "Only PDF files are allowed",
     "type": "validation_error"
   }
   ```

2. **File Too Large**
   ```json
   {
     "detail": "Total request size (35.2MB) exceeds maximum allowed (32MB)",
     "type": "validation_error"
   }
   ```

3. **Invalid PDF Content**
   ```json
   {
     "detail": "Invalid PDF file: Unable to read PDF content",
     "type": "validation_error"
   }
   ```

### Server Errors (500)

1. **Analysis Failure**
   ```json
   {
     "detail": "Analysis failed: Training context not available",
     "type": "server_error"
   }
   ```

2. **File Upload Failure**
   ```json
   {
     "detail": "Analysis failed: Failed to upload file to Anthropic",
     "type": "server_error"
   }
   ```

### Prerequisites Errors

1. **Training Not Complete**
   ```json
   {
     "detail": "Training context not available. Please complete training first.",
     "type": "prerequisite_error"
   }
   ```

## Dependencies and Services

### Core Services

1. **DocumentAnalyzer**
   - Orchestrates the entire analysis workflow
   - Manages sessions and results
   - Handles feedback integration

2. **PDFEncoder**
   - Processes PDF files for AI consumption
   - Manages Anthropic Files API integration
   - Handles file validation and storage

3. **AnthropicService**
   - Communicates with Claude API
   - Manages training context and prompts
   - Processes AI responses

4. **DatabaseService**
   - Manages file metadata storage
   - Handles training session data
   - Stores analysis results and feedback

5. **FileManager**
   - Handles local file operations
   - Validates file content and format
   - Manages file cleanup

### External Dependencies

1. **Anthropic Files API**
   - Stores PDF files for AI access
   - Provides persistent file references
   - Handles file lifecycle management

2. **PostgreSQL Database**
   - Stores metadata and session data
   - Tracks training and validation states
   - Manages feedback and improvements

## Security Considerations

### File Upload Security

1. **File Type Validation**
   - Only PDF files are accepted
   - Extension and MIME type validation
   - Content-based validation

2. **File Size Limits**
   - Maximum 32MB per request
   - Prevents resource exhaustion
   - Configurable limits

3. **File Content Scanning**
   - PDF structure validation
   - Malicious content detection
   - Safe file storage practices

### API Security

1. **Input Sanitization**
   - Filename sanitization
   - Content validation
   - SQL injection prevention

2. **Rate Limiting** (Recommended)
   - Prevent abuse and overload
   - Per-user request limits
   - Adaptive throttling

3. **Authentication** (Recommended)
   - API key authentication
   - User-based access control
   - Session management

## Performance Considerations

### Optimization Strategies

1. **Asynchronous Processing**
   - Non-blocking file operations
   - Concurrent API calls
   - Efficient memory usage

2. **Caching**
   - Training context caching
   - Feedback context caching
   - Response caching for similar documents

3. **Database Optimization**
   - Indexed database queries
   - Connection pooling
   - Batch operations

### Resource Management

1. **Memory Usage**
   - Streaming file processing
   - Efficient data structures
   - Garbage collection optimization

2. **Storage Management**
   - Automatic file cleanup
   - Disk space monitoring
   - Archive old files

3. **API Rate Limits**
   - Anthropic API quotas
   - Request queuing
   - Error handling and retries

## Monitoring and Logging

### Context Logging

The system uses comprehensive context logging:

```python
# System events
self.context_logger.log_system_event('analysis_start', {
    'document_id': document.file_uuid,
    'filename': document.filename
})

# API interactions
self.context_logger.log_anthropic_request(
    session_id, 'document_analysis', messages,
    model, max_tokens, temperature
)

# Error tracking
self.context_logger.log_error('analysis', 'document', 'analysis_failed', str(e))
```

### Performance Metrics

- Processing time tracking
- Token usage monitoring
- Success/failure rates
- File size and type analytics

## Testing

### Unit Tests

Test individual components:

```python
async def test_upload_document_success():
    # Test successful document upload
    pass

async def test_upload_document_invalid_file():
    # Test invalid file type handling
    pass

async def test_upload_document_large_file():
    # Test file size limit handling
    pass
```

### Integration Tests

Test complete workflow:

```python
async def test_complete_analysis_workflow():
    # Test end-to-end document analysis
    pass
```

### Load Testing

Test performance under load:

```bash
# Example load test
ab -n 100 -c 10 -T 'multipart/form-data' \
  http://localhost:8000/api/analysis/upload-document
```

## Usage Examples

### Basic Usage

```python
import requests

# Upload document for analysis
with open('document.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/analysis/upload-document',
        files={'file': f}
    )

result = response.json()
session_id = result['session_id']
```

### Frontend Integration

```javascript
// Vue.js component example
async function uploadDocument(file) {
  const formData = new FormData();
  formData.append('file', file);
  
  try {
    const response = await fetch('/api/analysis/upload-document', {
      method: 'POST',
      body: formData
    });
    
    const result = await response.json();
    
    if (result.completed) {
      return result.results;
    } else {
      // Handle processing status
      return await pollForResults(result.session_id);
    }
  } catch (error) {
    console.error('Upload failed:', error);
    throw error;
  }
}
```

### Error Handling

```python
try:
    response = requests.post(url, files={'file': file})
    response.raise_for_status()
    result = response.json()
    
    if result['status'] == 'completed':
        # Process results
        questions_answers = result['results']['questions_answers']
    else:
        # Handle processing or error states
        print(f"Status: {result['status']}, Message: {result['message']}")
        
except requests.exceptions.HTTPError as e:
    if e.response.status_code == 400:
        print("Invalid file or request")
    elif e.response.status_code == 500:
        print("Server error during analysis")
```

## Related Endpoints

- `GET /api/analysis/results/{session_id}` - Get analysis results
- `GET /api/analysis/status/{session_id}` - Get analysis status
- `PUT /api/analysis/correct-answer` - Correct specific answers
- `POST /api/analysis/regenerate-answer` - Regenerate specific answers
- `POST /api/analysis/export` - Export results in different formats

## Configuration

### Environment Variables

```env
# Anthropic API
ANTHROPIC_API_KEY=your_api_key_here
ANTHROPIC_MODEL=claude-3-sonnet-20240229
MAX_TOKENS=4000
TEMPERATURE=0.1

# File Storage
UPLOAD_DIR=/app/uploads
MAX_FILE_SIZE=33554432  # 32MB

# Database
DATABASE_URL=postgresql://user:pass@localhost/dbname
```

### Application Settings

```python
# settings.py
class Settings:
    # File upload settings
    max_file_size: int = 32 * 1024 * 1024  # 32MB
    allowed_extensions: List[str] = ['.pdf']
    upload_directory: str = '/app/uploads'
    
    # Analysis settings
    max_pages: int = 100
    analysis_timeout: int = 300  # 5 minutes
    
    # Anthropic API settings
    anthropic_api_key: str
    anthropic_model: str = 'claude-3-sonnet-20240229'
    max_tokens: int = 4000
    temperature: float = 0.1
```

## Troubleshooting

### Common Issues

1. **Training Not Complete**
   - Ensure all training documents are uploaded
   - Complete the training process before analysis
   - Check training status endpoint

2. **File Upload Failures**
   - Verify PDF format and integrity
   - Check file size limits
   - Ensure network connectivity

3. **Analysis Timeouts**
   - Large files may take longer to process
   - Check Anthropic API quotas
   - Monitor system resources

### Debug Information

Enable debug logging:

```python
# Enable debug logging
import logging
logging.basicConfig(level=logging.DEBUG)

# Check service status
analyzer = get_analyzer()
training_status = analyzer.get_training_status()
print(f"Training Status: {training_status}")
```

## Changelog

### Version 1.0.0
- Initial implementation with basic PDF analysis
- Anthropic Files API integration
- Database storage for metadata

### Version 1.1.0
- Added feedback integration
- Enhanced error handling
- Improved performance monitoring

### Version 1.2.0
- Added comprehensive logging
- Enhanced validation
- Performance optimizations

---

For additional support or questions, please refer to the project documentation or contact the development team. 