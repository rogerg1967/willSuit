#!/usr/bin/env python3
"""
Database setup script for AI Document Analyzer

This script creates the database tables and initializes the database schema.
Run this script after setting up your PostgreSQL database.

Usage:
    python setup_database.py
"""

import asyncio
import sys
import os
from pathlib import Path

# Add the app directory to the Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.config.database import init_database, engine, Base
from app.config.settings import get_settings
from app.models.database import FileMetadata, ChatContext, ConversationMessage, TrainingSession, ApiUsageLog

async def create_database_tables():
    """Create all database tables."""
    print("🔧 Setting up database tables...")
    
    settings = get_settings()
    print(f"📊 Database URL: {settings.database_url}")
    
    try:
        # Create all tables
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        print("✅ Database tables created successfully!")
        
        # Test database connection
        await test_database_connection()
        
    except Exception as e:
        print(f"❌ Error creating database tables: {e}")
        print("\nPlease ensure:")
        print("1. PostgreSQL is running")
        print("2. Database exists")
        print("3. Database URL is correct in settings")
        print("4. User has necessary permissions")
        sys.exit(1)

async def test_database_connection():
    """Test database connection."""
    try:
        from app.services.database_service import get_database_service
        
        db_service = get_database_service()
        stats = await db_service.get_database_stats()
        
        print("✅ Database connection test successful!")
        print(f"📊 Database stats: {stats}")
        
    except Exception as e:
        print(f"⚠️  Database connection test failed: {e}")

def print_setup_instructions():
    """Print database setup instructions."""
    print("\n" + "="*60)
    print("🚀 AI Document Analyzer Database Setup")
    print("="*60)
    print()
    print("Before running this script, ensure you have:")
    print("1. PostgreSQL installed and running")
    print("2. Created a database named 'ai_document_analyzer'")
    print("3. Set the DATABASE_URL environment variable or updated settings.py")
    print()
    print("Example PostgreSQL setup:")
    print("  sudo -u postgres psql")
    print("  CREATE DATABASE ai_document_analyzer;")
    print("  CREATE USER ai_user WITH PASSWORD 'your_password';")
    print("  GRANT ALL PRIVILEGES ON DATABASE ai_document_analyzer TO ai_user;")
    print("  \\q")
    print()
    print("Environment variable:")
    print("  export DATABASE_URL='postgresql+asyncpg://ai_user:your_password@localhost/ai_document_analyzer'")
    print()
    print("="*60)
    print()

async def main():
    """Main setup function."""
    print_setup_instructions()
    
    # Check if user wants to proceed
    try:
        response = input("Do you want to continue with database setup? (y/N): ")
        if response.lower() not in ['y', 'yes']:
            print("Setup cancelled.")
            return
    except KeyboardInterrupt:
        print("\nSetup cancelled.")
        return
    
    # Create database tables
    await create_database_tables()
    
    print("\n🎉 Database setup completed successfully!")
    print("You can now start the application with: python -m app.main")
    print("Or use: uvicorn app.main:app --reload")

if __name__ == "__main__":
    asyncio.run(main()) 