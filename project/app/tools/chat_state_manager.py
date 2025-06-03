# tools/chat_state_manager.py

def initialize_state():
    """
    Returns a blank state dict with common scheduling or maintenance fields.
    Extend this based on your tool needs.
    """
    return {
        "name": None,
        "contact": None,
        "time": None,
        "unit": None,
        "notes": None,
        "ticket_id": None,
        "issue": None,
        "urgency": None,
        "scheduled_time": None,
        "access_info": None,
        "person_id": None,
    }


def merge_params(state, incoming):
    """
    Updates the current state with new values from Gemini or user input.
    Ignores None values and keeps the most recent answers.
    """
    updated = state.copy()
    for k, v in incoming.items():
        if v is not None and v != "":
            updated[k] = v
    return updated


def state_to_prompt_fields(state, keys):
    """
    Converts a dict state to a bullet list for Gemini prompt context.
    """
    lines = [f"- {k}: {state[k]}" for k in keys if state.get(k)]
    return "\n".join(lines)


def extract_booking_fields(state):
    """
    For schedule_tour: returns only relevant booking fields.
    """
    return {
        "name": state.get("name"),
        "contact": state.get("contact"),
        "time": state.get("time"),
        "unit": state.get("unit"),
        "notes": state.get("notes"),
    }


def extract_maintenance_fields(state):
    """
    For maintenance emails: returns only relevant fields.
    """
    return {
        "ticket_id": state.get("ticket_id"),
        "unit": state.get("unit"),
        "issue": state.get("issue"),
        "urgency": state.get("urgency"),
        "scheduled_time": state.get("scheduled_time"),
        "access_info": state.get("access_info"),
        "person_id": state.get("person_id"),
    }
