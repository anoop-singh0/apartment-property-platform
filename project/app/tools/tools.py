from datetime import timedelta
from dateutil import parser
import os
import shutil
import json
import re

def handle_chat(params, query_gemini_func):
    """
    Accepts user message history and uses Gemini to extract structured booking data.
    Expects params["chat_history"]: List[Dict[str, str]] like [{"role": "user", "content": "..."}]
    """
    system_prompt = {
        "role": "system",
        "content": (
            "You are a scheduling assistant. Ask the user for their full name, contact, "
            "preferred date and time (in natural language), the apartment unit, and any notes. "
            "Once you have all 5 fields, return ONLY the following JSON structure with no explanation or markdown: "
            "{ \"name\": \"...\", \"contact\": \"...\", \"time\": \"...\", \"unit\": \"...\", \"notes\": \"...\" }"
        )
    }

    messages = [system_prompt] + params["chat_history"]
    raw_response = query_gemini_func(messages)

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

    booking_data = extract_json(raw_response)
    if not booking_data:
        raise ValueError("Gemini response did not contain valid JSON.")
    
    return booking_data  # Should include name, contact, time, unit, notes


def schedule_tour(params, calendar_service, CALENDAR_ID):
    """
    Expects either structured params directly OR 'chat_history' to first call handle_chat.
    """
    if "chat_history" in params:
        booking_data = handle_chat({"chat_history": params["chat_history"]}, params["query_gemini_func"])
    else:
        booking_data = params

    start_time = parser.parse(booking_data["time"])
    end_time = start_time + timedelta(hours=1)

    event = {
        "summary": f"Tour: {booking_data['unit']} for {booking_data['name']}",
        "description": f"Contact: {booking_data['contact']}\nNotes: {booking_data['notes']}",
        "start": {"dateTime": start_time.isoformat(), "timeZone": "America/New_York"},
        "end": {"dateTime": end_time.isoformat(), "timeZone": "America/New_York"},
    }

    created_event = calendar_service.events().insert(calendarId=CALENDAR_ID, body=event).execute()
    return {"event_id": created_event["id"], "status": "scheduled"}


def generate_listing(params, query_gemini_func, www_dir):
    prop = params["property"]
    listing_prompt = f"""
    You are a professional real estate copywriter. Write a markdown listing for an apartment as if it were going on Apartments.com:
    - Name: {prop['name']}
    - Bedrooms: {prop['bed']}, Bathrooms: {prop['bath']}, Sqft: {prop['sqft']}
    - Features: {prop['features']}

    Include:
    - An eye-catching title and rent estimate
    - Overview, amenities, and neighborhood sections
    - End with a call-to-action to schedule a tour
    """
    markdown = query_gemini_func([{"role": "user", "content": listing_prompt}], max_tokens=800)

    photo_md = ""
    if "photos" in params and params["photos"]:
        os.makedirs(www_dir, exist_ok=True)
        for fileinfo in params["photos"]:
            filename = os.path.basename(fileinfo["datapath"])
            dest = os.path.join(www_dir, filename)
            shutil.copyfile(fileinfo["datapath"], dest)
            photo_md += f"![Apartment Photo](/static/{filename})\n\n"

    final_md = photo_md + markdown
    return {"listing_markdown": final_md}


TOOLS = {
    "handle_chat": {
        "description": "Extract structured booking details from chat messages.",
        "input_schema": ["chat_history"],
        "output_schema": ["name", "contact", "time", "unit", "notes"],
        "handler": handle_chat
    },
    "schedule_tour": {
        "description": "Schedule an apartment tour in Google Calendar.",
        "input_schema": ["name", "contact", "time", "unit", "notes"] or ["chat_history", "query_gemini_func"],
        "output_schema": ["event_id", "status"],
        "handler": schedule_tour
    },
    "generate_listing": {
        "description": "Generate a markdown listing for an apartment, optionally including uploaded photos.",
        "input_schema": ["property", "photos"],
        "output_schema": ["listing_markdown"],
        "handler": generate_listing
    }
}
