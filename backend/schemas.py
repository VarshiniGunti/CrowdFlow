from pydantic import BaseModel, Field
from typing import Optional

class RouteRequest(BaseModel):
    start_id: str = Field(..., description="The ID of the zone the user is starting from")
    intent: str = Field(..., description="The user's intent (e.g., 'food', 'restroom', 'exit')")

class SetPhaseRequest(BaseModel):
    phase: str = Field(..., description="The event phase to set (e.g., 'PRE_GAME', 'HALFTIME', 'POST_GAME')")
