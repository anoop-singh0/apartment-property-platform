import json
import re
from tools.listing_generator_tool import (
    generate_listing,
    load_draft,
    publish_listing,
    request_changes,
    apply_feedback
)
from tools.scheduler_tool import interactive_handle_and_schedule

from tools.maintenance_tool import (
    draft_maintenance_email,
    load_email_draft,
    apply_email_feedback,
    send_email
)
from tools.apartment_info_chatbox import answer_apartment_question

from tools.applicant_ranking_tool import evaluate_applicants 

from tools.image_describer_tool import describe_image
from tools.contract_generator_tool import generate_contract_pdf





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

def delegate_tool(user_input: str, params=None, query_gemini_func=None, calendar_service=None, CALENDAR_ID=None):
    if query_gemini_func is None:
        return {"error": "Gemini function not provided."}

    # Step 1: Tool selection via Gemini
    system_prompt = {
        "role": "system",
        "content": (
            "You are a smart assistant that decides which tool to use based on the user's message.\n"
            "Available tools:\n"
            "- schedule_tour: For booking property tours.\n"
            "- generate_listing: For generating apartment listing drafts.\n"
            "- load_draft: To load a listing draft by property_id.\n"
            "- publish_listing: To publish a listing.\n"
            "- request_changes: To submit feedback and request edits.\n"
            "- apply_feedback: To apply edits to a draft listing.\n"
            "- draft_maintenance_email: To draft an email to a maintenance staff member.\n"
            "- load_email_draft: To load and view a maintenance email draft.\n"
            "- apply_email_feedback: To apply manager edits to a maintenance draft.\n"
            "- send_email: To send a finalized maintenance email.\n"
            "- answer_apartment_question: To answer freeform tenant questions about available apartments.\n"
            "- describe_image: To describe an image based on a provided URL.\n"
            "- generate_contract: To create a personalized rental agreement in PDF format.\n"
            
            "DO NOT switch tools in the middle of a conversation unless the user changes topics. Always respond in pure JSON like: {\"tool\": \"schedule_tour\"}\n" 
            "Respond ONLY with raw JSON like: {\"tool\": \"schedule_tour\"}"
        )
    }

    messages = [system_prompt, {"role": "user", "content": user_input}]
    response_text = query_gemini_func(messages)

    tool_call = extract_json(response_text)
    if not tool_call or "tool" not in tool_call:
        return {"error": "Failed to detect tool from Gemini response", "raw": response_text}

    tool = tool_call["tool"]

    # === Dispatch logic ===
    if tool == "schedule_tour":
        if calendar_service is None or CALENDAR_ID is None:
            return {"error": "Calendar service or ID not configured"}
        return interactive_handle_and_schedule(params, calendar_service, CALENDAR_ID)

    elif tool == "generate_listing":
        return generate_listing(params, query_gemini_func=query_gemini_func, www_dir="static")

    elif tool == "load_draft":
        return load_draft(params["property_id"])

    elif tool == "publish_listing":
        return publish_listing(params["property_id"])

    elif tool == "request_changes":
        return request_changes(params["property_id"], params.get("feedback", ""))

    elif tool == "apply_feedback":
        return apply_feedback(params["property_id"], params["revised_markdown"])
    
    elif tool == "draft_maintenance_email":
        return draft_maintenance_email(params, query_gemini_func)

    elif tool == "load_email_draft":
        return load_email_draft(params["draft_path"])

    elif tool == "apply_email_feedback":
        return apply_email_feedback(params["draft_path"], params["revised_text"])

    elif tool == "send_email":
        return send_email(params["draft_path"])
    
    elif tool == "answer_apartment_question":
        return answer_apartment_question(user_input, query_gemini_func)
    elif tool == "evaluate_applicants":  # ✅ NEW TOOL

        return evaluate_applicants(params, query_gemini_func)
    
    elif tool == "describe_image":
        return describe_image(params, query_gemini_func=query_gemini_func)
    
    elif tool == "generate_contract":
        return generate_contract_pdf(params, query_gemini_func=query_gemini_func)

    else:
        return {"error": f"Unknown tool: {tool}"}
 
