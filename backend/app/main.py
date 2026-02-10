from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import uvicorn
import os
from pathlib import Path

from app.config.settings import get_settings
from app.config.database import init_database, close_database
from app.routes import documents, analysis, chat
from app.dependencies import get_analyzer
from app.utils.context_logger import init_context_logger

# Create FastAPI app
app = FastAPI(
    title="AI-Powered PDF Document Analyzer",
    description="A comprehensive tool for analyzing PDF documents with reference-based question answering using Anthropic Claude",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    debug=get_settings().debug
)

# Get settings
settings = get_settings()

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Include routers FIRST (before static files)
app.include_router(documents.router)
app.include_router(analysis.router)
app.include_router(chat.router)

@app.get("/info")
async def root():
    #Root endpoint with API information.
    return {
        "message": "AI-Powered PDF Document Analyzer API",
        "version": "1.0.0",
        "docs": "/docs",
        "training_endpoint": "/api/training",
        "analysis_endpoint": "/api/analysis"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "pdf-analyzer-api",
        "version": "1.0.0"
    }

# Mount static files from the app/static directory AFTER routers
static_dir = Path(__file__).parent / "static"
if static_dir.exists():
    print(f"✅ Static directory: {static_dir.absolute()}")
    app.mount("/", StaticFiles(directory=str(static_dir), html=True), name="static")


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup."""
    # Create directories if they don't exist
    upload_dir = Path(settings.upload_directory)
    cache_dir = Path(settings.cache_directory)
    log_dir = Path(settings.log_directory)
    
    upload_dir.mkdir(exist_ok=True)
    cache_dir.mkdir(exist_ok=True)
    log_dir.mkdir(exist_ok=True)
    
    print(f"✅ Upload directory: {upload_dir.absolute()}")
    print(f"✅ Cache directory: {cache_dir.absolute()}")
    print(f"✅ Log directory: {log_dir.absolute()}")
    print("🚀 AI-Powered PDF Document Analyzer API is starting up...")
    
    # Initialize context logger
    if settings.enable_context_logging:
        context_logger = init_context_logger(str(log_dir))
        context_logger.log_system_event('application_startup', {
            'app_name': settings.app_name,
            'debug_mode': settings.debug,
            'anthropic_model': settings.anthropic_model,
            'upload_directory': str(upload_dir),
            'cache_directory': str(cache_dir),
            'log_directory': str(log_dir),
            'context_logging_enabled': settings.enable_context_logging
        })
        print(f"✅ Context logging initialized: {log_dir.absolute()}")
    
    # Initialize database
    print("🔧 Initializing database...")
    try:
        await init_database()
        print("✅ Database initialized")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        print("⚠️  Application will continue but database features may not work")
    
    # Initialize shared document analyzer
    print("🔧 Initializing shared document analyzer...")
    analyzer = get_analyzer()
    await analyzer.initialize()
    print("✅ Document analyzer initialized")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on application shutdown."""
    print("🛑 AI-Powered PDF Document Analyzer API is shutting down...")
    
    # Close database connections
    try:
        await close_database()
        print("✅ Database connections closed")
    except Exception as e:
        print(f"⚠️  Error closing database connections: {e}")
    
    # Log shutdown event if context logging is enabled
    if settings.enable_context_logging:
        from app.utils.context_logger import get_context_logger
        context_logger = get_context_logger()
        context_logger.log_system_event('application_shutdown', {
            'app_name': settings.app_name
        })


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={
            "detail": f"Internal server error: {str(exc)}",
            "type": "internal_server_error"
        }
    )


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    ) 