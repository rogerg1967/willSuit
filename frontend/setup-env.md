# Environment Setup Guide

## Frontend Environment Variables

Create a `.env` file in the `frontend/` directory with the following variables:

```bash
# API Configuration
VITE_API_BASE_URL=http://localhost:8000

# Development Configuration
VITE_APP_NAME="AI Document Analyzer"
VITE_APP_VERSION=1.0.0

# Optional: Enable development features
VITE_DEV_MODE=true
```

## Backend Environment Variables

Create a `.env` file in the `backend/` directory with the following variables:

```bash
# Anthropic API Configuration
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# File Upload Configuration
MAX_FILE_SIZE=10485760  # 10MB in bytes
UPLOAD_DIRECTORY=./uploads
CACHE_DIRECTORY=./cache

# CORS Configuration
CORS_ORIGINS=["http://localhost:3000", "http://localhost:5173"]

# Server Configuration
HOST=0.0.0.0
PORT=8000
DEBUG=true

# Security
SECRET_KEY=your_secret_key_here_for_session_management
```

## Setup Instructions

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Create the `.env` file with the variables above

4. Start the development server:
   ```bash
   npm run dev
   ```

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Create the `.env` file with the variables above

5. Start the FastAPI server:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## API Key Setup

### Getting an Anthropic API Key

1. Sign up at [Anthropic](https://www.anthropic.com/)
2. Navigate to your API keys section
3. Create a new API key
4. Copy the key and add it to your backend `.env` file

### Important Security Notes

- Never commit `.env` files to version control
- Keep your API keys secure and private
- Use different API keys for development and production
- Consider using environment-specific configuration files

## Development URLs

- Frontend: http://localhost:5173 (Vite default)
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs (Swagger UI)
- Alternative API Docs: http://localhost:8000/redoc

## Testing the Setup

1. Start both frontend and backend servers
2. Navigate to http://localhost:5173
3. Check that the API status indicator shows "Connected"
4. Try uploading a small PDF file in the training section

## Troubleshooting

### Common Issues

1. **CORS Errors**: Make sure the frontend URL is included in `CORS_ORIGINS`
2. **API Connection Failed**: Verify the backend is running and the API URL is correct
3. **File Upload Errors**: Check file size limits and upload directory permissions
4. **Anthropic API Errors**: Verify your API key is correct and has sufficient credits

### Logs and Debugging

- Frontend: Check browser console for errors
- Backend: Check terminal output where uvicorn is running
- Network: Use browser dev tools Network tab to inspect API calls 