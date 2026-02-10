# Test Validation Sessions - Database Integration

This document explains the new efficient database-based system for storing and tracking test validation sessions.

## Overview

The test validation session system has been upgraded from in-memory storage to a robust database-based solution that provides:

- **Persistent storage** - Test sessions survive server restarts
- **Historical tracking** - Complete audit trail of all test sessions
- **Feedback management** - Comprehensive feedback tracking and processing
- **Performance analytics** - Statistics and metrics for validation quality
- **Scalability** - Support for multiple concurrent test sessions

## Database Schema

### Core Tables

#### 1. `test_validation_sessions`
Stores main test validation session information:

```sql
- id (Primary Key)
- session_uuid (Unique identifier)
- session_name
- status (processing, completed, failed, approved, needs_improvement)
- test_document_id (Foreign Key to file_metadata)
- training_session_id (Foreign Key to training_sessions)
- test_document_filename
- expected_answers (JSON)
- total_questions
- overall_accuracy
- processing_time
- validation_status (pending, in_review, approved, needs_improvement)
- validation_approved (Boolean)
- feedback_applied (Boolean)
- approved_by
- approval_notes
- approved_at
- progress_percentage
- session_metadata (JSON)
- created_at, started_at, completed_at, updated_at
```

#### 2. `test_question_answers`
Stores individual questions and AI-generated answers:

```sql
- id (Primary Key)
- question_uuid (Unique identifier)
- test_session_id (Foreign Key)
- question_number
- question (Text)
- ai_answer (Text)
- expected_answer (Text, nullable)
- confidence (Float)
- accuracy_score (Float)
- feedback_provided (Boolean)
- current_feedback_round
- source_context (Text)
- question_metadata (JSON)
- created_at, updated_at
```

#### 3. `test_feedback_entries`
Stores all feedback provided on test answers:

```sql
- id (Primary Key)
- feedback_uuid (Unique identifier)
- question_answer_id (Foreign Key)
- feedback_text (Text)
- suggested_answer (Text, nullable)
- improvement_priority (low, medium, high, critical)
- feedback_round
- provided_by
- is_processed (Boolean)
- processing_notes (Text)
- feedback_metadata (JSON)
- created_at, processed_at
```

## API Endpoints

### Core Test Validation Endpoints

#### Upload Test Document
```
POST /api/training/test-document
Content-Type: multipart/form-data

Parameters:
- file: PDF file for testing
- expected_answers: JSON string with expected answers (optional)

Response: TestValidationStatus
```

#### Get Test Status
```
GET /api/training/test-status/{test_session_id}

Response: TestValidationStatus with current progress
```

#### Get Test Results
```
GET /api/training/test-results/{test_session_id}

Response: TestResult with detailed questions/answers
```

#### Provide Feedback
```
POST /api/training/provide-feedback

Body: {
  "test_session_id": "uuid",
  "question_number": 1,
  "feedback_text": "Answer needs more detail",
  "suggested_answer": "Improved answer text",
  "improvement_priority": "medium"
}

Response: FeedbackResponse
```

#### Approve/Reject Validation
```
POST /api/training/approve-validation

Body: {
  "test_session_id": "uuid",
  "approved": true,
  "feedback_notes": "All answers look good"
}

Response: TestValidationStatus
```

### New Management Endpoints

#### List Test Sessions
```
GET /api/training/test-sessions?limit=50&offset=0&status_filter=completed

Query Parameters:
- limit: Number of sessions to return (default: 50)
- offset: Pagination offset (default: 0)
- status_filter: Filter by status (optional)
- validation_status_filter: Filter by validation status (optional)

Response: List of test sessions with metadata
```

#### Get Test Statistics
```
GET /api/training/test-statistics

Response: {
  "total_sessions": 25,
  "session_status": {
    "completed": 20,
    "failed": 2,
    "processing": 3
  },
  "validation_status": {
    "approved": 15,
    "pending_review": 8,
    "needs_improvement": 2
  },
  "performance_metrics": {
    "average_accuracy": 0.875,
    "average_processing_time": 3.2
  },
  "approval_rate": 75.0,
  "completion_rate": 80.0
}
```

#### Get Session Details
```
GET /api/training/test-session-details/{test_session_id}?include_feedback=true

Response: Complete session information including:
- Session metadata
- All questions and answers
- Feedback history
- Performance metrics
```

#### Delete Test Session
```
DELETE /api/training/test-session/{test_session_id}

Response: Confirmation of deletion
```

## Usage Examples

### Basic Test Validation Flow

1. **Upload Test Document**
```bash
curl -X POST "http://localhost:8000/api/training/test-document" \
  -F "file=@test_invoice.pdf" \
  -F 'expected_answers=[{"question_number": 1, "answer": "INV-12345"}]'
```

2. **Monitor Progress**
```bash
curl "http://localhost:8000/api/training/test-status/{session_id}"
```

3. **Review Results**
```bash
curl "http://localhost:8000/api/training/test-results/{session_id}"
```

4. **Provide Feedback** (if needed)
```bash
curl -X POST "http://localhost:8000/api/training/provide-feedback" \
  -H "Content-Type: application/json" \
  -d '{
    "test_session_id": "{session_id}",
    "question_number": 1,
    "feedback_text": "Answer should include currency symbol",
    "improvement_priority": "medium"
  }'
```

5. **Approve Validation**
```bash
curl -X POST "http://localhost:8000/api/training/approve-validation" \
  -H "Content-Type: application/json" \
  -d '{
    "test_session_id": "{session_id}",
    "approved": true,
    "feedback_notes": "All answers are accurate"
  }'
```

### Session Management

1. **List All Sessions**
```bash
curl "http://localhost:8000/api/training/test-sessions"
```

2. **Filter Approved Sessions**
```bash
curl "http://localhost:8000/api/training/test-sessions?validation_status_filter=approved"
```

3. **Get Statistics**
```bash
curl "http://localhost:8000/api/training/test-statistics"
```

4. **Get Detailed Session Info**
```bash
curl "http://localhost:8000/api/training/test-session-details/{session_id}"
```

## Database Service Methods

The `DatabaseService` class provides comprehensive methods for test validation session management:

### Session Operations
- `create_test_validation_session()` - Create new session
- `update_test_validation_session()` - Update session properties
- `get_test_validation_session()` - Retrieve session with optional relations
- `get_test_validation_sessions()` - List sessions with filtering
- `get_approved_test_validation_sessions()` - Get approved sessions only
- `delete_test_validation_session()` - Remove session and related data

### Question/Answer Operations
- `create_test_question_answer()` - Store Q&A pair
- `update_test_question_answer()` - Modify existing Q&A
- `get_test_questions_by_session()` - Get all questions for session

### Feedback Operations
- `create_test_feedback_entry()` - Store feedback
- `get_feedback_by_question()` - Get feedback for specific question
- `mark_feedback_processed()` - Mark feedback as processed

## Integration with Document Analyzer

The `DocumentAnalyzer` service has been updated to use database persistence:

- **Session Creation**: Automatically creates database records for new test sessions
- **Progress Tracking**: Updates database with real-time progress information
- **Result Storage**: Stores all questions, answers, and metrics in database
- **Feedback Processing**: Manages feedback workflow through database operations
- **Status Management**: Tracks session lifecycle states in database

## Benefits of Database Integration

### 1. **Persistence**
- Test sessions survive server restarts
- No data loss during deployments
- Historical data preservation

### 2. **Scalability**
- Support for multiple concurrent test sessions
- Efficient querying and filtering
- Pagination for large datasets

### 3. **Analytics**
- Performance metrics and statistics
- Trend analysis over time
- Quality assessment capabilities

### 4. **Audit Trail**
- Complete history of all test sessions
- Feedback tracking and versioning
- User action logging

### 5. **Data Integrity**
- ACID transactions ensure consistency
- Foreign key constraints maintain relationships
- Cascade deletes handle cleanup automatically

## Testing

Run the included test script to verify the database integration:

```bash
cd backend
uv run python test_validation_sessions.py
```

This script tests:
- Session creation and updates
- Question/answer storage
- Feedback management
- Data retrieval and filtering
- Cleanup operations

## Migration

The database migration has been applied automatically. If you need to reapply:

```bash
cd backend
uv run alembic upgrade head
```

## Performance Considerations

### Database Indexes
The following indexes are automatically created:
- `session_uuid` (unique)
- `question_uuid` (unique)
- `feedback_uuid` (unique)
- `test_session_id` (foreign key)
- `question_answer_id` (foreign key)

### Optimization Tips
1. Use pagination for large result sets
2. Apply status filters to reduce query scope
3. Use `include_questions=False` when full details aren't needed
4. Regularly clean up old test sessions if storage is a concern

## Troubleshooting

### Common Issues

1. **Session Not Found**
   - Verify session UUID is correct
   - Check if session was deleted

2. **Database Connection Errors**
   - Ensure database is running
   - Check connection settings in `.env`

3. **Migration Issues**
   - Run `uv run alembic upgrade head`
   - Check alembic version table

4. **Performance Issues**
   - Add database indexes if needed
   - Use appropriate pagination
   - Consider archiving old sessions

### Logging
Database operations are logged with INFO level. Enable debug logging for detailed SQL queries:

```python
import logging
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
```

## Future Enhancements

Potential improvements for the test validation system:

1. **Advanced Analytics**: More sophisticated performance metrics
2. **Batch Operations**: Process multiple test documents at once
3. **Automated Testing**: Scheduled validation runs
4. **Export Capabilities**: Export test results to various formats
5. **User Management**: Multi-user feedback and approval workflows
6. **Integration Testing**: Compare results across different model versions 