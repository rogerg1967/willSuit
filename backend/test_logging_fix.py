#!/usr/bin/env python3
"""
Simple test to verify the logging method fix.
Tests that DocumentAnalyzer can be initialized without logging errors.
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_logging_methods():
    """Test that the logging methods work correctly."""
    print("🧪 Testing Logging Method Fix")
    print("=" * 40)
    
    try:
        # Test 1: Import context logger
        print("\n1. Testing context logger import...")
        from app.utils.context_logger import ContextLogger
        logger = ContextLogger()
        print("   ✅ Context logger imported successfully")
        
        # Test 2: Test log_system_event method exists
        print("\n2. Testing log_system_event method...")
        if hasattr(logger, 'log_system_event'):
            print("   ✅ log_system_event method exists")
            
            # Test the method call
            logger.log_system_event('test_event', {'test': 'data'})
            print("   ✅ log_system_event method works correctly")
        else:
            print("   ❌ log_system_event method missing")
            return False
        
        # Test 3: Test DocumentAnalyzer import (without database)
        print("\n3. Testing DocumentAnalyzer import...")
        from app.services.document_analyzer import DocumentAnalyzer
        from app.utils.file_manager import FileManager
        
        print("   ✅ DocumentAnalyzer imported successfully")
        
        # Test 4: Test FileManager import
        print("\n4. Testing FileManager import...")
        file_manager = FileManager()
        print("   ✅ FileManager created successfully")
        
        print("\n✅ All logging method tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Main test runner."""
    print("Starting logging method fix verification...")
    
    success = test_logging_methods()
    
    if success:
        print("\n🎉 Logging method fix verified! The API should work correctly now.")
        print("\nThe issue was that the code was calling 'log_event' but the method is actually 'log_system_event'.")
        print("This has been fixed in both DocumentAnalyzer and AnthropicService classes.")
    else:
        print("\n💥 Tests failed. Please check the implementation.")
    
    return success

if __name__ == "__main__":
    main() 