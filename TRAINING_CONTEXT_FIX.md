# Training Context Fix - "Training context not available"

## Problem Analysis

The issue was that the training and analysis modules were using **separate DocumentAnalyzer instances**, causing the training context to be isolated and not shared between the training and analysis workflows.

### Root Cause
1. **Separate Global Instances**: Both `routes/documents.py` (training) and `routes/analysis.py` (analysis) had their own global analyzer instances
2. **Context Isolation**: Training context was stored in the training module's analyzer instance
3. **Different Instance for Analysis**: Analysis module used a different analyzer instance without the training context
4. **Cache Loading Issue**: Each module created its own AnthropicService instance

### Error Flow
```
Training Module (documents.py) → Creates Analyzer A → Stores training context in Analyzer A
Analysis Module (analysis.py)  → Creates Analyzer B → No training context available → Error
```

## Solution Implemented

### 1. Shared Dependency Injection
Created a centralized `dependencies.py` module that provides a **single shared DocumentAnalyzer instance** across all routes.

**File: `backend/app/dependencies.py`**
```python
# Global analyzer instance shared across all modules
_analyzer: Optional[DocumentAnalyzer] = None

def get_analyzer() -> DocumentAnalyzer:
    """Get the shared DocumentAnalyzer instance."""
    global _analyzer
    if _analyzer is None:
        file_manager = get_file_manager()
        _analyzer = DocumentAnalyzer(file_manager)
    return _analyzer
```

### 2. Updated Route Modules
Both `routes/documents.py` and `routes/analysis.py` now import and use the shared analyzer:

```python
from app.dependencies import get_analyzer

# Remove local analyzer instances
# Use: analyzer: DocumentAnalyzer = Depends(get_analyzer)
```

### 3. Startup Initialization
Added proper initialization during application startup to ensure the analyzer loads cached training context:

**File: `backend/app/main.py`**
```python
from app.dependencies import initialize_analyzer

@app.on_event("startup")
async def startup_event():
    # ... existing code ...
    
    # Initialize the shared analyzer instance
    print("🔧 Initializing shared document analyzer...")
    await initialize_analyzer()
    print("✅ Document analyzer initialized")
```

## Fixed Flow
```
Startup → Initialize shared analyzer → Load cached training context
Training Module → Uses shared analyzer → Stores training context
Analysis Module → Uses same shared analyzer → Training context available ✅
```

## Benefits
1. **Single Source of Truth**: One analyzer instance across the entire application
2. **Persistent Training Context**: Training context is preserved between training and analysis
3. **Proper Cache Loading**: Training context is loaded from cache during startup
4. **Memory Efficiency**: No duplicate analyzer instances
5. **Consistent State**: All modules see the same training state

## Testing
Run the test script to verify the fix:
```bash
cd backend
python test_fix.py
```

This should show that both modules use the same analyzer instance and training context is properly shared.

## Files Modified
- `backend/app/dependencies.py` - Created shared dependency injection
- `backend/app/routes/documents.py` - Updated to use shared analyzer
- `backend/app/routes/analysis.py` - Updated to use shared analyzer  
- `backend/app/main.py` - Added startup initialization
- `backend/test_fix.py` - Created test script to verify fix 