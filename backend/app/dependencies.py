from typing import Optional
from app.services.document_analyzer import DocumentAnalyzer
from app.utils.file_manager import get_file_manager

# Global analyzer instance shared across all modules
_analyzer: Optional[DocumentAnalyzer] = None


def get_analyzer() -> DocumentAnalyzer:
    """Get the shared DocumentAnalyzer instance."""
    global _analyzer
    if _analyzer is None:
        file_manager = get_file_manager()
        _analyzer = DocumentAnalyzer(file_manager)
    return _analyzer


async def initialize_analyzer():
    """Initialize the analyzer during application startup."""
    analyzer = get_analyzer()
    await analyzer.initialize()


def reset_analyzer():
    """Reset the analyzer instance (for testing purposes)."""
    global _analyzer
    _analyzer = None 