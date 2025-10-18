"""
Karma Tracker API Service

This module implements the Karma Tracker service that handles karma updates
and provides endpoints for BHIV Core integration.
"""

import os
import json
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, List
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
import logging
from utils.rnanubandhan_manager import RnanubandhanManager

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Karma Tracker API",
    description="API for tracking user karma in BHIV system",
    version="1.0.0"
)

# In-memory storage for karma data (in production, this would be a database)
karma_storage: Dict[str, Dict[str, Any]] = {}

# Rnanubandhan manager instance
rnanubandhan_manager = RnanubandhanManager()

# Predefined action types
VALID_ACTION_TYPES = [
    "learning_task_completed",
    "suggestion_provided", 
    "task_skipped",
    "voice_interaction",
    "agent_suggestion_provided",
    "spiritual_practice",
    "ritual_observance",
    "philosophical_inquiry",
    "metaphysical_contemplation",
    "devotional_singing",
    "spiritual_realization",
    "worldly_wellbeing",
    "self_discipline",
    "devotional_practice",
    "self_affirmation",
    "ethical_conduct",
    "truthfulness",
    "karmic_law",
    "personal_responsibility",
    "non_violence",
    "dharma_understanding",
    "cosmic_law"
]

class KarmaUpdateRequest(BaseModel):
    """Request model for updating karma."""
    user_id: str
    action_type: str
    value: float

class KarmaResponse(BaseModel):
    """Response model for karma operations."""
    user_id: str
    karma_score: float
    last_update: str
    source_action: str

class DebtRecord(BaseModel):
    """Model for debt records."""
    _id: str
    source_user: str
    target_user: str
    debt_type: str
    karma_balance: float
    description: Optional[str] = ""
    source_action: Optional[str] = ""
    scripture_reference: Optional[Dict[str, str]] = {}
    status: str
    created_at: str
    updated_at: str
    resolved_at: Optional[str] = None
    resolution_method: Optional[str] = None

class CreateDebtRequest(BaseModel):
    """Request model for creating debt."""
    source_user: str
    target_user: str
    debt_type: str
    karma_balance: float
    description: Optional[str] = ""
    source_action: Optional[str] = ""

class ResolveDebtRequest(BaseModel):
    """Request model for resolving debt."""
    debt_id: str
    resolution_method: str
    resolver_user: Optional[str] = ""

class TransferDebtRequest(BaseModel):
    """Request model for transferring debt."""
    debt_id: str
    new_target_user: str

class DebtSummaryResponse(BaseModel):
    """Response model for debt summary."""
    user_id: str
    total_karma_owed: float
    total_karma_due: float
    net_karma_balance: float
    active_debts_owed: int
    active_debts_due: int
    karmic_status: str

def initialize_test_users():
    """Initialize test users with zero karma."""
    test_users = ["test_user_001", "workflow_user_001", "default_user"]
    for user_id in test_users:
        if user_id not in karma_storage:
            karma_storage[user_id] = {
                "user_id": user_id,
                "karma_score": 0.0,
                "last_update": datetime.now().isoformat(),
                "source_action": "initialization"
            }
    logger.info(f"Initialized {len(test_users)} test users")

# Initialize Rnanubandhan manager
def initialize_rnanubandhan():
    """Initialize Rnanubandhan system."""
    logger.info("Rnanubandhan system initialized")
    # In a real implementation, this would connect to a database
    # For now, we'll just initialize the manager
    pass

def emit_karma_event(user_id: str, karma_score: float, action_type: str):
    """
    Emit karma event for Bucket service consumption.
    
    In a real implementation, this would send events to a message queue.
    For now, we'll log them to a file.
    """
    try:
        event_data = {
            "event_id": str(uuid.uuid4()),
            "event_type": "karma_updated",
            "timestamp": datetime.now().isoformat(),
            "payload": {
                "user_id": user_id,
                "karma_score": karma_score,
                "source_action": action_type,
                "updated_at": datetime.now().isoformat()
            }
        }
        
        # Log the event
        logger.info(f"Karma event emitted: {json.dumps(event_data)}")
        
        # Save to file for demonstration
        os.makedirs("logs", exist_ok=True)
        with open("logs/karma_events.log", "a") as f:
            f.write(f"{json.dumps(event_data)}\n")
            
    except Exception as e:
        logger.error(f"Error emitting karma event: {str(e)}")

@app.on_event("startup")
async def startup_event():
    """Initialize the service on startup."""
    logger.info("Starting Karma Tracker API...")
    initialize_test_users()
    initialize_rnanubandhan()
    logger.info("Karma Tracker API ready!")

@app.post("/update_karma", response_model=KarmaResponse)
async def update_karma(request: KarmaUpdateRequest):
    """
    Update karma for a user based on an action.
    
    Args:
        request: KarmaUpdateRequest containing user_id, action_type, and value
        
    Returns:
        KarmaResponse with updated karma information
    """
    # Validate input
    if not request.user_id or not isinstance(request.user_id, str):
        raise HTTPException(status_code=400, detail="Invalid user_id")
    
    if request.action_type not in VALID_ACTION_TYPES:
        raise HTTPException(status_code=400, detail=f"Invalid action_type. Must be one of: {VALID_ACTION_TYPES}")
    
    if not isinstance(request.value, (int, float)):
        raise HTTPException(status_code=400, detail="Invalid value. Must be a number")
    
    # Get or create user karma record
    if request.user_id not in karma_storage:
        karma_storage[request.user_id] = {
            "user_id": request.user_id,
            "karma_score": 0.0,
            "last_update": datetime.now().isoformat(),
            "source_action": "initialization"
        }
    
    # Update karma
    user_karma = karma_storage[request.user_id]
    new_score = user_karma["karma_score"] + request.value
    
    # Update record
    user_karma["karma_score"] = new_score
    user_karma["last_update"] = datetime.now().isoformat()
    user_karma["source_action"] = request.action_type
    
    # Emit event
    emit_karma_event(request.user_id, new_score, request.action_type)
    
    logger.info(f"Updated karma for user {request.user_id}: {request.action_type} ({request.value}) -> {new_score}")
    
    return KarmaResponse(**user_karma)

@app.get("/get_karma", response_model=KarmaResponse)
async def get_karma(user_id: str = Query(..., description="User ID to get karma for")):
    """
    Get current karma score for a user.
    
    Args:
        user_id: User ID to get karma for
        
    Returns:
        KarmaResponse with current karma information
        
    Raises:
        HTTPException: If user_id is not found
    """
    # Validate input
    if not user_id:
        raise HTTPException(status_code=400, detail="user_id is required")
    
    # Get user karma or raise 404 if not found
    if user_id in karma_storage:
        return KarmaResponse(**karma_storage[user_id])
    else:
        # Raise 404 error for non-existent users
        raise HTTPException(status_code=404, detail=f"User '{user_id}' not found")

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Karma Tracker API",
        "version": "1.0.0",
        "users_tracked": len(karma_storage)
    }

@app.post("/rnanubandhan/create")
async def create_rnanubandhan_debt(request: CreateDebtRequest):
    """
    Create a new karmic debt record.
    
    Args:
        request: CreateDebtRequest containing debt details
        
    Returns:
        DebtRecord with created debt information
    """
    try:
        debt_record = rnanubandhan_manager.create_debt_record(
            source_user=request.source_user,
            target_user=request.target_user,
            debt_type=request.debt_type,
            karma_balance=request.karma_balance,
            description=request.description or "",
            source_action=request.source_action or ""
        )
        
        # Remove the internal _id field for response
        response_record = debt_record.copy()
        response_record.pop('_id', None)
        
        return response_record
    except Exception as e:
        logger.error(f"Error creating debt record: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create debt record: {str(e)}")

@app.post("/rnanubandhan/resolve")
async def resolve_rnanubandhan_debt(request: ResolveDebtRequest):
    """
    Resolve a karmic debt.
    
    Args:
        request: ResolveDebtRequest containing resolution details
        
    Returns:
        Dictionary with resolution status
    """
    try:
        result = rnanubandhan_manager.resolve_debt(
            debt_id=request.debt_id,
            resolution_method=request.resolution_method,
            resolver_user=request.resolver_user or ""
        )
        
        if result["status"] == "error":
            raise HTTPException(status_code=404, detail=result["message"])
            
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error resolving debt record: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to resolve debt record: {str(e)}")

@app.post("/rnanubandhan/transfer")
async def transfer_rnanubandhan_debt(request: TransferDebtRequest):
    """
    Transfer a karmic debt to a new creditor.
    
    Args:
        request: TransferDebtRequest containing transfer details
        
    Returns:
        Dictionary with transfer status
    """
    try:
        result = rnanubandhan_manager.transfer_debt(
            debt_id=request.debt_id,
            new_target_user=request.new_target_user
        )
        
        if result["status"] == "error":
            raise HTTPException(status_code=404, detail=result["message"])
            
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error transferring debt record: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to transfer debt record: {str(e)}")

@app.get("/rnanubandhan/view/{user_id}")
async def view_rnanubandhan_debts(user_id: str):
    """
    View all karmic debts for a user.
    
    Args:
        user_id: User ID to view debts for
        
    Returns:
        Dictionary with debts_owed and debts_due lists
    """
    try:
        user_debts = rnanubandhan_manager.get_user_debts(user_id)
        
        # Convert to response format
        response_debts = {
            "debts_owed": [],
            "debts_due": []
        }
        
        for debt in user_debts["debts_owed"]:
            debt_copy = debt.copy()
            debt_copy.pop('_id', None)
            response_debts["debts_owed"].append(debt_copy)
            
        for debt in user_debts["debts_due"]:
            debt_copy = debt.copy()
            debt_copy.pop('_id', None)
            response_debts["debts_due"].append(debt_copy)
        
        return response_debts
    except Exception as e:
        logger.error(f"Error retrieving debt records: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve debt records: {str(e)}")

@app.get("/rnanubandhan/summary/{user_id}", response_model=DebtSummaryResponse)
async def get_rnanubandhan_summary(user_id: str):
    """
    Get karmic debt summary for a user.
    
    Args:
        user_id: User ID to get summary for
        
    Returns:
        DebtSummaryResponse with debt summary information
    """
    try:
        summary = rnanubandhan_manager.get_debt_summary(user_id)
        return DebtSummaryResponse(**summary)
    except Exception as e:
        logger.error(f"Error retrieving debt summary: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to retrieve debt summary: {str(e)}")

@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Karma Tracker API",
        "version": "1.0.0",
        "endpoints": {
            "update_karma": "POST /update_karma - Update user karma",
            "get_karma": "GET /get_karma?user_id={user_id} - Get user karma",
            "health": "GET /health - Health check",
            "create_debt": "POST /rnanubandhan/create - Create karmic debt",
            "resolve_debt": "POST /rnanubandhan/resolve - Resolve karmic debt",
            "transfer_debt": "POST /rnanubandhan/transfer - Transfer karmic debt",
            "view_debts": "GET /rnanubandhan/view/{user_id} - View user debts",
            "debt_summary": "GET /rnanubandhan/summary/{user_id} - Get debt summary"
        },
        "documentation": "/docs"
    }

if __name__ == "__main__":
    import uvicorn
    import argparse
    
    parser = argparse.ArgumentParser(description="Karma Tracker API")
    parser.add_argument("--port", type=int, default=8006, help="Port to run the server on (default: 8006)")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host to run the server on (default: 0.0.0.0)")
    args = parser.parse_args()
    
    print("\n" + "="*60)
    print("  KARMA TRACKER API")
    print("="*60)
    print(f" Server URL: http://{args.host}:{args.port}")
    print(f" API Documentation: http://{args.host}:{args.port}/docs")
    print("\n Endpoints:")
    print("   POST /update_karma - Update user karma")
    print("   GET /get_karma - Get user karma")
    print("   GET /health - Health check")
    print("="*60)
    
    uvicorn.run(app, host=args.host, port=args.port)