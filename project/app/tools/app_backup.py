import sys
import pandas as pd
import os
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from shiny import App, ui, render, reactive
from dotenv import load_dotenv
import shutil
from google.oauth2 import service_account
from googleapiclient.discovery import build
from delegator import delegate_tool
import google.generativeai as genai

load_dotenv()

# === Gemini Setup ===
def query_gemini(messages, model="models/gemini-2.0-flash", temperature=0.4, max_tokens=1000):
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    prompt = "\n".join([msg["content"] for msg in messages])
    generation_config = genai.types.GenerationConfig(
        temperature=temperature,
        max_output_tokens=max_tokens,
    )
    model = genai.GenerativeModel(model_name=model)
    response = model.generate_content(prompt, generation_config=generation_config)
    return response.text

# === Google Calendar Setup ===
SERVICE_ACCOUNT_FILE = "project/app/credentials.json"
SCOPES = ["https://www.googleapis.com/auth/calendar"]
CALENDAR_ID = "c_51cc06d1a8c3ff0b655f296b3aecfb428326478c265e91075ddadd5bdf1c0079@group.calendar.google.com"
credentials = service_account.Credentials.from_service_account_file(
    SERVICE_ACCOUNT_FILE, scopes=SCOPES
)
calendar_service = build("calendar", "v3", credentials=credentials)

# === Apartment Database Setup ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
APARTMENTS_CSV = os.path.join(BASE_DIR, "..", "app/database", "apartments.csv")
if not os.path.exists(APARTMENTS_CSV):
    raise FileNotFoundError("Missing database/apartments.csv")

df_apartments = pd.read_csv(APARTMENTS_CSV)
df_vacant = df_apartments[df_apartments["vacant"].str.lower() == "yes"]
PROPERTY_CHOICES = {
    row["id"]: f'{row["name"]} — {row["bed"]} Bed / {row["bath"]} Bath'
    for _, row in df_vacant.iterrows()
}

# === App UI ===
from shiny import ui

# === App UI ===
app_ui = ui.page_fluid(
    ui.tags.style("""
        .sidebar-panel {
            background-color: #f8f9fa;
            padding: 1rem;
            border-radius: 0.5rem;
            border: 1px solid #dee2e6;
        }
        .main-panel {
            background-color: #ffffff;
            padding: 2rem;
            border-radius: 0.5rem;
            border: 1px solid #dee2e6;
            box-shadow: 0 0 10px rgba(0,0,0,0.05);
        }
    """),
    ui.h2("🏢 Apartment Assistant Dashboard", class_="mb-4"),
    ui.navset_tab(
        ui.nav_panel("Schedule Tour (Chat)",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.input_text_area("chat_input", "Describe your request", rows=5),
                    ui.input_action_button("chat_schedule", "Interpret & Schedule Tour", class_="btn-success"),
                    class_="sidebar-panel"
                ),
                ui.div(
                    ui.output_text_verbatim("chat_result"),
                    class_="main-panel"
                )
            )
        ),
        ui.nav_panel("Generate Listing",
            ui.layout_sidebar(
                ui.sidebar(
                    ui.input_select("property_select", "Choose a unit", choices=PROPERTY_CHOICES),
                    ui.input_file("photo_upload", "Upload Apartment Photo(s)", multiple=True),
                    ui.input_action_button("generate_listing", "📝 Generate Listing", class_="btn-primary mb-3"),
                    ui.input_text_area("revised_listing", "✏️ Edit Listing", rows=15),
                    ui.input_text_area("feedback_text", "💬 Feedback (optional)", rows=3),
                    ui.input_action_button("apply_feedback", "💾 Apply Feedback", class_="btn-info mt-2"),
                    ui.input_action_button("request_changes", "❌ Request Changes", class_="btn-warning mt-2"),
                    ui.input_action_button("publish_listing", "✅ Publish", class_="btn-success mt-2"),
                    class_="sidebar-panel"
                ),
                ui.div(
                    ui.output_ui("listing_markdown"),
                    class_="main-panel"
                )
            )
        )
    )
)


# === Server Logic ===
def server(input, output, session):
    chat_result_val = reactive.Value("")
    chat_history_val = reactive.Value([])
    listing_md_val = reactive.Value("")

    @output
    @render.text
    def chat_result():
        return chat_result_val.get()

    @output
    @render.ui
    def listing_markdown():
        return ui.markdown(listing_md_val.get()) if listing_md_val.get() else ""

    # === Schedule Tour ===
    @reactive.effect
    @reactive.event(input.chat_schedule)
    def do_chat_schedule():
        chat_text = input.chat_input().strip()
        if not chat_text:
            chat_result_val.set("❌ Please enter a message.")
            return

        history = chat_history_val.get()
        history.append({"role": "user", "content": chat_text})
        try:
            params = {
                "chat_history": history,
                "query_gemini_func": query_gemini
            }
            result = delegate_tool(
                user_input=chat_text,
                params=params,
                query_gemini_func=query_gemini,
                calendar_service=calendar_service,
                CALENDAR_ID=CALENDAR_ID
            )
            if result.get("status") == "scheduled":
                chat_result_val.set(result.get("message", f"✅ Tour scheduled!"))
                chat_history_val.set([])
            elif result.get("status") == "awaiting_info":
                history.append({"role": "assistant", "content": result["message"]})
                chat_result_val.set(f"🤖 {result['message']}")
                chat_history_val.set(history)
            elif "error" in result:
                chat_result_val.set(f"❌ {result['error']}")
            else:
                chat_result_val.set("⚠️ Gemini couldn't parse all necessary info.")
        except Exception as e:
            chat_result_val.set(f"❌ Error: {e}")

    # === Generate Listing ===
    @reactive.effect
    @reactive.event(input.generate_listing)
    def do_generate_listing():
        selected_id = input.property_select()
        match = df_apartments[df_apartments["id"] == selected_id]
        if match.empty:
            listing_md_val.set("[Selected property not found in database]")
            return

        photos = input.photo_upload() or []
        static_dir = "static"
        os.makedirs(static_dir, exist_ok=True)
        saved_photos = []
        for f in photos:
            fname = os.path.basename(f["datapath"])
            dest_path = os.path.join(static_dir, fname)
            shutil.copyfile(f["datapath"], dest_path)
            saved_photos.append({"datapath": dest_path})

        params = {
            "tool": "generate_listing",
            "params": {
                "property_id": selected_id,
                "photos": saved_photos
            }
        }

        try:
            result = delegate_tool("generate_listing", params=params["params"], query_gemini_func=query_gemini)
            if "listing_markdown" in result:
                listing_md_val.set(result["listing_markdown"])
            else:
                listing_md_val.set(f"❌ Error: {result.get('error', 'Unknown error')}")
        except Exception as e:
            listing_md_val.set(f"❌ Error: {e}")

    # === Apply Feedback ===
    @reactive.effect
    @reactive.event(input.apply_feedback)
    def apply_feedback():
        property_id = input.property_select()
        revised = input.revised_listing()
        result = delegate_tool(
            "apply_feedback",
            params={"property_id": property_id, "revised_markdown": revised},
            query_gemini_func=query_gemini
        )
        listing_md_val.set(result.get("message", result.get("error", "❌ Failed to apply feedback.")))

    # === Request Changes ===
    @reactive.effect
    @reactive.event(input.request_changes)
    def request_changes():
        property_id = input.property_select()
        feedback = input.feedback_text()
        result = delegate_tool(
            "request_changes",
            params={"property_id": property_id, "feedback": feedback},
            query_gemini_func=query_gemini
        )
        listing_md_val.set(result.get("message", result.get("error", "❌ Failed to submit feedback.")))

    # === Publish Listing ===
    @reactive.effect
    @reactive.event(input.publish_listing)
    def publish_listing():
        property_id = input.property_select()
        result = delegate_tool(
            "publish_listing",
            params={"property_id": property_id},
            query_gemini_func=query_gemini
        )
        listing_md_val.set(result.get("message", result.get("error", "❌ Failed to publish listing.")))

# === Run App ===
app = App(app_ui, server)

from shiny import run_app
if __name__ == "__main__":
    run_app(app, reload=False)
