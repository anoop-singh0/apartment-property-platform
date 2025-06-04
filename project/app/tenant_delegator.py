from tools.scheduler_tool import interactive_handle_and_schedule
from tools.apartment_info_chatbox import answer_apartment_question
import json

def delegate_tenant_tool(user_input: str, params=None, query_gemini_func=None, calendar_service=None, CALENDAR_ID=None):
    if query_gemini_func is None:
        return {"error": "Gemini function not provided."}

    messages = [
        {
            "role": "system",
            "content": (
                "You are a helpful assistant for tenants. Choose the correct tool based only on the user's message.\n"
                "Available tools:\n"
                "- schedule_tour: To schedule apartment tours.\n"
                "- answer_apartment_question: For any question about available apartments.\n"

                "IMPORTANT:DO NOT switch tools in the middle of a conversation unless the user changes topics. Always respond in pure JSON like: {\"tool\": \"maintenance_conversation\"}\n" 
                "Respond ONLY with JSON like: {\"tool\": \"schedule_tour\"}"
            )
        },
        {"role": "user", "content": user_input}
    ]

    response_text = query_gemini_func(messages)
    print("🔍 Gemini Response:", response_text)

    try:
        tool = json.loads(response_text)["tool"]
    except:
        return {"error": "Could not parse tool from Gemini response."}

    if tool == "schedule_tour":
        if calendar_service is None or CALENDAR_ID is None:
            return {"error": "Calendar service not available."}
        return interactive_handle_and_schedule(params, calendar_service, CALENDAR_ID)

    elif tool == "answer_apartment_question":
        return answer_apartment_question(user_input, query_gemini_func)

    return {"error": f"Tool '{tool}' is not available to tenants."}
