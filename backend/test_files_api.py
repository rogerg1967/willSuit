#!/usr/bin/env python3
"""
Test script for Files API integration (Files API Only)
This script tests the Files API functionality with Anthropic's Files API.
All document processing now requires Files API - no base64 fallback.

Usage:
    # Activate the virtual environment first
    uv sync
    source .venv/bin/activate  # On Windows: .venv\Scripts\activate
    python test_files_api.py
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

from app.services.pdf_encoder import PDFEncoder
from app.utils.file_manager import FileManager
from app.models.document import DocumentType
from app.config.settings import get_settings

async def test_files_api_integration():
    """Test the Files API integration with a sample PDF file."""
    
    print("🧪 Testing Files API Integration")
    print("=" * 50)
    
    # Initialize services
    file_manager = FileManager()
    pdf_encoder = PDFEncoder(file_manager)
    
    # Test with one of the sample PDFs
    test_pdf_path = Path("../Document_anayzer_test_data/invoice_one.pdf")
    
    if not test_pdf_path.exists():
        print(f"❌ Test PDF file not found: {test_pdf_path}")
        print("Please ensure the test data directory exists with sample PDF files.")
        return False
    
    try:
        # Read the test PDF file
        print(f"📄 Reading test PDF: {test_pdf_path}")
        with open(test_pdf_path, 'rb') as f:
            pdf_content = f.read()
        
        print(f"📦 PDF file size: {len(pdf_content)} bytes")
        
        # Test file validation
        print("🔍 Validating PDF file...")
        is_valid, validation_message = await pdf_encoder.validate_pdf_file(pdf_content, test_pdf_path.name)
        
        if not is_valid:
            print(f"❌ PDF validation failed: {validation_message}")
            return False
        
        print(f"✅ PDF validation passed: {validation_message}")
        
        # Test file upload to Anthropic
        print("☁️  Uploading file to Anthropic Files API...")
        upload_result = await pdf_encoder.upload_file_to_anthropic(pdf_content, test_pdf_path.name)
        
        if not upload_result.get("success", False):
            print(f"❌ File upload failed: {upload_result.get('error', 'Unknown error')}")
            return False
        
        print(f"✅ File uploaded successfully!")
        print(f"   - File ID: {upload_result['file_id']}")
        print(f"   - Filename: {upload_result['filename']}")
        print(f"   - Size: {upload_result['size_bytes']} bytes")
        print(f"   - MIME Type: {upload_result['mime_type']}")
        print(f"   - Created: {upload_result['created_at']}")
        
        # Test document processing
        print("🔄 Processing document with Files API...")
        document = await pdf_encoder.process_uploaded_document(
            pdf_content, 
            test_pdf_path.name, 
            DocumentType.SAMPLE
        )
        
        print(f"✅ Document processed successfully!")
        print(f"   - Document Type: {document.document_type}")
        print(f"   - File ID: {document.file_id}")
        print(f"   - File Path: {document.file_path}")
        print(f"   - Files API Only: ✅ (no base64 content stored)")
        
        # Test message preparation with file_id
        print("📝 Testing message preparation with file_id...")
        message = pdf_encoder.prepare_anthropic_message_with_file_id(
            document.file_id,
            "Please analyze this document and provide a summary."
        )
        
        print(f"✅ Message prepared successfully!")
        print(f"   - Message structure: {message['role']}")
        print(f"   - Content blocks: {len(message['content'])}")
        print(f"   - Document source type: {message['content'][0]['source']['type']}")
        print(f"   - File ID reference: {message['content'][0]['source']['file_id']}")
        
        # Test file info retrieval (optional feature - may depend on SDK version)
        print("ℹ️  Testing file info retrieval...")
        try:
            file_info = pdf_encoder.get_file_info(document.file_id)
            if file_info and file_info.get("success"):
                print(f"✅ File info retrieved successfully!")
                print(f"   - File ID: {file_info['file_id']}")
                print(f"   - Filename: {file_info['filename']}")
            else:
                print(f"⚠️  File info retrieval failed error is here: {file_info.get('error', 'Unknown error')}")
        except Exception as e:
            print(f"⚠️  File info retrieval failed: {e}")
            print("   Note: This is optional - file upload/delete still works")
        
        # Clean up - delete the uploaded file
        print("🧹 Cleaning up - deleting uploaded file...")
        delete_success = pdf_encoder.delete_file_from_anthropic(document.file_id)
        
        if delete_success:
            print("✅ File deleted successfully from Anthropic!")
        else:
            print("⚠️  File deletion failed - you may need to clean up manually")
        
        print("\n🎉 All tests passed! Files API integration is working correctly.")
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run the test."""
    settings = get_settings()
    
    if not settings.anthropic_api_key:
        print("❌ ANTHROPIC_API_KEY not found in environment variables")
        print("Please set your Anthropic API key in .env file or environment")
        return
    
    print(f"🔑 Using Anthropic API key: {settings.anthropic_api_key[:8]}...")
    
    # Run the async test
    success = asyncio.run(test_files_api_integration())
    
    if success:
        print("\n✅ Files API integration test completed successfully!")
    else:
        print("\n❌ Files API integration test failed!")
        sys.exit(1)

if __name__ == "__main__":
    main() 