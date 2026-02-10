# Context Messages Data Logging System

## Overview

The AI-Powered Document Analyzer now includes a comprehensive logging system that captures all context messages data to structured log files. This system automatically logs all interactions with the Anthropic Claude API, training processes, document analysis sessions, and system events.

## Log File Structure

The logging system creates separate log files for different types of context data:

```
logs/
├── anthropic_api_messages.log     # All API requests and responses
├── training_context.log           # Training setup and context creation
├── document_analysis.log          # Document analysis sessions
├── answer_corrections.log         # Answer corrections and regenerations
├── validation_feedback.log        # Validation and feedback data
├── system_events.log             # General system events and errors
└── api_usage_stats.log           # API usage statistics and costs
```

## Configuration

The logging system is configured in `app/config/settings.py`:

```python
# Logging Configuration
log_directory: str = "./logs"              # Directory for log files
enable_context_logging: bool = True        # Enable/disable logging
log_level: str = "INFO"                   # DEBUG, INFO, WARNING, ERROR
max_log_file_size: int = 50 * 1024 * 1024 # 50MB max file size
max_log_files: int = 10                   # Keep 10 rotated files
```

You can also configure these via environment variables:
```bash
export LOG_DIRECTORY="./logs"
export ENABLE_CONTEXT_LOGGING="true"
export LOG_LEVEL="INFO"
```

## Log Entry Format

Each log entry follows this structured format:
```
TIMESTAMP | LEVEL | LOGGER_NAME | EVENT_TYPE | JSON_DATA
```

Example:
```
2025-07-01 05:40:41 | INFO | context_logger.anthropic_api | REQUEST | {
  "session_id": "analysis_20250701_054041",
  "request_type": "document_analysis",
  "timestamp": "2025-07-01T05:40:41.071438",
  "model": "claude-sonnet-4-20250514",
  "max_tokens": 8192,
  "temperature": 0.1,
  "message_count": 4,
  "messages_summary": [...]
}
```

## What Gets Logged

### 1. Anthropic API Messages (`anthropic_api_messages.log`)
- **API Requests**: Full request details including model, tokens, temperature, message summaries
- **API Responses**: Response data, usage statistics, content previews
- **Error Responses**: Failed requests with error details

### 2. Training Context (`training_context.log`)
- **Context Creation**: Training document setup and context building
- **Training Completion**: Success/failure of training processes
- **Reference Extraction**: Question-answer extraction from reference documents

### 3. Document Analysis (`document_analysis.log`)
- **Analysis Start**: Document upload and analysis initiation
- **Analysis Progress**: Processing stages and intermediate results
- **Analysis Completion**: Final results, processing time, question counts

### 4. Answer Corrections (`answer_corrections.log`)
- **Corrections**: User feedback and answer improvements
- **Regenerations**: Answer regeneration requests
- **Improvements**: Feedback-based answer enhancements

### 5. Validation & Feedback (`validation_feedback.log`)
- **Test Validation**: Test document analysis results
- **User Feedback**: Validation approval/rejection with comments
- **Quality Metrics**: Answer quality assessments

### 6. System Events (`system_events.log`)
- **Application Lifecycle**: Startup, shutdown, initialization
- **Session Management**: Session creation, completion, errors
- **Cache Operations**: Training cache save/load operations
- **Configuration**: Settings and environment information

### 7. API Usage Statistics (`api_usage_stats.log`)
- **Token Usage**: Input/output token counts
- **Cache Statistics**: Cache hit/miss rates, cache token usage
- **Cost Tracking**: Per-operation cost analysis
- **Performance Metrics**: Response times, throughput

## Viewing Logs

### Real-time Monitoring
```bash
# Watch all logs
tail -f logs/*.log

# Watch specific log type
tail -f logs/anthropic_api_messages.log

# Watch with timestamps
tail -f logs/system_events.log | grep "$(date '+%Y-%m-%d')"
```

### Searching Logs
```bash
# Find all errors
grep "ERROR" logs/*.log

# Find specific session
grep "session_123" logs/*.log

# Find API usage for specific operation
grep "document_analysis" logs/api_usage_stats.log

# Find failed requests
grep "failed" logs/anthropic_api_messages.log
```

### Log Analysis
```bash
# Count API requests by type
grep "REQUEST" logs/anthropic_api_messages.log | grep -o '"request_type": "[^"]*"' | sort | uniq -c

# Calculate total tokens used
grep "input_tokens" logs/api_usage_stats.log | grep -o '"input_tokens": [0-9]*' | cut -d: -f2 | paste -sd+ | bc

# Find longest processing times
grep "processing_time_seconds" logs/document_analysis.log | sort -nr
```

This will create sample log entries for all logging categories and show you the log file structure.

## Log Rotation and Management

The system automatically manages log files to prevent disk space issues:

- **File Size Limit**: 50MB per log file (configurable)
- **Rotation**: Old files are renamed with timestamps
- **Retention**: Keeps last 10 rotated files (configurable)
- **Cleanup**: Automatically removes oldest files when limit is reached

## Privacy and Security

### Data Protection
- **Sensitive Data**: Anthropic API keys are never logged
- **Content Filtering**: Large document content is truncated in logs
- **Preview Mode**: Only first 500 characters of responses are logged
- **Session IDs**: Used for correlation without exposing user data

### Log File Security
- **File Permissions**: Log files are created with restricted permissions
- **Directory Access**: Log directory should be secured in production
- **Rotation**: Old logs are automatically cleaned up
- **Backup**: Consider backing up logs for audit purposes

## Production Considerations

### Performance
- **Async Logging**: All logging operations are non-blocking
- **Structured Data**: JSON format enables efficient parsing
- **Minimal Overhead**: Logging adds <1ms per operation
- **Batching**: Multiple events can be logged efficiently

### Monitoring
- **Error Alerts**: Set up alerts for ERROR level logs
- **Usage Tracking**: Monitor API usage and costs
- **Performance**: Track processing times and bottlenecks
- **Capacity**: Monitor log file sizes and rotation

### Configuration
```python
# Production settings
LOG_LEVEL = "INFO"  # Reduce to ERROR in high-volume environments
ENABLE_CONTEXT_LOGGING = True  # Can be disabled if not needed
MAX_LOG_FILE_SIZE = 100 * 1024 * 1024  # 100MB for production
MAX_LOG_FILES = 30  # Keep more history in production
```

## Example Use Cases

### 1. Debugging API Issues
```bash
# Find failed API calls
grep "ERROR" logs/anthropic_api_messages.log

# Check specific session
grep "session_abc123" logs/*.log
```

### 2. Cost Analysis
```bash
# Calculate monthly token usage
grep "$(date '+%Y-%m')" logs/api_usage_stats.log | \
grep "input_tokens" | \
awk -F'"input_tokens": ' '{sum += $2} END {print sum " input tokens"}'
```

### 3. Performance Monitoring
```bash
# Find slow analysis operations
grep "processing_time_seconds" logs/document_analysis.log | \
awk -F'"processing_time_seconds": ' '$2 > 30 {print}' | \
sort -nr
```

### 4. Quality Assurance
```bash
# Check answer correction frequency
wc -l logs/answer_corrections.log

# Review validation feedback
grep "approved.*false" logs/validation_feedback.log
```

## Integration with Monitoring Tools

The structured JSON format makes it easy to integrate with monitoring tools:

- **ELK Stack**: Elasticsearch, Logstash, Kibana
- **Prometheus**: Custom metrics from log data
- **Grafana**: Visualization dashboards
- **Splunk**: Enterprise log analysis
- **CloudWatch**: AWS log monitoring

## Troubleshooting

### Common Issues

1. **No Log Files Created**
   - Check `ENABLE_CONTEXT_LOGGING=true` in settings
   - Verify log directory permissions
   - Check application startup logs

2. **Large Log Files**
   - Reduce `LOG_LEVEL` to `ERROR` 
   - Decrease `MAX_LOG_FILE_SIZE`
   - Increase rotation frequency

3. **Missing Data**
   - Check if specific loggers are enabled
   - Verify session IDs are being passed correctly
   - Review error logs for exceptions

### Support

For issues with the logging system:
1. Check system_events.log for initialization errors
2. Verify file permissions in the logs directory
3. Review the context_logger.py implementation
4. Test with the provided test script

## Future Enhancements

Planned improvements to the logging system:
- **Database Integration**: Option to log to PostgreSQL/MongoDB
- **Real-time Dashboard**: Web interface for log monitoring
- **Advanced Analytics**: ML-based anomaly detection
- **Export Functions**: Easy data export for analysis
- **Custom Metrics**: User-defined logging categories 