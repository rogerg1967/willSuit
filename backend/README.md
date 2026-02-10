# AI-Powered PDF Document Analyzer - Backend

A FastAPI-based backend service that provides intelligent PDF document analysis using Anthropic's Claude AI. The system uses reference-based question answering to analyze documents and provide structured responses.

## 🚀 Features

- **Smart PDF Analysis**: AI-powered document analysis using Anthropic Claude 3.5 Sonnet
- **Reference-Based Training**: Train the system with sample, reference, and template documents
- **Feedback Integration**: Automatically leverage approved test validation feedback to improve analysis quality
- **RESTful API**: Well-documented FastAPI endpoints with automatic OpenAPI documentation
- **File Management**: Secure file upload and processing with validation
- **Session Management**: Track multiple analysis sessions simultaneously
- **Answer Correction**: Ability to correct and regenerate AI responses
- **Export Functionality**: Export analysis results in multiple formats
- **Health Monitoring**: Built-in health checks and error handling

## 🛠 Technology Stack

- **Framework**: FastAPI
- **AI Integration**: Anthropic Claude API
- **Language**: Python 3.10+
- **Package Management**: UV (ultra-fast Python package installer)
- **Environment Management**: Python virtual environments
- **File Processing**: PyPDF2, python-multipart
- **Configuration**: Pydantic Settings with environment variables

## 📁 Project Structure

```
backend/
├── app/
│   ├── config/           # Configuration and settings
│   │   └── settings.py   # Environment-based configuration
│   ├── models/           # Pydantic models for data validation
│   ├── routes/           # API route definitions
│   │   ├── analysis.py   # Document analysis endpoints
│   │   └── documents.py  # Training document endpoints
│   ├── services/         # Core business logic
│   │   ├── anthropic_service.py    # Claude AI integration
│   │   ├── document_analyzer.py    # Main analysis service
│   │   └── pdf_encoder.py          # PDF processing utilities
│   ├── utils/            # Utility functions
│   ├──  main.py           # FastAPI application entry point
|   └──  dependencies.py   # Shared document analyzer instance
├── uploads/              # Document upload directory
├── cache/               # Analysis cache directory
├── pyproject.toml       # Project dependencies and metadata
├── uv.lock             # Lock file for dependencies
└── .env                # Environment variables (create this)
```

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.10 or higher
- UV package manager (recommended) or pip
- Anthropic API key

### 1. Clone and Navigate

```bash
cd backend
```

### 2. Install UV (if not already installed)

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 3. Create Virtual Environment and Install Dependencies

```bash
# Using UV (recommended)
uv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -e .

uv sync

# Or using pip
python -m venv .venv    
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
pip install -e .

pip install -r requirements.txt

#For windows
pip uninstall python-magic
pip install python-magic-bin
```

### 4. Environment Configuration

Create a `.env` file in the backend directory:

```env
# Required
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Optional (with defaults)
APP_NAME=AI-Powered PDF Document Analyzer
DEBUG=false
MAX_FILE_SIZE=10485760
UPLOAD_DIRECTORY=./uploads
CACHE_DIRECTORY=./cache
ALLOWED_ORIGINS=["http://localhost:3000", "http://localhost:5173"]
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022
MAX_TOKENS=8192
TEMPERATURE=0.1
```

### 5. Run the Application

```bash
# Development mode with auto-reload
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Or using the main.py script
uvicorn app.main:app --reload --timeout-keep-alive 0 --workers 4
uvicorn app.main:app --timeout-keep-alive 0 --workers 4

```

The API will be available at:
- **API Base**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔗 API Endpoints

### Core Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information and status |
| GET | `/health` | Health check endpoint |

### Training Documents (`/api/training`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/upload-document` | Upload single training document |
| POST | `/upload-documents` | Upload all training documents at once |
| POST | `/process` | Process uploaded training documents |
| GET | `/status` | Get training status |
| POST | `/initialize` | Initialize the analyzer service |

### Document Analysis (`/api/analysis`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/upload-document` | Upload document for analysis |
| POST | `/process` | Alternative analysis endpoint |
| GET | `/results/{session_id}` | Get analysis results |
| GET | `/status/{session_id}` | Get analysis status |
| PUT | `/correct-answer` | Correct an AI answer |
| POST | `/regenerate-answer` | Regenerate specific answer |
| POST | `/export` | Export results in various formats |
| GET | `/sessions` | List active analysis sessions |
| DELETE | `/reset` | Reset context

## 🔄 Feedback Integration

The system automatically leverages approved test validation feedback to improve document analysis quality. This feature:

- **Automatically applies** lessons learned from previous user feedback
- **Improves answer quality** by incorporating feedback patterns
- **Requires no changes** to existing API usage
- **Gracefully degrades** when no feedback is available

For detailed information, see:
- `FEEDBACK_INTEGRATION_IMPLEMENTATION.md` - Technical implementation details
- `FEEDBACK_INTEGRATION_USAGE.md` - Usage guide and troubleshooting

## 📋 Usage Examples

### 1. Upload Training Documents

```bash
# Upload all training documents at once
curl -X POST "http://localhost:8000/api/training/upload-documents" \
  -F "sample_file=@sample.pdf" \
  -F "reference_file=@reference.pdf" \
  -F "template_file=@template.pdf"
```

### 2. Analyze a Document

```bash
# Upload and analyze a document
curl -X POST "http://localhost:8000/api/analysis/upload-document" \
  -F "file=@document_to_analyze.pdf"
```

### 3. Get Analysis Results

```bash
# Retrieve results using session ID
curl -X GET "http://localhost:8000/api/analysis/results/{session_id}"
```

### 4. Correct an Answer

```bash
curl -X PUT "http://localhost:8000/api/analysis/correct-answer" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your_session_id",
    "question_number": 1,
    "corrected_answer": "The correct answer is...",
    "feedback": "The original answer was incomplete"
  }'
```

## 🧪 Testing

### Manual Testing

1. **Health Check**:
   ```bash
   curl http://localhost:8000/health
   ```

2. **API Documentation**: Visit http://localhost:8000/docs for interactive testing

### File Upload Testing

Test file uploads with sample PDF documents to ensure the system properly processes and analyzes documents.

## 🔧 Configuration

The application uses environment-based configuration through Pydantic Settings. Key configuration options:

- **File Limits**: `MAX_FILE_SIZE` (default: 10MB)
- **Directories**: `UPLOAD_DIRECTORY`, `CACHE_DIRECTORY`
- **AI Model**: `ANTHROPIC_MODEL` (default: claude-3-5-sonnet-20241022)
- **CORS**: `ALLOWED_ORIGINS` for frontend integration

## 🐛 Troubleshooting

### Common Issues

1. **Import Errors**: Ensure virtual environment is activated and dependencies are installed
2. **API Key Issues**: Verify `ANTHROPIC_API_KEY` is set correctly in `.env`
3. **File Upload Fails**: Check file size limits and PDF format validity
4. **CORS Errors**: Add your frontend URL to `ALLOWED_ORIGINS`

### Debug Mode

Enable debug mode by setting `DEBUG=true` in your `.env` file for detailed error messages.

## 🚀 Production Deployment

For production deployment:

1. Set `DEBUG=false`
2. Use a production WSGI server like Gunicorn
3. Configure proper CORS origins
4. Set up proper logging and monitoring
5. Use environment variables for sensitive configuration

```bash
# Example production command
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## 📝 API Documentation

The API automatically generates comprehensive documentation:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI Schema**: http://localhost:8000/openapi.json

## 🤝 Contributing

1. Follow the existing code structure and patterns
2. Add type hints to all functions
3. Update documentation for new features
4. Test endpoints using the interactive docs

## 📄 License

[Add your license information here]

---

For more information about the complete AI-Powered PDF Document Analyzer system, see the main project README.
