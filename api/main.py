"""FastAPI application"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Any
from datetime import datetime
import os
from dotenv import load_dotenv

from api.routes import router
from agent.agent_loop import AgentLoop

load_dotenv()

app = FastAPI(
    title="AegisCare Hospital Operations API",
    description="Rule-based hospital operations + RAG-powered intelligence",
    version="1.0.0"
)

# Add CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include additional routes
app.include_router(router)


class QueryRequest(BaseModel):
    """Hospital operations query request"""
    query: str


class QueryResponse(BaseModel):
    """Hospital operations query response"""
    query: str
    hospital_state: Dict[str, Any]
    recommendations: List[Dict[str, Any]]
    timestamp: str


class RecommendationRequest(BaseModel):
    """Recommendation request"""
    query: str


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "ok",
        "service": "AegisCare Hospital Operations API",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/query", response_model=QueryResponse)
async def query_hospital(request: QueryRequest):
    """
    Query hospital operations for recommendations
    
    Example:
    {
        "query": "ICU at capacity with critical ER arrivals"
    }
    """
    try:
        agent = AgentLoop()
        response = agent.run_query(request.query)
        
        return QueryResponse(
            query=request.query,
            hospital_state=response.get("hospital_state", {}),
            recommendations=response.get("recommendations", []),
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status")
async def get_hospital_status():
    """Get current hospital operational status"""
    try:
        agent = AgentLoop()
        state = agent.load_hospital_state()
        
        return {
            "success": True,
            "status": {
                "icu": {
                    "available": state.get("icu_available", 0),
                    "occupied": state.get("icu_occupied", 0),
                    "total": state.get("icu_total", 12)
                },
                "er": {
                    "queue_length": state.get("er_queue_length", 0),
                    "critical_cases": state.get("er_critical", 0)
                },
                "or": {
                    "in_progress": state.get("or_in_progress", 0),
                    "delayed": state.get("or_delayed", 0)
                },
                "staff": {
                    "available": state.get("staff_available", 0),
                    "total": state.get("staff_total", 0)
                }
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/recommendations")
async def get_recommendations(request: RecommendationRequest) -> Dict[str, Any]:
    """Get hospital operations recommendations"""
    try:
        agent = AgentLoop()
        response = agent.run_query(request.query)
        
        return {
            "success": True,
            "query": request.query,
            "recommendations": response.get("recommendations", []),
            "hospital_state": response.get("hospital_state", {}),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level="info"
    )
