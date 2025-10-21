# backend/app/models/drone.py
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from enum import Enum

class DroneType(str, Enum):
    RACING = "racing"
    CINEMATIC = "cinematic"
    PHOTOGRAPHY = "photography"

class ExperienceLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class DroneConfig(BaseModel):
    drone_type: DroneType
    budget: float
    flight_time: int
    weight_limit: float
    experience_level: ExperienceLevel
    special_requirements: Optional[str] = None
