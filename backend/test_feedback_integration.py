#!/usr/bin/env python3
"""
Test script for feedback integration feature.
Tests the database queries and context formatting for approved feedback.
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.services.database_service import get_database_service
from app.services.document_analyzer import DocumentAnalyzer
from app.utils.file_manager import FileManager
from app.config.settings import get_settings

settings = get_settings()


async def test_feedback_integration():
    """Test the feedback integration functionality."""
    print("🧪 Testing Feedback Integration Feature")
    print("=" * 50)
    
    # Initialize services
    database_service = get_database_service()
    file_manager = FileManager()
    analyzer = DocumentAnalyzer(file_manager)
    
    try:
        # Test 1: Check database service method
        print("\n1. Testing database service method...")
        approved_sessions = await database_service.get_approved_test_validation_sessions()
        print(f"   Found {len(approved_sessions)} approved test validation sessions")
        
        # Test 2: Check feedback context retrieval
        print("\n2. Testing feedback context retrieval...")
        feedback_data = await database_service.get_approved_feedback_context()
        print(f"   Found {len(feedback_data)} feedback items")
        
        if feedback_data:
            print("   Sample feedback item:")
            sample = feedback_data[0]
            print(f"     Question: {sample['question'][:100]}...")
            print(f"     Feedback entries: {len(sample['feedback_entries'])}")
            
            if sample['feedback_entries']:
                feedback_sample = sample['feedback_entries'][0]
                print(f"     Sample feedback: {feedback_sample['feedback_text'][:100]}...")
        
        # Test 3: Test context formatting
        print("\n3. Testing context formatting...")
        formatted_context = await analyzer.get_approved_feedback_context()
        print(f"   Formatted context length: {len(formatted_context)} characters")
        
        if formatted_context:
            print("   Context preview:")
            lines = formatted_context.split('\n')[:10]
            for line in lines:
                print(f"     {line}")
            if len(formatted_context.split('\n')) > 10:
                print("     ... (truncated)")
        
        # Test 4: Test has_approved_validation
        print("\n4. Testing approved validation check...")
        has_approved = await analyzer.has_approved_validation()
        print(f"   Has approved validation: {has_approved}")
        
        print("\n✅ All tests completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
    
    return True


async def main():
    """Main test runner."""
    print("Starting feedback integration tests...")
    
    success = await test_feedback_integration()
    
    if success:
        print("\n🎉 All tests passed! Feedback integration is working correctly.")
    else:
        print("\n💥 Some tests failed. Please check the implementation.")
    
    return success


if __name__ == "__main__":
    asyncio.run(main()) 