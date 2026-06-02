from functools import lru_cache
import os
from typing import Dict, List, Optional
from transformers import pipeline
from app.preprocessing import clean_ai_output, preprocess_items

MODEL_NAME = os.getenv("PRODUCTIVITY_MODEL_NAME", "Qwen/Qwen2.5-1.5B-Instruct")
BACKUP_MODEL_NAME = os.getenv("PRODUCTIVITY_BACKUP_MODEL_NAME", "google/flan-t5-base")

@lru_cache(maxsize=1)
def get_generator():
    """Load the preferred Hugging Face model once, then fall back safely."""
    try:
        return pipeline("text-generation", model=MODEL_NAME, tokenizer=MODEL_NAME), MODEL_NAME
    except Exception as primary_error:
        try:
            return pipeline("text2text-generation", model=BACKUP_MODEL_NAME, tokenizer=BACKUP_MODEL_NAME), BACKUP_MODEL_NAME
        except Exception as backup_error:
            raise RuntimeError(
                "Hugging Face models could not be loaded. "
                f"Primary error: {primary_error}. Backup error: {backup_error}"
            ) from backup_error

def run_hugging_face(prompt: str, max_new_tokens: int = 220) -> str:
    generator, model_name = get_generator()
    kwargs = {
        "max_new_tokens": max_new_tokens,
        "do_sample": False,
        "truncation": True,
    }
    if model_name.startswith("Qwen/"):
        kwargs["return_full_text"] = False
    result = generator(prompt, **kwargs)
    text = result[0].get("generated_text", "") if result else ""
    return clean_ai_output(text)

def _join_lines(values: Optional[List[str]]) -> str:
    values = values or []
    cleaned = [item.strip() for item in values if item and item.strip()]
    return ", ".join(cleaned) if cleaned else "None provided"

def generate_productivity_plan(
    plan_type: str,
    goal: str,
    available_time: str,
    deadline: str,
    priority: str,
    preferences: str = "",
    source_text: str = "",
) -> Dict[str, str]:
    if not goal.strip():
        return {"error": "Please enter a goal before generating a plan."}

    prompt = f"""
Create a short beginner-friendly daily task schedule.
Plan type: {plan_type}
Goal: {goal}
Available time: {available_time}
Deadline: {deadline}
Difficulty or priority: {priority}
Preferences: {preferences or "No special preferences"}
Source notes: {source_text[:1500] if source_text else "No source notes"}

Rules:
- Keep it short, clear, simple, useful, and realistic.
- Use clear time blocks.
- Group the schedule into Morning, Afternoon, and Evening.
- Do not include priority labels.
- Do not include tips.
- Do not write long paragraphs.
- Do not repeat sentences.

Use this format:
Morning
8:00 AM - 9:00 AM
Breakfast and prepare for the day

Afternoon
12:00 PM - 1:00 PM
Lunch break
"""
    return {"plan": run_hugging_face(prompt)}

def summarize_notes(notes: str) -> Dict[str, str]:
    if not notes.strip():
        return {"error": "Please paste notes or source text first."}

    prompt = f"""
Summarize these notes for a productivity planner.
Extract the core ideas, deadlines, decisions, and useful context.
Notes:
{notes[:2500]}

Return a concise summary with bullet points.
"""
    return {"summary": run_hugging_face(prompt, max_new_tokens=260)}

def generate_travel_plan(
    destination: str,
    dates: str,
    budget: str,
    interests: str,
    travelers: str,
    style: str = "Balanced",
    accommodation: str = "",
    transportation: str = "Mixed",
    requirements: str = "",
) -> Dict[str, str]:
    if not destination.strip():
        return {"error": "Please enter a destination."}

    prompt = f"""
Create a short beginner-friendly travel itinerary.
Destination: {destination}
Dates or trip length: {dates}
Budget: {budget}
Travelers: {travelers}
Interests: {interests}
Travel style: {style}
Accommodation notes: {accommodation or "None"}
Transportation preference: {transportation}
Special requirements: {requirements or "None"}

Rules:
- Keep it short, clear, simple, useful, and realistic.
- Use day-by-day structure.
- Each day must include morning, afternoon, evening, food suggestion, and budget note.
- Do not include a map section.
- Do not include travel tips.
- Do not write too much text.
- Do not repeat sentences.

Use this format:
Day 1: Arrival and city exploring

Morning:
One simple activity.

Afternoon:
One simple activity.

Evening:
One simple activity.

Budget note:
One short budget note.
"""
    return {"plan": run_hugging_face(prompt)}

def generate_team_plan(
    project_goal: str,
    team_members: List[str],
    roles: str,
    deadline: str,
    collaboration_style: str,
) -> Dict[str, str]:
    if not project_goal.strip():
        return {"error": "Please enter a team goal."}

    prompt = f"""
Create a shared team productivity plan.
Project goal: {project_goal}
Team members: {_join_lines(team_members)}
Roles: {roles or "Assign sensible roles"}
Deadline: {deadline}
Collaboration style: {collaboration_style}

Return responsibilities, milestones, meeting rhythm, task ownership, and a progress checklist.
"""
    return {"plan": run_hugging_face(prompt)}

def generate_rescue_plan(
    missed_tasks: List[str],
    remaining_items: List[str],
    days_left: int,
    hours: int,
) -> str:
    prompt = f"""
Create a catch-up productivity plan.
Missed work: {_join_lines(missed_tasks)}
Remaining work: {_join_lines(remaining_items)}
Days left: {days_left}
Hours available per day: {hours}
Prioritize urgent work, reduce overload, and include a realistic recovery schedule.
"""
    return run_hugging_face(prompt, max_new_tokens=300)

def generate_legacy_productivity_plan(topics_text: str, days: int, hours_per_day: int) -> Dict:
    topics = preprocess_items(topics_text)
    if not topics:
        return {"error": "Please enter valid study topics."}
    if days <= 0:
        return {"error": "Days must be greater than 0."}
    if hours_per_day <= 0:
        return {"error": "Hours must be greater than 0."}

    result = generate_productivity_plan(
        plan_type="Study",
        goal=", ".join(topics),
        available_time=f"{hours_per_day} hours per day for {days} days",
        deadline=f"{days} days from now",
        priority="Balanced",
        preferences="Include review blocks, practice tasks, and spaced repetition.",
    )

    if "error" in result:
        return result

    return {
        "total_topics": len(topics),
        "days": days,
        "hours_per_day": hours_per_day,
        "productivity_plan": result["plan"],
    }