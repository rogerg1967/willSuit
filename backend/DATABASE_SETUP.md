# Database Setup Guide

This guide explains how to set up and use the PostgreSQL database integration for the AI Document Analyzer.

## Features

The database integration provides:

- **File Metadata Storage**: Track all uploaded files with metadata, paths, and Anthropic file IDs
- **Chat Context Persistence**: Store all conversation history and API interactions
- **Training Session Management**: Track training sessions and associated files
- **API Usage Logging**: Monitor token usage and costs
- **Automatic Cleanup**: Delete files from Anthropic when training is reset

## Prerequisites

1. **PostgreSQL**: Install PostgreSQL (version 12 or higher)
2. **Python Dependencies**: All required packages are listed in `pyproject.toml`

## Database Setup

### 1. Install PostgreSQL

#### On Ubuntu/Debian:
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib
```

#### On macOS (using Homebrew):
```bash
brew install postgresql
brew services start postgresql
```

#### On Windows:
Download and install from [PostgreSQL Official Website](https://www.postgresql.org/download/windows/)

### 2. Create Database and User

Connect to PostgreSQL as the postgres user:
```bash
sudo -u postgres psql
```

Create database and user:
```sql
CREATE DATABASE ai_document_analyzer;
CREATE USER ai_user WITH PASSWORD 'your_secure_password';
GRANT ALL PRIVILEGES ON DATABASE ai_document_analyzer TO ai_user;
\q
```

### 3. Configure Database Connection

#### Option A: Environment Variable (Recommended)
```bash
export DATABASE_URL='postgresql+asyncpg://ai_user:your_secure_password@localhost/ai_document_analyzer'
```

#### Option B: Update Settings File
Edit `app/config/settings.py`:
```python
database_url: str = "postgresql+asyncpg://ai_user:your_secure_password@localhost/ai_document_analyzer"
```

### 4. Install Dependencies

```bash
# Install dependencies
uv sync

# Or if using pip
pip install -r requirements.txt
```

### 5. Initialize Database

Run the database setup script:
```bash
python setup_database.py
```

## Database Schema

### Tables Created

1. **file_metadata**: Stores uploaded file information
   - Tracks local file paths and Anthropic file IDs
   - Supports soft deletion
   - Metadata and status tracking

2. **training_sessions**: Manages training sessions
   - Links to training files (sample, reference, template)
   - Tracks training status and results
   - Stores training context

3. **chat_contexts**: Stores conversation contexts
   - Links to files and training sessions
   - Contextual data storage

4. **conversation_messages**: Individual chat messages
   - Message content and metadata
   - Token usage tracking
   - Performance metrics

5. **api_usage_logs**: API usage statistics
   - Token consumption
   - Cost tracking
   - Model usage

## Using Database Migrations

### Generate Migration (After Model Changes)
```bash
alembic revision --autogenerate -m "Add new feature"
```

### Run Migrations
```bash
alembic upgrade head
```

### Check Migration Status
```bash
alembic current
```

## Configuration Options

### Database Settings

In `app/config/settings.py`:

```python
# Database Configuration
database_url: str = "postgresql+asyncpg://user:password@localhost/ai_document_analyzer"
database_echo: bool = False  # Set to True for SQL query logging
```

### Environment Variables

```bash
# Database connection
export DATABASE_URL='postgresql+asyncpg://user:password@localhost/database_name'

# Enable SQL query logging (optional)
export DATABASE_ECHO=true
```

## Key Features

### 1. File Metadata Management

- **Automatic Storage**: Files are automatically stored in database when uploaded
- **Anthropic Integration**: Tracks Anthropic file IDs for cleanup
- **Soft Deletion**: Files are marked as deleted, not physically removed
- **Metadata Tracking**: Stores file size, type, paths, and custom metadata

### 2. Chat Context Persistence

- **Session Tracking**: All chat sessions are stored with context
- **Message History**: Complete conversation history with metadata
- **Token Usage**: API usage statistics and costs
- **Context Linking**: Links conversations to files and training sessions

### 3. Training Session Management

- **Session Tracking**: Tracks training sessions with status
- **File Linking**: Links training files to sessions
- **Context Caching**: Stores training context for reuse
- **Status Management**: Tracks training progress and results

### 4. Automatic Cleanup

When training is reset:
- All files are soft-deleted in database
- Files are deleted from Anthropic Files API
- Chat contexts are deactivated
- Training sessions are preserved for audit

## Monitoring and Maintenance

### Database Statistics

Get current database stats:
```python
from app.services.database_service import get_database_service

db_service = get_database_service()
stats = await db_service.get_database_stats()
print(stats)
```

### Cleanup Operations

Reset all training data:
```python
from app.services.database_service import get_database_service

db_service = get_database_service()
anthropic_files = await db_service.cleanup_training_reset()
# Returns list of Anthropic file IDs that were cleaned up
```

## Troubleshooting

### Common Issues

1. **Connection Refused**
   - Check PostgreSQL is running: `sudo systemctl status postgresql`
   - Verify database exists: `psql -U ai_user -d ai_document_analyzer`

2. **Authentication Failed**
   - Check username/password in DATABASE_URL
   - Verify user has access to database

3. **Table Not Found**
   - Run setup script: `python setup_database.py`
   - Check migrations: `alembic current`

4. **Import Errors**
   - Ensure all dependencies installed: `uv sync`
   - Check Python path in scripts

### Database Performance

For better performance with large datasets:

1. **Indexing**: The schema includes indexes on frequently queried fields
2. **Connection Pooling**: Configured with appropriate pool sizes
3. **Query Optimization**: Uses async SQLAlchemy for better performance

### Backup and Recovery

#### Create Backup
```bash
pg_dump -U ai_user -h localhost ai_document_analyzer > backup.sql
```

#### Restore Backup
```bash
psql -U ai_user -h localhost ai_document_analyzer < backup.sql
```

## Development

### Running Tests

```bash
# Run database tests
pytest tests/test_database.py

# Run integration tests
pytest tests/test_integration.py
```

### Database Console

Access database directly:
```bash
psql -U ai_user -d ai_document_analyzer
```

### Useful Queries

```sql
-- Check file metadata
SELECT * FROM file_metadata WHERE is_active = true;

-- Check recent chat contexts
SELECT * FROM chat_contexts ORDER BY created_at DESC LIMIT 10;

-- Check API usage
SELECT operation_type, SUM(input_tokens), SUM(output_tokens) 
FROM api_usage_logs 
GROUP BY operation_type;
```

## Security Considerations

1. **Database Credentials**: Store in environment variables, not code
2. **Connection Security**: Use SSL for production databases
3. **User Permissions**: Create database users with minimal required permissions
4. **Data Privacy**: Implement data retention policies as needed

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review database logs
3. Verify configuration settings
4. Check PostgreSQL status and logs 