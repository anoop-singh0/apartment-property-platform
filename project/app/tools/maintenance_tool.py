# tools/maintenance_tool.py

import os
import uuid
import json
import pandas as pd
import parsedatetime
import datetime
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
def draft_maintenance_email(params, query_gemini_func, output_dir="email_drafts"):
    """
    params must include:
      - ticket_id, unit, issue, urgency, scheduled_time, access_info
      - person_id (one of STAFF_CHOICES keys)

    Returns:
      {
        status: "awaiting_approval" | "error",
        draft_path: "...md",
        email_subject: "...",
        email_body: "..."
      }
    """
    # 1) validate inputs
    missing = [f for f in ["ticket_id","unit","issue","urgency","scheduled_time","access_info","person_id"]
               if not params.get(f)]
    if missing:
        return {"status":"error",
                "error": f"Missing fields: {', '.join(missing)}"}

    pid = params["person_id"]
    if pid not in _staff_by_id:
        return {"status":"error", "error":"Invalid person_id"}

    staff = _staff_by_id[pid]
    # 2) build a single prompt for Gemini

    existing = "\n".join([
        f"- {k}: {params[k]}"
        for k in ["ticket_id", "unit", "issue", "urgency", "scheduled_time", "access_info", "person_id"]
        if params.get(k)
    ])

    prompt = f"""
    You are an AI assistant that helps property managers draft emails to maintenance staff.

    You must gather these 7 fields:
    - ticket_id
    - unit
    - issue
    - urgency
    - scheduled_time
    - access_info
    - person_id

    If you already have some fields from `params`, keep them and ask only for the missing ones.
    Once all 7 are present, return ONLY this JSON:
    {{
    "tool": "draft_maintenance_email",
    "params": {{
        "ticket_id": "...",
        "unit": "...",
        "issue": "...",
        "urgency": "...",
        "scheduled_time": "...",
        "access_info": "...",
        "person_id": "..."
    }}
    }}

    Current known values:
    {existing}

    Now respond to the manager to collect the rest.
    """

    # 3) call Gemini (or your LLM)
    raw_email = query_gemini_func(
        [{"role":"user","content":prompt}],
        max_tokens=500
    )

    # 4) simple parsing: split Subject/Body
    #    (assume Gemini echoes the above Subject line in its reply)
    lines = raw_email.strip().splitlines()
    subject = lines[0].replace("Subject:","").strip() if lines and lines[0].startswith("Subject:") else f"Maintenance {params['ticket_id']} – {params['unit']}"
    body   = "\n".join(lines[1:]).strip()

    # 5) save the draft
    os.makedirs(output_dir, exist_ok=True)
    draft_fn = f"{params['ticket_id']}_{pid}.md"
    draft_path = os.path.join(output_dir, draft_fn)
    with open(draft_path, "w") as f:
        f.write(f"Subject: {subject}\n\n{body}")

    return {
        "status":        "awaiting_approval",
        "draft_path":    draft_path,
        "email_subject": subject,
        "email_body":    body
    }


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
    “Send” the email by moving it into a sent/ folder.
    (Or hook up your SMTP client here.)
    """
    if not os.path.exists(draft_path):
        return {"error":"Draft not found."}
    os.makedirs(sent_dir, exist_ok=True)
    fn = os.path.basename(draft_path)
    dest = os.path.join(sent_dir, fn)
    shutil.copyfile(draft_path, dest)
    return {"status":"sent", "sent_path": dest}
