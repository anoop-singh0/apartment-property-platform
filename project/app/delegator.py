# import json
# import re
# from tools.listing_generator_tool import (
#     generate_listing,
#     load_draft,
#     publish_listing,
#     request_changes,
#     apply_feedback
# )
# from tools.scheduler_tool import interactive_handle_and_schedule

# from tools.maintenance_tool import (
#     draft_maintenance_email,
#     handle_maintenance_conversation,
#     load_email_draft,
#     apply_email_feedback,
#     send_email
# )
# from tools.apartment_info_chatbox import answer_apartment_question

# from tools.applicant_ranking_tool import evaluate_applicants 

# from tools.image_describer_tool import describe_image
# from tools.contract_generator_tool import generate_contract_pdf





# def extract_json(text):
#     try:
#         return json.loads(text)
#     except json.JSONDecodeError:
#         match = re.search(r"\{.*\}", text, re.DOTALL)
#         if match:
#             try:
#                 return json.loads(match.group(0))
#             except json.JSONDecodeError:
#                 return None
#     return None

# def delegate_tool(user_input: str, params=None, query_gemini_func=None, calendar_service=None, CALENDAR_ID=None):
#     if query_gemini_func is None:
#         return {"error": "Gemini function not provided."}

#     # Step 1: Tool selection via Gemini
#     system_prompt = {
#         "role": "system",
#         "content": (
#             "You are a smart assistant that decides which tool to use based on the user's message.\n"
#             "Available tools:\n"
#             "- schedule_tour: For booking property tours.\n"
#             "- generate_listing: For generating apartment listing drafts.\n"
#             "- load_draft: To load a listing draft by property_id.\n"
#             "- publish_listing: To publish a listing.\n"
#             "- request_changes: To submit feedback and request edits.\n"
#             "- apply_feedback: To apply edits to a draft listing.\n"
#             "- maintenance_conversation: For ANY maintenance requests, repairs, maintenance issues, or problems with units/apartments. Use this for collecting maintenance information and creating work orders.\n"
#             "- load_email_draft: To load and view a maintenance email draft.\n"
#             "- apply_email_feedback: To apply manager edits to a maintenance draft.\n"
#             "- send_email: To send a finalized maintenance email.\n"
#             "- answer_apartment_question: To answer freeform tenant questions about available apartments.\n"
#             "- describe_image: To describe an image based on a provided URL.\n"
#             "- generate_contract: To create a personalized rental agreement in PDF format.\n"
            
#             "IMPORTANT: For ANY mention of maintenance, repairs, fixes, broken items, or unit problems, ALWAYS use 'maintenance_conversation'.\n"
#             "DO NOT switch tools in the middle of a conversation unless the user changes topics. Always respond in pure JSON like: {\"tool\": \"maintenance_conversation\"}\n" 
#             "Respond ONLY with raw JSON like: {\"tool\": \"maintenance_conversation\"}"
#         )
#     }

#     messages = [system_prompt, {"role": "user", "content": user_input}]
#     response_text = query_gemini_func(messages)
    
#     # Add debug logging
#     print(f"🔍 DEBUG - User input: {user_input}")
#     print(f"🔍 DEBUG - Gemini response: {response_text}")

#     tool_call = extract_json(response_text)
#     if not tool_call or "tool" not in tool_call:
#         print(f"🔍 DEBUG - Failed to extract tool from: {response_text}")
#         return {"error": "Failed to detect tool from Gemini response", "raw": response_text}

#     tool = tool_call["tool"]
#     print(f"🔍 DEBUG - Selected tool: {tool}")

#     # === Dispatch logic ===
#     if tool == "schedule_tour":
#         if calendar_service is None or CALENDAR_ID is None:
#             return {"error": "Calendar service or ID not configured"}
#         return interactive_handle_and_schedule(params, calendar_service, CALENDAR_ID)

#     elif tool == "generate_listing":
#         return generate_listing(params, query_gemini_func=query_gemini_func, www_dir="static")

#     elif tool == "load_draft":
#         return load_draft(params["property_id"])

#     elif tool == "publish_listing":
#         return publish_listing(params["property_id"])

#     elif tool == "request_changes":
#         return request_changes(params["property_id"], params.get("feedback", ""))

#     elif tool == "apply_feedback":
#         return apply_feedback(params["property_id"], params["revised_markdown"])
    
#     elif tool == "maintenance_conversation":
#         print(f"🔧 DEBUG - Calling maintenance_conversation with params: {params}")
#         # Handle maintenance conversation flow
#         result = handle_maintenance_conversation(user_input, params, query_gemini_func)
#         print(f"🔧 DEBUG - Maintenance conversation result: {result}")
        
#         # If we have all info, proceed to draft the email
#         if result.get("status") == "ready_to_draft":
#             print("🔧 DEBUG - Ready to draft email")
#             draft_result = draft_maintenance_email(result["params"], query_gemini_func)
#             return {
#                 "status": draft_result.get("status", "awaiting_approval"),
#                 "message": draft_result.get("message", "Email draft created!"),
#                 "params": result["params"]
#             }
#         else:
#             return result

#     elif tool == "load_email_draft":
#         return load_email_draft(params["draft_path"])

#     elif tool == "apply_email_feedback":
#         return apply_email_feedback(params["draft_path"], params["revised_text"])

#     elif tool == "send_email":
#         return send_email(params["draft_path"])
    
#     elif tool == "answer_apartment_question":
#         return answer_apartment_question(user_input, query_gemini_func)
#     elif tool == "evaluate_applicants":  # ✅ NEW TOOL

#         return evaluate_applicants(params, query_gemini_func)
    
#     elif tool == "describe_image":
#         return describe_image(params, query_gemini_func=query_gemini_func)
    
#     elif tool == "generate_contract":
#         return generate_contract_pdf(params, query_gemini_func=query_gemini_func)

#     else:
#         return {"error": f"Unknown tool: {tool}"}
 