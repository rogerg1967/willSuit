# AI-Powered PDF Document Analyzer - Cursor IDE Development Prompt

## Project Overview
Create a comprehensive AI-powered tool for analyzing PDF documents with reference-based question answering using Vue.js frontend, FastAPI backend, and Anthropic Claude Sonnet 4 integration.

## Architecture & Technology Stack

### Frontend
- **Framework**: Vue 3 with Composition API
- **Styling**: Tailwind CSS
- **State Management**: Pinia
- **HTTP Client**: Axios
- **File Upload**: Vue file upload components
- **UI Components**: Custom components with Tailwind

### Backend
- **Framework**: FastAPI
- **AI Integration**: Anthropic Claude Sonnet 4 API
- **PDF Processing**: Direct base64 encoding to Claude (no text extraction)
- **File Storage**: Temporary storage for base64 conversion
- **Caching**: Anthropic message caching with PDF documents
- **Environment**: Python 3.9+

## Project Structure

```
pdf-analyzer/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── DocumentUpload.vue
│   │   │   ├── LoadingSpinner.vue
│   │   │   ├── QuestionAnswerView.vue
│   │   │   ├── DocumentAnalyzer.vue
│   │   │   └── AnswerEditor.vue
│   │   ├── views/
│   │   │   ├── TrainingView.vue
│   │   │   └── AnalysisView.vue
│   │   ├── stores/
│   │   │   ├── documentStore.js
│   │   │   └── analysisStore.js
│   │   ├── services/
│   │   │   └── api.js
│   │   ├── utils/
│   │   │   └── fileHelpers.js
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   └── tailwind.config.js
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── document.py
│   │   │   └── analysis.py
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── pdf_encoder.py
│   │   │   ├── anthropic_service.py
│   │   │   └── document_analyzer.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   ├── documents.py
│   │   │   └── analysis.py
│   │   ├── utils/
│   │   │   ├── __init__.py
│   │   │   └── file_manager.py
│   │   └── config/
│   │       ├── __init__.py
│   │       └── settings.py
│   ├── requirements.txt
│   └── .env
└── README.md
```

## Detailed Implementation Requirements

### Phase 1: Training Setup (Frontend)

#### TrainingView.vue Requirements:
- Three sequential document upload areas:
  1. **Document to Analyze** (sample)
  2. **Questions & Answers Reference** (training style)
  3. **Questions Template** (questions to answer)
- Progress indicator showing upload status
- Validation for PDF file types
- Loading spinner during processing
- Success/error notifications
- Drag-and-drop functionality

#### Key Features:
```javascript
// Document upload validation
- File type: PDF only
- File size: Max 10MB per document
- Required: All three documents must be uploaded
- Progress tracking for each upload
```

### Phase 2: Analysis Interface (Frontend)

#### AnalysisView.vue Requirements:
- Single document upload for analysis
- Real-time question-answer display
- Structured Q&A presentation
- Answer editing capabilities
- Prompt-based answer correction
- Export functionality

#### QuestionAnswerView.vue Features:
```javascript
// Q&A Display Structure
- Question numbering
- Expandable/collapsible answers
- Edit mode for each answer
- AI correction prompt input
- Confidence indicators
- Source text highlighting
```

### Backend Implementation

#### Phase 1: Training Pipeline

##### DocumentProcessor Service:
```python
class PDFEncoder:
    - encode_pdf_to_base64()
    - validate_pdf_file()
    - prepare_anthropic_message()
    - handle_file_cleanup()
```

##### AnthropicService Integration:
```python
class AnthropicService:
    - initialize_client()
    - send_pdf_documents()  # Direct base64 PDF to Claude
    - create_message_cache()  # Cache PDF messages
    - train_answering_style()  # Train with PDF documents
    - generate_structured_prompt()
```

#### Phase 2: Analysis Pipeline

##### DocumentAnalyzer Service:
```python
class DocumentAnalyzer:
    - analyze_document()
    - extract_answers()
    - format_responses()
    - handle_answer_corrections()
```

## API Endpoints Structure

### Training Endpoints
```python
POST /api/training/upload-documents
POST /api/training/process
GET /api/training/status
```

### Analysis Endpoints
```python
POST /api/analysis/upload-document
POST /api/analysis/process
GET /api/analysis/results/{session_id}
PUT /api/analysis/correct-answer
POST /api/analysis/regenerate-answer
```

## Key Implementation Details

### Anthropic Integration Strategy
1. **Document Caching**: Use Anthropic's message caching for training documents
2. **Style Learning**: Analyze Q&A patterns from reference document
3. **Consistent Formatting**: Maintain answer structure across all responses
4. **Context Preservation**: Keep training context active throughout analysis

### Error Handling Requirements
- PDF parsing errors
- API rate limiting
- File upload failures
- Network connectivity issues
- Invalid document formats

### Security Considerations
- File upload validation
- API key protection
- Session management
- Rate limiting implementation

## Development Guidelines

### Code Quality Standards
- Type hints for Python functions
- Vue 3 Composition API best practices
- Comprehensive error handling
- Responsive design with Tailwind
- Clean, documented code structure

### Testing Requirements
- Unit tests for PDF processing
- API endpoint testing
- Frontend component testing
- Integration tests for AI pipeline

### Performance Optimization
- Lazy loading for large documents
- Efficient PDF text extraction
- Optimized API calls to Anthropic
- Frontend state management

## Environment Configuration

### Backend (.env)
```
ANTHROPIC_API_KEY=your_api_key_here
MAX_FILE_SIZE=10485760
UPLOAD_DIRECTORY=./uploads
CACHE_DIRECTORY=./cache
```

## Development Workflow

1. **Setup Backend Structure**: Create FastAPI project with proper folder organization
2. **Implement PDF Processing**: Build robust PDF text extraction
3. **Integrate Anthropic API**: Setup Claude Sonnet 4 integration with caching
4. **Build Training Pipeline**: Implement style learning from reference documents
5. **Create Frontend Components**: Build Vue components with Tailwind styling
6. **Implement State Management**: Setup Pinia stores for document and analysis state
7. **Connect Frontend-Backend**: Integrate API calls and real-time updates
8. **Add Advanced Features**: Answer editing, correction prompts, export functionality
9. **Testing & Optimization**: Comprehensive testing and performance optimization
10. **Documentation**: Complete API and component documentation

## Success Criteria
- Seamless three-document training upload
- Accurate style replication from reference Q&A
- Real-time document analysis with structured output
- Intuitive answer editing and correction interface
- Robust error handling and user feedback
- Responsive design across all devices
- Maintainable, well-structured codebase

## Additional Features to Consider
- Multiple document format support
- Batch processing capabilities
- Answer confidence scoring
- Export to various formats (PDF, Word, JSON)
- User authentication and session management
- Analytics and usage tracking

Use this prompt to guide your development in Cursor IDE, implementing each component systematically while maintaining code quality and user experience standards.


