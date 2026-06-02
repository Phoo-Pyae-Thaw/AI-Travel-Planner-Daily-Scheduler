import re
from datetime import datetime
from typing import List

def preprocess_items(text: str) -> List[str]:
    """Convert comma or newline separated text into clean planner items."""
    if not text:
        return []

    text = re.sub(r"\s+", " ", text.strip())
    items = re.split(r",|\n", text)
    return [item.strip() for item in items if item.strip()]

def preprocess_input(text: str) -> List[str]:
    """Backward-compatible alias for older study-plan calls."""
    return preprocess_items(text)

def preprocess_productivity_data(areas, tasks, deadlines):
    today = datetime.now().date()
    upcoming_deadlines = []

    for item in deadlines:
        try:
            if datetime.strptime(item["deadline_date"], "%Y-%m-%d").date() >= today:
                upcoming_deadlines.append(item)
        except (KeyError, ValueError):
            continue

    return {
        "total_focus_areas": len(areas),
        "pending_tasks": len([t for t in tasks if t.get("status") != "Done"]),
        "upcoming_deadlines": len(upcoming_deadlines),
        "focus_area_names": [area["name"] for area in areas],
    }

def preprocess_learning_data(topics, tasks, assessments):
    """Prepare learning-oriented data for productivity recommendations."""
    converted_deadlines = [
        {"deadline_date": item.get("assessment_date", "")}
        for item in assessments
    ]
    return preprocess_productivity_data(topics, tasks, converted_deadlines)

def clean_ai_output(text: str) -> str:
    lines = text.split("\n")
    cleaned = []

    for line in lines:
        line = line.strip()
        if line and not line.startswith("<|"):
            cleaned.append(line)

    return "\n".join(cleaned).strip()