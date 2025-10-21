# backend/app/api/routes.py
from fastapi import APIRouter, HTTPException
from app.models.drone import DroneConfig
from app.services.agentic_service import AgenticDroneService
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

agentic_service = AgenticDroneService()

@router.post("/drones/configure")
async def configure_drone(config: DroneConfig):
    """Configure drone using real agentic system"""
    try:
        logger.info(f"Configuration request: {config.drone_type}, ${config.budget}")
        result = await agentic_service.configure_drone(config)
        
        if not result.get("success"):
            raise HTTPException(status_code=400, detail=result.get("error"))
            
        return result
        
    except Exception as e:
        logger.error(f"API error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
