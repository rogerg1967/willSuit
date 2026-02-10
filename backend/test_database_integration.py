#!/usr/bin/env python3
"""
Test script for database integration

This script tests the database integration features including:
- File metadata storage
- Chat context persistence
- Training session management
- Cleanup operations
"""

import asyncio
import sys
from pathlib import Path
from datetime import datetime

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.database_service import get_database_service
from app.models.document import DocumentType
from app.config.database import init_database

async def test_database_integration():
    """Test all database integration features."""
    print("🧪 Testing Database Integration")
    print("=" * 50)
    
    # Initialize database
    try:
        await init_database()
        print("✅ Database initialized successfully")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False
    
    db_service = get_database_service()
    
    # Test 1: File metadata operations
    print("\n🔍 Testing File Metadata Operations...")
    
    try:
        # Create file metadata
        file_metadata = await db_service.create_file_metadata(
            filename="test_document.pdf",
            original_filename="original_test.pdf",
            file_size=1024,
            content_type="application/pdf",
            document_type=DocumentType.SAMPLE,
            local_file_path="/uploads/test_document.pdf",
            metadata={"test": True}
        )
        print(f"✅ Created file metadata: {file_metadata.file_uuid}")
        
        # Update with Anthropic info
        updated_file = await db_service.update_file_anthropic_info(
            file_metadata.file_uuid,
            "anthropic_file_123",
            datetime.utcnow()
        )
        print(f"✅ Updated with Anthropic info: {updated_file.anthropic_file_id}")
        
        # Get file metadata
        retrieved_file = await db_service.get_file_metadata(file_metadata.file_uuid)
        print(f"✅ Retrieved file metadata: {retrieved_file.filename}")
        
        # Get files by type
        sample_files = await db_service.get_files_by_type(DocumentType.SAMPLE)
        print(f"✅ Found {len(sample_files)} sample files")
        
    except Exception as e:
        print(f"❌ File metadata test failed: {e}")
        return False
    
    # Test 2: Training session operations
    print("\n🎯 Testing Training Session Operations...")
    
    try:
        # Create training session
        training_session = await db_service.create_training_session(
            session_name="Test Training Session",
            sample_file_id=file_metadata.id
        )
        print(f"✅ Created training session: {training_session.session_uuid}")
        
        # Update training session status
        updated_session = await db_service.update_training_session_status(
            training_session.session_uuid,
            "completed",
            is_successful=True,
            training_context="Test training context"
        )
        print(f"✅ Updated training session status: {updated_session.status}")
        
        # Get active training session
        active_session = await db_service.get_active_training_session()
        if active_session:
            print(f"✅ Found active training session: {active_session.session_uuid}")
        
    except Exception as e:
        print(f"❌ Training session test failed: {e}")
        return False
    
    # Test 3: Chat context operations
    print("\n💬 Testing Chat Context Operations...")
    
    try:
        # Create chat context
        chat_context = await db_service.create_chat_context(
            session_id="test_session_123",
            context_type="test_conversation",
            file_metadata_id=file_metadata.id,
            training_session_id=training_session.id,
            context_data={"test": "data"}
        )
        print(f"✅ Created chat context: {chat_context.context_uuid}")
        
        # Add conversation messages
        message1 = await db_service.add_conversation_message(
            chat_context_id=chat_context.id,
            role="user",
            content="Test user message",
            sequence_number=1,
            message_type="test"
        )
        print(f"✅ Added user message: {message1.message_uuid}")
        
        message2 = await db_service.add_conversation_message(
            chat_context_id=chat_context.id,
            role="assistant",
            content="Test assistant response",
            sequence_number=2,
            message_type="test",
            model_used="claude-3-sonnet",
            token_usage={"input_tokens": 100, "output_tokens": 50}
        )
        print(f"✅ Added assistant message: {message2.message_uuid}")
        
        # Get chat context by session
        retrieved_context = await db_service.get_chat_context_by_session("test_session_123")
        print(f"✅ Retrieved chat context: {retrieved_context.context_uuid}")
        
        # Get conversation messages
        messages = await db_service.get_conversation_messages(chat_context.id)
        print(f"✅ Found {len(messages)} conversation messages")
        
    except Exception as e:
        print(f"❌ Chat context test failed: {e}")
        return False
    
    # Test 4: API usage logging
    print("\n📊 Testing API Usage Logging...")
    
    try:
        # Log API usage
        usage_log = await db_service.log_api_usage(
            session_id="test_session_123",
            operation_type="test_operation",
            input_tokens=100,
            output_tokens=50,
            model_used="claude-3-sonnet"
        )
        print(f"✅ Logged API usage: {usage_log.id}")
        
    except Exception as e:
        print(f"❌ API usage logging test failed: {e}")
        return False
    
    # Test 5: Database statistics
    print("\n📈 Testing Database Statistics...")
    
    try:
        stats = await db_service.get_database_stats()
        print(f"✅ Database stats: {stats}")
        
    except Exception as e:
        print(f"❌ Database stats test failed: {e}")
        return False
    
    # Test 6: Cleanup operations
    print("\n🧹 Testing Cleanup Operations...")
    
    try:
        # Get files with Anthropic IDs before cleanup
        files_before = await db_service.get_files_with_anthropic_ids()
        print(f"✅ Found {len(files_before)} files with Anthropic IDs")
        
        # Perform cleanup
        anthropic_file_ids = await db_service.cleanup_training_reset()
        print(f"✅ Cleanup completed, found {len(anthropic_file_ids)} Anthropic files")
        
        # Check stats after cleanup
        stats_after = await db_service.get_database_stats()
        print(f"✅ Stats after cleanup: {stats_after}")
        
    except Exception as e:
        print(f"❌ Cleanup test failed: {e}")
        return False
    
    print("\n🎉 All database integration tests passed!")
    return True

async def main():
    """Main test function."""
    print("🚀 Starting Database Integration Tests")
    print("Make sure PostgreSQL is running and database is configured")
    print()
    
    success = await test_database_integration()
    
    if success:
        print("\n✅ All tests completed successfully!")
        print("The database integration is working correctly.")
    else:
        print("\n❌ Some tests failed.")
        print("Please check the error messages above.")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main()) 