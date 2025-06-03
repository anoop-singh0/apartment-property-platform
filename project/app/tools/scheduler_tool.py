import json
import re
import parsedatetime
import datetime
from datetime import timedelta

def extract_json(text):
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                return None
    return None

def interactive_handle_and_schedule(params, calendar_service, CALENDAR_ID):
    """
    Uses chat history and Gemini to extract booking info and schedule a tour.
    If not all data is provided, returns Gemini's follow-up prompt.
    """
    chat_history = params.get("chat_history")
    query_gemini_func = params.get("query_gemini_func")

    if not chat_history or not query_gemini_func:
        return {"error": "Missing chat history or Gemini function."}

    # Gemini system prompt
    system_prompt = {
        "role": "system",
        "content": (
            "You are a friendly AI assistant helping users schedule apartment tours.\n"
            "Your goal is to collect these five fields:\n"
            "- name (full name)\n"
            "- contact (phone/email)\n"
            "- time (e.g. 'next Friday at 3pm')\n"
            "- unit (e.g. 'Unit 101')\n"
            "- notes (optional)\n\n"
            "Once you have all five, respond ONLY with this JSON structure:\n"

            "If you already have some fields in params, use them. Only ask for what is missing.\n"

            "{ \"name\": \"...\", \"contact\": \"...\", \"time\": \"...\", \"unit\": \"...\", \"notes\": \"...\" }\n\n"
            "If any fields are missing or ambiguous, respond conversationally and ask the user for only what’s missing."
        )
    }

    # Compose messages
    messages = [system_prompt] + chat_history
    raw_response = query_gemini_func(messages)

    # Try to extract JSON
    booking_data = extract_json(raw_response)

    if not booking_data:
        return {
            "status": "awaiting_info",
            "message": raw_response  # Show Gemini's follow-up prompt
        }

    # Merge memory-backed values into booking_data if missing
    for field in ["name", "contact", "time", "unit", "notes"]:
        if not booking_data.get(field) and params.get(field):
            booking_data[field] = params[field]


    # === Enhanced Validation ===
    def is_valid_name(name):
        # Must be at least 2 words
        return bool(name and len(name.strip().split()) >= 2)

    def is_valid_contact(contact):
        return bool(contact and re.search(r"@\w+\.\w+|\d{7,}", contact))

    def is_valid_time(time_text):
        return bool(time_text and len(time_text.strip()) > 5)

    def is_valid_unit(unit):
        return bool(unit and re.search(r"(unit|apt|apartment)?\s*\d+", unit, re.IGNORECASE))

    missing_fields = []

    # Validate each
    if not is_valid_name(booking_data.get("name", "")):
        missing_fields.append("name")
    if not is_valid_contact(booking_data.get("contact", "")):
        missing_fields.append("contact")
    if not is_valid_time(booking_data.get("time", "")):
        missing_fields.append("time")
    if not is_valid_unit(booking_data.get("unit", "")):
        missing_fields.append("unit")

    if missing_fields:
        return {
            "status": "awaiting_info",
            "message": (
                f"🤖 Thanks! I still need the following before we can schedule: {', '.join(missing_fields)}.\n"
                f"{raw_response.strip()}"
            )
        }


    # === Parse Time using parsedatetime ===
    cal = parsedatetime.Calendar()
    time_struct, parse_status = cal.parse(booking_data["time"])
    if parse_status == 0:
        return {"error": f"Could not understand time format: {booking_data['time']}"}

    start_time = datetime.datetime(*time_struct[:6])
    end_time = start_time + timedelta(hours=1)

    # === Create Google Calendar Event ===
    event = {
        "summary": f"Tour: {booking_data['unit']} for {booking_data['name']}",
        "description": f"Contact: {booking_data['contact']}\nNotes: {booking_data.get('notes', '')}",
        "start": {"dateTime": start_time.isoformat(), "timeZone": "America/New_York"},
        "end": {"dateTime": end_time.isoformat(), "timeZone": "America/New_York"},
    }

    created_event = calendar_service.events().insert(calendarId=CALENDAR_ID, body=event).execute()
    pretty_time = start_time.strftime("%A, %B %d at %I:%M %p")

    # === Friendly Confirmation ===
    confirmation = (
        f"✅ Perfect — you're scheduled to tour **{booking_data['unit']}** "
        f"on **{pretty_time}**. See you then!"
    )

    return {
        "event_id": created_event["id"],
        "status": "scheduled",
        "message": confirmation
    }
