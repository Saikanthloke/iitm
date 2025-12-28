"""
API Routes - Additional endpoints for hospital operations
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any
from datetime import datetime
from agent.agent_loop import AgentLoop

router = APIRouter(prefix="/api/v1", tags=["operations"])

# Initialize agent
agent = None

def get_agent():
    """Get or create agent instance"""
    global agent
    if agent is None:
        agent = AgentLoop()
    return agent


@router.post("/recommendations")
async def get_recommendations(query: str) -> Dict[str, Any]:
    """
    Get recommendations for hospital operations query
    
    Args:
        query: Hospital operations query
        
    Returns:
        Recommendations and reasoning
    """
    try:
        agent_instance = get_agent()
        response = agent_instance.run_query(query)
        
        return {
            "success": True,
            "query": query,
            "hospital_state": response.get("hospital_state"),
            "recommendations": response.get("recommendations"),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/hospital-state")
async def get_hospital_state() -> Dict[str, Any]:
    """Get current hospital operational state"""
    try:
        agent_instance = get_agent()
        state = agent_instance.load_hospital_state()
        
        return {
            "success": True,
            "state": state,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/constraints")
async def evaluate_constraints() -> Dict[str, Any]:
    """Evaluate all hospital constraints"""
    try:
        agent_instance = get_agent()
        state = agent_instance.load_hospital_state()
        decisions = agent_instance.evaluate_constraints(state)
        
        return {
            "success": True,
            "decisions": decisions,
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analyze-event")
async def analyze_event(
    event_type: str,
    description: str,
    severity: str = Query("high", regex="^(critical|high|medium|low)$")
) -> Dict[str, Any]:
    """
    Analyze a hospital operational event
    
    Args:
        event_type: Type of event (er_arrival, icu_change, etc.)
        description: Event description
        severity: Event severity level
        
    Returns:
        Analysis and recommendations
    """
    try:
        agent_instance = get_agent()
        state = agent_instance.load_hospital_state()
        
        # Create query from event
        query = f"{event_type}: {description} (severity: {severity})"
        response = agent_instance.run_query(query)
        
        return {
            "success": True,
            "event": {
                "type": event_type,
                "description": description,
                "severity": severity
            },
            "recommendations": response.get("recommendations"),
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/icu")
async def icu_metrics() -> Dict[str, Any]:
    """Get ICU metrics"""
    try:
        agent_instance = get_agent()
        state = agent_instance.load_hospital_state()
        
        return {
            "success": True,
            "metrics": {
                "total_beds": state.get("icu_total", 12),
                "occupied_beds": state.get("icu_occupied", 0),
                "available_beds": state.get("icu_available", 0),
                "occupancy_rate": (state.get("icu_occupied", 0) / max(state.get("icu_total", 1), 1)) * 100
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/er")
async def er_metrics() -> Dict[str, Any]:
    """Get ER metrics"""
    try:
        agent_instance = get_agent()
        state = agent_instance.load_hospital_state()
        
        return {
            "success": True,
            "metrics": {
                "queue_length": state.get("er_queue_length", 0),
                "critical_cases": state.get("er_critical", 0),
                "total_patients": state.get("er_queue_length", 0),
                "avg_severity": "high" if state.get("er_critical", 0) > 2 else "moderate"
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/or")
async def or_metrics() -> Dict[str, Any]:
    """Get OR metrics"""
    try:
        agent_instance = get_agent()
        state = agent_instance.load_hospital_state()
        
        return {
            "success": True,
            "metrics": {
                "surgeries_in_progress": state.get("or_in_progress", 0),
                "surgeries_delayed": state.get("or_delayed", 0),
                "total_scheduled": len(state.get("or_data", [])),
                "utilization_rate": (state.get("or_in_progress", 0) / 5) * 100  # Assume 5 OR rooms
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics/staff")
async def staff_metrics() -> Dict[str, Any]:
    """Get staff metrics"""
    try:
        agent_instance = get_agent()
        state = agent_instance.load_hospital_state()
        
        total_staff = state.get("staff_total", 0)
        available_staff = state.get("staff_available", 0)
        
        return {
            "success": True,
            "metrics": {
                "total_staff": total_staff,
                "available_staff": available_staff,
                "assigned_staff": total_staff - available_staff,
                "utilization_rate": (total_staff - available_staff) / max(total_staff, 1) * 100
            },
            "timestamp": datetime.now().isoformat()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
