# tools/maintenance_tool.py

import os
import uuid
import json
import pandas as pd
import parsedatetime
import datetime
import shutil
from datetime import timedelta

# ——————————————————————————————
# 1) Load your maintenance‐staff roster
# ——————————————————————————————
CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "database", "maintenance_staff.csv")
if not os.path.exists(CSV_PATH):
    raise FileNotFoundError(f"Missing maintenance CSV at {CSV_PATH}")

_df_staff = pd.read_csv(CSV_PATH)
# For UI: id → "Name — Specialty"
STAFF_CHOICES = {
    row["id"]: f'{row["name"]} — {row["specialty"]} (Rating: {row["rating"]}/5.0)'
    for _, row in _df_staff.iterrows()
}
# And an easy lookup by id:
_staff_by_id = { row["id"]: row.to_dict() for _, row in _df_staff.iterrows() }


# ——————————————————————————————
# 2) Draft the e-mail to the repair person
# ——————————————————————————————
def handle_maintenance_conversation(user_input, params, query_gemini_func):
    """
    Handle the conversational flow for collecting maintenance request information.
    
    Required fields:
    - ticket_id, unit, issue, urgency, scheduled_time, access_info, person_id
    
    Returns:
    {
        status: "awaiting_info" | "ready_to_draft" | "error",
        message: "...", 
        params: {...}  # updated params with any extracted info
    }
    """
    print(f"🔧 MAINTENANCE DEBUG - Input: {user_input}")
    print(f"🔧 MAINTENANCE DEBUG - Current params: {params}")
    
    # Initialize params if not provided
    if params is None:
        params = {}
    
    # Generate ticket_id if this is a new conversation
    if not params.get("ticket_id"):
        params["ticket_id"] = str(uuid.uuid4())[:8]
        print(f"🔧 MAINTENANCE DEBUG - Generated ticket ID: {params['ticket_id']}")
    
    # Load apartment data to validate units (accept all units, vacant or occupied)
    csv_path = os.path.join(os.path.dirname(__file__), "..", "database", "apartments.csv")
    try:
        df_apartments = pd.read_csv(csv_path)
        valid_units = df_apartments['id'].tolist()  # All units
        valid_unit_names = df_apartments['name'].tolist()  # Unit names like "Unit 101"
    except Exception:
        valid_units = []
        valid_unit_names = []
    
    # Required fields for maintenance request
    required_fields = ["unit", "issue", "urgency", "scheduled_time", "access_info", "person_id"]
    
    # Check what we still need
    missing_fields = [field for field in required_fields if not params.get(field)]
    print(f"🔧 MAINTENANCE DEBUG - Missing fields: {missing_fields}")
    
    # If we have all required info, we're ready to draft
    if not missing_fields:
        print("🔧 MAINTENANCE DEBUG - All fields collected, ready to draft!")
        return {
            "status": "ready_to_draft",
            "message": "Great! I have all the information needed. Let me draft the maintenance email for you.",
            "params": params
        }
    
    # Use Gemini to extract information from user input and determine next steps
    current_info = "\n".join([f"- {k}: {v}" for k, v in params.items() if v and k != "chat_history"])
    staff_options = "\n".join([f"- {k}: {v}" for k, v in STAFF_CHOICES.items()])
    
    # Create guidance for the next missing field
    next_field = missing_fields[0]
    field_guidance = {
        "unit": f"Please provide the unit number. Examples: 'unit 101', '205', 'apartment 3B'. Available units include: {', '.join(valid_unit_names[:8])}..." if valid_unit_names else "Please provide the unit number (e.g., 'unit 101', '205', 'apartment 3B').",
        "issue": "Please describe the maintenance issue (e.g., 'leaky faucet', 'broken AC', 'electrical problem').",
        "urgency": "Please specify the urgency level: LOW (can wait a few days), MEDIUM (needs attention within 24-48 hours), or HIGH (urgent, needs immediate attention).",
        "scheduled_time": "When would you prefer the maintenance to be done? (e.g., 'tomorrow morning', 'Wednesday afternoon', 'next Tuesday at 2pm', 'any weekday')",
        "access_info": "How can the maintenance person access the unit? (e.g., 'tenant will be home', 'key in lockbox', 'maintenance key', 'call tenant first')",
        "person_id": f"Which maintenance staff member should handle this? Please choose by name/ID:\n{staff_options}"
    }

    prompt = f"""
You are helping collect information for a maintenance request. 

Current information collected:
{current_info if current_info else "None yet"}

User just said: "{user_input}"

Next field needed: {next_field}
Guidance: {field_guidance[next_field]}

Your tasks:
1. Extract any relevant information from the user's message for ANY field (not just the next one)
2. If you find valid information, save it
3. Ask for the next missing piece of information in a friendly way

For unit validation, accept any unit format and standardize it (e.g., "101" → "unit101", "Unit 205" → "unit205")
For urgency, accept variations like "urgent/high", "normal/medium", "low/not urgent"
For person_id, help match the issue type to appropriate staff (plumber for plumbing, electrician for electrical, etc.)

Respond with JSON in this format:
{{
    "extracted_info": {{"field_name": "value"}},
    "message": "Your friendly response asking for the next info"
}}

Extract any information you can find, then ask for what's still missing.
"""

    try:
        response = query_gemini_func([{"role": "user", "content": prompt}], max_tokens=400)
        
        # Try to extract JSON from response
        import re
        json_match = re.search(r'\{.*\}', response, re.DOTALL)
        if json_match:
            result = json.loads(json_match.group())
            
            # Update params with extracted info
            if "extracted_info" in result:
                for key, value in result["extracted_info"].items():
                    if value and value.lower() not in ["", "n/a", "none", "null"]:
                        # Special handling for different fields
                        if key == "unit":
                            # Standardize unit format and accept any unit
                            unit_clean = str(value).lower().replace("unit", "").replace("apartment", "").strip()
                            # Remove any non-alphanumeric characters except for common patterns
                            import re
                            unit_clean = re.sub(r'[^\w]', '', unit_clean)
                            if unit_clean:
                                params[key] = f"unit{unit_clean}"
                        elif key == "urgency":
                            # Standardize urgency levels
                            urgency_lower = str(value).lower()
                            if any(word in urgency_lower for word in ["high", "urgent", "emergency", "asap", "immediate"]):
                                params[key] = "high"
                            elif any(word in urgency_lower for word in ["medium", "normal", "moderate", "soon"]):
                                params[key] = "medium"
                            elif any(word in urgency_lower for word in ["low", "not urgent", "whenever", "convenient"]):
                                params[key] = "low"
                            else:
                                params[key] = value
                        elif key == "person_id":
                            # Accept both ID and name
                            if value in STAFF_CHOICES:
                                params[key] = value
                            else:
                                # Try to match by name (case-insensitive, allow partial match)
                                matched_id = None
                                value_lower = value.strip().lower()
                                for staff_id, label in STAFF_CHOICES.items():
                                    name_part = label.split("—")[0].strip().lower()
                                    if value_lower in name_part or value_lower in label.lower():
                                        matched_id = staff_id
                                        break
                                if matched_id:
                                    params[key] = matched_id
                                else:
                                    # Fallback to auto-assign based on issue
                                    issue = params.get("issue", "").lower()
                                    if any(word in issue for word in ["plumb", "pipe", "leak", "drain", "toilet", "sink", "water"]):
                                        params[key] = "PL1"  # Default plumber
                                    elif any(word in issue for word in ["electric", "outlet", "wire", "light", "power", "switch"]):
                                        params[key] = "EL1"  # Default electrician  
                                    elif any(word in issue for word in ["hvac", "heat", "air", "ac", "furnace", "cooling", "heating"]):
                                        params[key] = "HV1"  # Default HVAC
                                    else:
                                        params[key] = "HD1"  # Default handyman
                        else:
                            params[key] = value
            
            # Check what's still missing
            missing_fields = [field for field in required_fields if not params.get(field)]
            
            if missing_fields:
                return {
                    "status": "awaiting_info",
                    "message": result.get("message", f"Thanks! I still need: {', '.join(missing_fields)}. {field_guidance.get(missing_fields[0], '')}"),
                    "params": params
                }
            else:
                return {
                    "status": "ready_to_draft",
                    "message": "Perfect! I have all the information needed. Let me draft the maintenance email for you.",
                    "params": params
                }
        else:
            # Fallback if JSON parsing fails
            return {
                "status": "awaiting_info", 
                "message": f"I need more information. Still missing: {', '.join(missing_fields)}. {field_guidance[missing_fields[0]]}",
                "params": params
            }
            
    except Exception as e:
        return {
            "status": "error",
            "message": f"Sorry, I encountered an error processing your request: {str(e)}",
            "params": params
        }

def draft_maintenance_email(params, query_gemini_func):
    # Get staff info - handle both ID and name inputs
    staff_input = params.get('person_id', '')
    staff_name = staff_input
    
    # If input is an ID, look up the name
    if staff_input in _staff_by_id:
        staff_name = _staff_by_id[staff_input].get('name', staff_input)
    # If input is a name, try to find matching staff member
    else:
        for staff_id, staff_info in _staff_by_id.items():
            if staff_input.lower() in staff_info.get('name', '').lower():
                staff_name = staff_info.get('name', staff_input)
                break
    
    prompt = f"""Please draft a professional maintenance request email with the following details:
    - Issue: {params.get('issue', 'General')}
    - Location: {params.get('location', 'Not specified')}
    - Priority: {params.get('priority', 'Normal')}
    - Assigned to: {staff_name}
    - Access Info: {params.get('access_info', 'Not specified')}
    - Additional notes: {params.get('notes', 'None')}
    
    Format the email with a clear subject line and professional body. Include all relevant details in a structured format."""
    
    response = query_gemini_func(prompt)
    
    # Split response into subject and body
    parts = response.split('\n', 1)
    subject = parts[0].strip()
    body = parts[1].strip() if len(parts) > 1 else response.strip()
    
    return {"subject": subject, "body": body}


# ——————————————————————————————
# 3) Utilities for human review & send
# ——————————————————————————————
def load_email_draft(draft_path):
    """Return the subject+body for editing in your UI."""
    if not os.path.exists(draft_path):
        return {"error": "Draft not found."}
    text = open(draft_path).read()
    return {"status":"loaded", "text": text}


def apply_email_feedback(draft_path, revised_text):
    """Overwrite the draft with manager edits."""
    if not os.path.exists(draft_path):
        return {"error": "Draft not found."}
    with open(draft_path, "w") as f:
        f.write(revised_text)
    return {"status":"revised", "draft_path": draft_path}


def send_email(draft_path, sent_dir="sent_emails"):
    """
    "Send" the email by moving it into a sent/ folder.
    (Or hook up your SMTP client here.)
    """
    if not os.path.exists(draft_path):
        return {"error":"Draft not found."}
    os.makedirs(sent_dir, exist_ok=True)
    fn = os.path.basename(draft_path)
    dest = os.path.join(sent_dir, fn)
    shutil.copyfile(draft_path, dest)
    return {"status":"sent", "sent_path": dest}