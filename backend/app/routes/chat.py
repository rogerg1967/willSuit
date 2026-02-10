from fastapi import APIRouter, HTTPException, Depends, Query
from typing import List, Optional, Dict, Any
from datetime import datetime
from app.services.database_service import get_database_service
from app.utils.context_logger import get_context_logger
import json

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.get("/contexts", response_model=List[Dict[str, Any]])
async def get_chat_contexts(
    limit: int = Query(50, ge=1, le=100, description="Maximum number of contexts to return"),
    offset: int = Query(0, ge=0, description="Number of contexts to skip"),
    context_type: Optional[str] = Query(None, description="Filter by context type"),
    database_service = Depends(get_database_service)
):
    """Get list of chat contexts with basic information."""
    try:
        context_logger = get_context_logger()
        context_logger.log_system_event('chat_contexts_request', {
            'limit': limit,
            'offset': offset,
            'context_type': context_type
        })
        
        # Get chat contexts from database
        # Since we don't have a direct method to get all contexts, we'll use the database session
        from app.config.database import get_db_session
        from app.models.database import ChatContext
        from sqlalchemy import select, and_
        
        async with get_db_session() as session:
            stmt = select(ChatContext).where(ChatContext.is_active == True)
            
            if context_type:
                stmt = stmt.where(ChatContext.context_type == context_type)
            
            stmt = stmt.order_by(ChatContext.created_at.desc()).offset(offset).limit(limit)
            
            result = await session.execute(stmt)
            contexts = result.scalars().all()
            
            # Convert to response format
            response_contexts = []
            for context in contexts:
                # Get message count for this context
                messages = await database_service.get_conversation_messages(context.id)
                
                response_contexts.append({
                    "id": context.id,
                    "context_uuid": context.context_uuid,
                    "session_id": context.session_id,
                    "context_type": context.context_type,
                    "message_count": len(messages),
                    "created_at": context.created_at.isoformat(),
                    "updated_at": context.updated_at.isoformat() if context.updated_at else None,
                    "context_data": context.context_data
                })
            
            return response_contexts
            
    except Exception as e:
        context_logger.log_error('chat_api', 'system', 'contexts_fetch_failed', str(e))
        raise HTTPException(status_code=500, detail=f"Failed to fetch chat contexts: {str(e)}")


@router.get("/contexts/{context_id}/messages", response_model=List[Dict[str, Any]])
async def get_chat_messages(
    context_id: int,
    database_service = Depends(get_database_service)
):
    """Get all messages for a specific chat context."""
    try:
        context_logger = get_context_logger()
        context_logger.log_system_event('chat_messages_request', {
            'context_id': context_id
        })
        
        # Get messages from database
        messages = await database_service.get_conversation_messages(context_id)
        
        if not messages:
            raise HTTPException(status_code=404, detail="No messages found for this context")
        
        # Convert to response format
        response_messages = []
        for message in messages:
            # Parse content if it's JSON
            content = message.content
            parsed_content = None
            
            if message.content_type == "structured":
                try:
                    parsed_content = json.loads(message.content)
                except:
                    parsed_content = message.content
            
            response_messages.append({
                "id": message.id,
                "message_uuid": message.message_uuid,
                "role": message.role,
                "content": content,
                "parsed_content": parsed_content,
                "content_type": message.content_type,
                "message_type": message.message_type,
                "sequence_number": message.sequence_number,
                "anthropic_message_id": message.anthropic_message_id,
                "model_used": message.model_used,
                "token_usage": message.token_usage,
                "response_time_ms": message.response_time_ms,
                "confidence_score": message.confidence_score,
                "created_at": message.created_at.isoformat(),
                "message_metadata": message.message_metadata
            })
        
        return response_messages
        
    except HTTPException:
        raise
    except Exception as e:
        context_logger.log_error('chat_api', 'system', 'messages_fetch_failed', str(e))
        raise HTTPException(status_code=500, detail=f"Failed to fetch messages: {str(e)}")


@router.get("/contexts/by-session/{session_id}", response_model=Dict[str, Any])
async def get_chat_context_by_session(
    session_id: str,
    database_service = Depends(get_database_service)
):
    """Get chat context and messages for a specific session."""
    try:
        context_logger = get_context_logger()
        context_logger.log_system_event('chat_context_by_session_request', {
            'session_id': session_id
        })
        
        # Get chat context by session ID
        chat_context = await database_service.get_chat_context_by_session(session_id)
        
        if not chat_context:
            raise HTTPException(status_code=404, detail="Chat context not found for this session")
        
        # Get messages for this context
        messages = await database_service.get_conversation_messages(chat_context.id)
        
        # Convert messages to response format
        response_messages = []
        for message in messages:
            # Parse content if it's JSON
            content = message.content
            parsed_content = None
            
            if message.content_type == "structured":
                try:
                    parsed_content = json.loads(message.content)
                except:
                    parsed_content = message.content
            
            response_messages.append({
                "id": message.id,
                "message_uuid": message.message_uuid,
                "role": message.role,
                "content": content,
                "parsed_content": parsed_content,
                "content_type": message.content_type,
                "message_type": message.message_type,
                "sequence_number": message.sequence_number,
                "anthropic_message_id": message.anthropic_message_id,
                "model_used": message.model_used,
                "token_usage": message.token_usage,
                "response_time_ms": message.response_time_ms,
                "confidence_score": message.confidence_score,
                "created_at": message.created_at.isoformat(),
                "message_metadata": message.message_metadata
            })
        
        return {
            "context": {
                "id": chat_context.id,
                "context_uuid": chat_context.context_uuid,
                "session_id": chat_context.session_id,
                "context_type": chat_context.context_type,
                "created_at": chat_context.created_at.isoformat(),
                "updated_at": chat_context.updated_at.isoformat() if chat_context.updated_at else None,
                "context_data": chat_context.context_data
            },
            "messages": response_messages
        }
        
    except HTTPException:
        raise
    except Exception as e:
        context_logger.log_error('chat_api', 'system', 'context_by_session_failed', str(e))
        raise HTTPException(status_code=500, detail=f"Failed to fetch context: {str(e)}")


@router.get("/stats", response_model=Dict[str, Any])
async def get_chat_stats(
    database_service = Depends(get_database_service)
):
    """Get statistics about chat contexts and messages."""
    try:
        context_logger = get_context_logger()
        context_logger.log_system_event('chat_stats_request', {})
        
        from app.config.database import get_db_session
        from app.models.database import ChatContext, ConversationMessage
        from sqlalchemy import select, func
        
        async with get_db_session() as session:
            # Count active contexts
            contexts_count = await session.execute(
                select(func.count(ChatContext.id)).where(ChatContext.is_active == True)
            )
            active_contexts = contexts_count.scalar()
            
            # Count messages
            messages_count = await session.execute(
                select(func.count(ConversationMessage.id))
            )
            total_messages = messages_count.scalar()
            
            # Count by context type
            context_types = await session.execute(
                select(ChatContext.context_type, func.count(ChatContext.id))
                .where(ChatContext.is_active == True)
                .group_by(ChatContext.context_type)
            )
            
            context_type_counts = {}
            for context_type, count in context_types:
                context_type_counts[context_type] = count
            
            return {
                "active_contexts": active_contexts,
                "total_messages": total_messages,
                "context_types": context_type_counts,
                "timestamp": datetime.now().isoformat()
            }
            
    except Exception as e:
        context_logger.log_error('chat_api', 'system', 'stats_fetch_failed', str(e))
        raise HTTPException(status_code=500, detail=f"Failed to fetch stats: {str(e)}") 