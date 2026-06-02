from typing import Dict, List
from fastapi import FastAPI, HTTPException
from app.planner import (
    generate_legacy_productivity_plan,
    generate_productivity_plan,
    generate_rescue_plan,
    generate_team_plan,
    generate_travel_plan,
    summarize_notes,
)
from app.schemas import (
    AIPlanRequest,
    AIPlanResponse,
    AITextResponse,
    DeadlineCreate,
    DeadlineResponse,
    FocusAreaCreate,
    FocusAreaResponse,
    LegacyAIPlanRequest,
    NotesRequest,
    RescheduleRequest,
    ScheduleBlockCreate,
    ScheduleBlockResponse,
    TeamPlanRequest,
    TravelPlanRequest,
)
app = FastAPI(
    title="AI Productivity Planner API",
    description="Collaborative AI-powered productivity planning with Hugging Face FLAN-T5.",
    version="4.0.0",
)
focus_areas: List[Dict] = []
schedule_blocks: List[Dict] = []
deadlines: List[Dict] = []
next_id = {"focus_area": 1, "schedule": 1, "deadline": 1}
@app.get("/")
def read_root():
    return {
        "message": "AI Productivity Planner API is running",
        "model": "Qwen/Qwen2.5-1.5B-Instruct",
        "backup_model": "google/flan-t5-base",
        "docs": "/docs",
    }
@app.post("/focus-areas", response_model=FocusAreaResponse)
def add_focus_area(data: FocusAreaCreate):
    if any(area["name"].lower() == data.name.lower() for area in focus_areas):
        raise HTTPException(status_code=400, detail="Focus area already exists")
    item = {
        "id": next_id["focus_area"],
        "name": data.name,
        "difficulty": data.difficulty,
    }
    focus_areas.append(item)
    next_id["focus_area"] += 1
    return item

@app.get("/focus-areas", response_model=List[FocusAreaResponse])
def get_focus_areas():
    return focus_areas

@app.delete("/focus-areas/{focus_area_id}")
def delete_focus_area(focus_area_id: int):
    global focus_areas
    focus_areas = [area for area in focus_areas if area["id"] != focus_area_id]
    return {"message": "Focus area deleted"}

@app.post("/schedule", response_model=ScheduleBlockResponse)
def add_schedule_block(data: ScheduleBlockCreate):
    item = {
        "id": next_id["schedule"],
        "focus_area": data.focus_area,
        "day": data.day,
        "start_time": data.start_time,
        "end_time": data.end_time,
    }
    schedule_blocks.append(item)
    next_id["schedule"] += 1
    return item

@app.get("/schedule", response_model=List[ScheduleBlockResponse])
def get_schedule():
    day_order = {
        "Monday": 1,
        "Tuesday": 2,
        "Wednesday": 3,
        "Thursday": 4,
        "Friday": 5,
        "Saturday": 6,
        "Sunday": 7,
    }
    return sorted(schedule_blocks, key=lambda x: (day_order.get(x["day"], 8), x["start_time"]))

@app.delete("/schedule/{block_id}")
def delete_schedule_block(block_id: int):
    global schedule_blocks
    schedule_blocks = [block for block in schedule_blocks if block["id"] != block_id]
    return {"message": "Schedule block deleted"}

@app.post("/deadlines", response_model=DeadlineResponse)
def add_deadline(data: DeadlineCreate):
    item = {
        "id": next_id["deadline"],
        "title": data.title,
        "deadline_date": data.deadline_date,
    }
    deadlines.append(item)
    next_id["deadline"] += 1
    return item

@app.get("/deadlines", response_model=List[DeadlineResponse])
def get_deadlines():
    return sorted(deadlines, key=lambda x: x["deadline_date"])

@app.delete("/deadlines/{deadline_id}")
def delete_deadline(deadline_id: int):
    global deadlines
    deadlines = [item for item in deadlines if item["id"] != deadline_id]
    return {"message": "Deadline deleted"}

def _raise_or_plan(result: Dict[str, str], key: str = "plan"):
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result[key]

@app.post("/generate-plan", response_model=AIPlanResponse)
def generate_plan(request: AIPlanRequest):
    try:
        result = generate_productivity_plan(
            plan_type=request.plan_type,
            goal=request.goal,
            available_time=request.available_time,
            deadline=request.deadline,
            priority=request.priority,
            preferences=request.preferences,
            source_text=request.source_text,
        )
        return AIPlanResponse(plan=_raise_or_plan(result))
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

@app.post("/summarize-notes", response_model=AITextResponse)
def summarize_notes_endpoint(request: NotesRequest):
    try:
        result = summarize_notes(request.notes)
        return AITextResponse(result=_raise_or_plan(result, "summary"))
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

@app.post("/travel-plan", response_model=AIPlanResponse)
def travel_plan_endpoint(request: TravelPlanRequest):
    try:
        result = generate_travel_plan(
            destination=request.destination,
            dates=request.dates,
            budget=request.budget,
            interests=request.interests,
            travelers=request.travelers,
            style=request.style,
            accommodation=request.accommodation,
            transportation=request.transportation,
            requirements=request.requirements,
        )
        return AIPlanResponse(plan=_raise_or_plan(result))
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

@app.post("/team-plan", response_model=AIPlanResponse)
def team_plan_endpoint(request: TeamPlanRequest):
    try:
        result = generate_team_plan(
            project_goal=request.project_goal,
            team_members=request.team_members,
            roles=request.roles,
            deadline=request.deadline,
            collaboration_style=request.collaboration_style,
        )
        return AIPlanResponse(plan=_raise_or_plan(result))
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

@app.post("/ai/generate-plan", response_model=AIPlanResponse)
def legacy_generate_ai_plan(request: LegacyAIPlanRequest):
    try:
        result = generate_legacy_productivity_plan(
            topics_text=", ".join(request.topics),
            days=request.days,
            hours_per_day=int(request.available_hours_per_day),
        )
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return AIPlanResponse(plan=result["productivity_plan"])
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc

@app.post("/ai/reschedule", response_model=AIPlanResponse)
def reschedule_plan(request: RescheduleRequest):
    try:
        plan = generate_rescue_plan(
            missed_tasks=request.missed_tasks,
            remaining_items=request.remaining_items,
            days_left=request.days_left,
            hours=int(request.available_hours_per_day),
        )
        return AIPlanResponse(plan=plan)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
