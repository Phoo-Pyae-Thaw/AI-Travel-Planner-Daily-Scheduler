from typing import List
from pydantic import BaseModel, Field

class FocusAreaCreate(BaseModel):
    name: str
    difficulty: str = "medium"

class FocusAreaResponse(BaseModel):
    id: int
    name: str
    difficulty: str

class ScheduleBlockCreate(BaseModel):
    focus_area: str
    day: str
    start_time: str
    end_time: str

class ScheduleBlockResponse(BaseModel):
    id: int
    focus_area: str
    day: str
    start_time: str
    end_time: str

class DeadlineCreate(BaseModel):
    title: str
    deadline_date: str

class DeadlineResponse(BaseModel):
    id: int
    title: str
    deadline_date: str

class AIPlanRequest(BaseModel):
    plan_type: str = "Study"
    goal: str
    available_time: str = "4 hours per day"
    deadline: str = "No fixed deadline"
    priority: str = "Medium"
    preferences: str = ""
    source_text: str = ""

class LegacyAIPlanRequest(BaseModel):
    topics: List[str]
    days: int = 7
    available_hours_per_day: float = 4.0

class NotesRequest(BaseModel):
    notes: str

class TravelPlanRequest(BaseModel):
    destination: str
    dates: str = "Flexible"
    budget: str = "Not specified"
    interests: str = ""
    travelers: str = "Solo"
    style: str = "Balanced"
    accommodation: str = ""
    transportation: str = "Mixed"
    requirements: str = ""

class TeamPlanRequest(BaseModel):
    project_goal: str
    team_members: List[str] = Field(default_factory=list)
    roles: str = ""
    deadline: str = "No fixed deadline"
    collaboration_style: str = "Balanced and friendly"

class RescheduleRequest(BaseModel):
    missed_tasks: List[str]
    remaining_items: List[str] = Field(default_factory=list)
    days_left: int = 7
    available_hours_per_day: float = 4.0

class AITextResponse(BaseModel):
    result: str

class AIPlanResponse(BaseModel):
    plan: str