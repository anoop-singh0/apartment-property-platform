# import os
# import shutil
# import pandas as pd
# from shiny import reactive, render
# from delegator import delegate_tool
# from google.oauth2 import service_account
# from googleapiclient.discovery import build
# import google.generativeai as genai
# from dotenv import load_dotenv
# from shiny import ui, reactive, render

# load_dotenv()

# # === Gemini wrapper ===
# def query_gemini(messages, model="models/gemini-2.0-flash", temperature=0.4, max_tokens=1000):
#     genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
#     prompt = "\n".join([msg["content"] for msg in messages])
#     generation_config = genai.types.GenerationConfig(
#         temperature=temperature,
#         max_output_tokens=max_tokens,
#     )
#     model = genai.GenerativeModel(model_name=model)
#     return model.generate_content(prompt, generation_config=generation_config).text

# def build_server(input, output, session, current_page):
#     # === Google Calendar Setup ===
#     SERVICE_ACCOUNT_FILE = "project/app/credentials.json"
#     SCOPES = ["https://www.googleapis.com/auth/calendar"]
#     CALENDAR_ID = "c_51cc06d1a8c3ff0b655f296b3aecfb428326478c265e91075ddadd5bdf1c0079@group.calendar.google.com"
#     credentials = service_account.Credentials.from_service_account_file(
#         SERVICE_ACCOUNT_FILE, scopes=SCOPES
#     )
#     calendar_service = build("calendar", "v3", credentials=credentials)

#     # === Chat State ===
#     chat_output_val = reactive.Value("")
#     chat_history_val = reactive.Value([])

#     @output
#     @render.text
#     def chat_response():
#         return chat_output_val.get()

#     @reactive.effect
#     @reactive.event(input.chat_submit)
#     def handle_chat():
#         chat_text = input.chat_input().strip()
#         if not chat_text:
#             chat_output_val.set("❌ Please enter a message.")
#             return

#         history = chat_history_val.get()
#         history.append({"role": "user", "content": chat_text})

#         try:
#             result = delegate_tool(
#                 user_input=chat_text,
#                 params={
#                     "chat_history": history,
#                     "query_gemini_func": query_gemini
#                 },
#                 query_gemini_func=query_gemini,
#                 calendar_service=calendar_service,
#                 CALENDAR_ID=CALENDAR_ID
#             )

#             if result.get("status") == "scheduled":
#                 chat_output_val.set(result.get("message", "✅ Tour scheduled!"))
#                 chat_history_val.set([])
#             elif result.get("status") == "awaiting_info":
#                 history.append({"role": "assistant", "content": result["message"]})
#                 chat_output_val.set(f"🤖 {result['message']}")
#                 chat_history_val.set(history)
#             elif "error" in result:
#                 chat_output_val.set(f"❌ {result['error']}")
#             elif "message" in result:
#                 chat_output_val.set(result["message"])
#             else:
#                 chat_output_val.set("⚠️ Gemini couldn't parse all necessary info.")
#         except Exception as e:
#             chat_output_val.set(f"❌ Error: {str(e)}")

#     # === Page navigation ===
#     @reactive.effect
#     @reactive.event(input.go_back)
#     def _():
#         current_page.set("landing")

#     @reactive.effect
#     @reactive.event(input.go_manager)
#     def _():
#         current_page.set("manager")

#     @reactive.effect
#     @reactive.event(input.go_tenant)
#     def _():
#         current_page.set("tenant")

#     # === Manager: Generate Listing ===
#     BASE_DIR = os.path.dirname(os.path.abspath(__file__))
#     APARTMENTS_CSV = os.path.join(BASE_DIR, "..", "app/database/apartments.csv")
#     df_apartments = pd.read_csv(APARTMENTS_CSV)
#     listing_md_val = reactive.Value("")

#     @output
#     @render.ui
#     def listing_markdown():
#         return ui.markdown(listing_md_val.get()) if listing_md_val.get() else ""

#     @reactive.effect
#     @reactive.event(input.generate_listing)
#     def do_generate_listing():
#         selected_id = input.property_select()
#         match = df_apartments[df_apartments["id"] == selected_id]
#         if match.empty:
#             listing_md_val.set("[❌ Selected property not found in database]")
#             return

#         photos = input.photo_upload() or []
#         static_dir = "app/static"
#         os.makedirs(static_dir, exist_ok=True)
#         saved_photos = []
#         for f in photos:
#             fname = os.path.basename(f["datapath"])
#             dest_path = os.path.join(static_dir, fname)
#             shutil.copyfile(f["datapath"], dest_path)
#             saved_photos.append({"datapath": dest_path})

#         try:
#             result = delegate_tool(
#                 "generate_listing",
#                 params={"property_id": selected_id, "photos": saved_photos},
#                 query_gemini_func=query_gemini
#             )
#             if "listing_markdown" in result:
#                 listing_md_val.set(result["listing_markdown"])
#             else:
#                 listing_md_val.set(f"❌ Error: {result.get('error', 'Unknown error')}")
#         except Exception as e:
#             listing_md_val.set(f"❌ Error: {str(e)}")

#     BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#     CSV_PATH = os.path.join(BASE_DIR, "app/database", "monthly_tracker.csv")
#     df_monthly = pd.read_csv(CSV_PATH)

#     @output
#     @render.plot
#     def revenue_plot():
#         import matplotlib.pyplot as plt
#         monthly = df_monthly.groupby("month")["rent_received"].sum()
#         plt.plot(monthly.index, monthly.values, marker="o")
#         plt.title("Monthly Revenue")
#         plt.xlabel("Month")
#         plt.ylabel("Revenue ($)")
#         plt.xticks(rotation=45)
#         plt.tight_layout()

#     @output
#     @render.plot
#     def costs_plot():
#         import matplotlib.pyplot as plt
#         monthly_costs = df_monthly[["month", "water", "maintenance"]].copy()
#         monthly_costs["total_cost"] = monthly_costs[["water", "maintenance"]].sum(axis=1)
#         monthly = monthly_costs.groupby("month")["total_cost"].sum()
#         plt.plot(monthly.index, monthly.values, marker="o", color="red")
#         plt.title("Monthly Costs")
#         plt.xlabel("Month")
#         plt.ylabel("Costs ($)")
#         plt.xticks(rotation=45)
#         plt.tight_layout()

#     @output
#     @render.plot
#     def income_plot():
#         import matplotlib.pyplot as plt
#         monthly = df_monthly.groupby("month").agg({
#             "rent_received": "sum",
#             "water": "sum",
#             "maintenance": "sum"
#         })
#         monthly["income"] = monthly["rent_received"] - (monthly["water"] + monthly["maintenance"])
#         plt.plot(monthly.index, monthly["income"], marker="o", color="green")
#         plt.title("Monthly Net Income")
#         plt.xlabel("Month")
#         plt.ylabel("Net Income ($)")
#         plt.xticks(rotation=45)
#         plt.tight_layout()

#     @output
#     @render.plot
#     def vacancy_plot():
#         import matplotlib.pyplot as plt
#         # For each month, count total apartments and vacant apartments
#         monthly_counts = df_monthly.groupby("month").agg(
#             total_apartments=("apartment_id", "nunique"),
#             vacant_apartments=("rent_received", lambda x: (x == 0).sum())
#         )
#         monthly_counts["occupied_apartments"] = monthly_counts["total_apartments"] - monthly_counts["vacant_apartments"]

#         plt.plot(monthly_counts.index, monthly_counts["total_apartments"], marker="o", label="Total Apartments", color="gray")
#         plt.plot(monthly_counts.index, monthly_counts["vacant_apartments"], marker="o", label="Vacant Apartments", color="red")
#         plt.plot(monthly_counts.index, monthly_counts["occupied_apartments"], marker="o", label="Occupied Apartments", color="green")
#         plt.title("Apartment Occupancy Status per Month")
#         plt.xlabel("Month")
#         plt.ylabel("Number of Apartments")
#         plt.legend()
#         plt.xticks(rotation=45)
#         plt.tight_layout()

# #==== Maintenance Tools ====
#     maintenance_chat = ui.Chat(id="maintenance_chat")
#     maintenance_memory = reactive.Value({})

#     @maintenance_chat.on_user_submit
#     async def handle_maintenance_chat(user_input: str):
#         history = [{"role": "user", "content": user_input}]
#         current = maintenance_memory.get()

#         try:
#             result = delegate_tool(
#                 user_input=user_input,
#                 params={**current, "chat_history": history, "query_gemini_func": query_gemini},
#                 query_gemini_func=query_gemini
#             )

#             if result.get("status") == "awaiting_info":
#                 await maintenance_chat.append_message(result["message"])
#                 # Keep building params interactively
#                 current.update(result.get("params", {}))
#                 maintenance_memory.set(current)

#             elif result.get("status") == "awaiting_approval":
#                 await maintenance_chat.append_message(f"✅ Email draft created!\n\nSubject: {result['email_subject']}")
#                 maintenance_memory.set({})  # Reset memory

#             elif result.get("status") == "sent":
#                 await maintenance_chat.append_message("📤 Email sent successfully!")
#                 maintenance_memory.set({})

#             elif "error" in result:
#                 await maintenance_chat.append_message(f"❌ {result['error']}")

#             else:
#                 await maintenance_chat.append_message("✅ Maintenance task completed.")

#         except Exception as e:
#             await maintenance_chat.append_message(f"❌ Unexpected error: {str(e)}")


# import os
# import shutil
# import pandas as pd
# from shiny import ui, reactive, render
# from delegator import delegate_tool
# from dotenv import load_dotenv
# import google.generativeai as genai
# from google.oauth2 import service_account
# from googleapiclient.discovery import build

# load_dotenv()

# # === Gemini Setup ===
# def query_gemini(messages, model="models/gemini-2.0-flash", temperature=0.4, max_tokens=1000):
#     genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
#     prompt = "\n".join([msg["content"] for msg in messages])
#     config = genai.types.GenerationConfig(temperature=temperature, max_output_tokens=max_tokens)
#     model = genai.GenerativeModel(model_name=model)
#     return model.generate_content(prompt, generation_config=config).text


# def build_server(input, output, session, current_page):
#     # === Google Calendar Setup ===
#     SERVICE_ACCOUNT_FILE = "project/app/credentials.json"
#     SCOPES = ["https://www.googleapis.com/auth/calendar"]
#     CALENDAR_ID = "c_51cc06d1a8c3ff0b655f296b3aecfb428326478c265e91075ddadd5bdf1c0079@group.calendar.google.com"
#     credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
#     calendar_service = build("calendar", "v3", credentials=credentials)

#     # === Page navigation ===
#     @reactive.effect
#     @reactive.event(input.go_back)
#     def _(): current_page.set("landing")

#     @reactive.effect
#     @reactive.event(input.go_manager)
#     def _(): current_page.set("manager")

#     @reactive.effect
#     @reactive.event(input.go_tenant)
#     def _(): current_page.set("tenant")

#     # === Tenant Chat (Gemini-powered apartment assistant) ===
#     tenant_chat = ui.Chat(id="tenant_chat")
#     tenant_memory = reactive.Value({})

#     @tenant_chat.on_user_submit
#     async def _(user_input: str):
#         memory = tenant_memory.get()
#         try:
#             result = delegate_tool(
#                 user_input=user_input,
#                 params={**memory, "chat_history": [{"role": "user", "content": user_input}], "query_gemini_func": query_gemini},
#                 query_gemini_func=query_gemini,
#                 calendar_service=calendar_service,
#                 CALENDAR_ID=CALENDAR_ID
#             )
#             if result.get("status") == "awaiting_info":
#                 await tenant_chat.append_message(result["message"])
#                 memory.update(result.get("params", {}))
#                 tenant_memory.set(memory)
#             elif result.get("status") in ("scheduled", "answered", "awaiting_approval"):
#                 await tenant_chat.append_message(result["message"])
#                 tenant_memory.set({})
#             elif "error" in result:
#                 await tenant_chat.append_message(f"❌ {result['error']}")
#             else:
#                 await tenant_chat.append_message("🤖 I'm not sure how to help with that.")
#         except Exception as e:
#             await tenant_chat.append_message(f"❌ Error: {str(e)}")

#     # === Maintenance Chat ===
#     maintenance_chat = ui.Chat(id="maintenance_chat")
#     maintenance_memory = reactive.Value({})

#     @maintenance_chat.on_user_submit
#     async def _(user_input: str):
#         history = [{"role": "user", "content": user_input}]
#         memory = maintenance_memory.get()

#         try:
#             result = delegate_tool(
#                 user_input=user_input,
#                 params={**memory, "chat_history": history, "query_gemini_func": query_gemini},
#                 query_gemini_func=query_gemini
#             )
#             await maintenance_chat.append_message(result["message"])

#             if result.get("status") in ("awaiting_approval", "sent"):
#                 maintenance_memory.set({})
#             elif result.get("params"):
#                 memory.update(result["params"])
#                 maintenance_memory.set(memory)

#         except Exception as e:
#             await maintenance_chat.append_message(f"❌ Error: {str(e)}")

#     # === Manager: Generate Listing ===
#     listing_md_val = reactive.Value("")
#     BASE_DIR = os.path.dirname(os.path.abspath(__file__))
#     APARTMENTS_CSV = os.path.join(BASE_DIR, "..", "app/database", "apartments.csv")
#     df_apartments = pd.read_csv(APARTMENTS_CSV)

#     @output
#     @render.ui
#     def listing_markdown():
#         return ui.markdown(listing_md_val.get()) if listing_md_val.get() else ""

#     @reactive.effect
#     @reactive.event(input.generate_listing)
#     def do_generate_listing():
#         selected_id = input.property_select()
#         match = df_apartments[df_apartments["id"] == selected_id]
#         if match.empty:
#             listing_md_val.set("[❌ Selected property not found in database]")
#             return

#         photos = input.photo_upload() or []
#         static_dir = "app/static"
#         os.makedirs(static_dir, exist_ok=True)
#         saved_photos = []
#         for f in photos:
#             fname = os.path.basename(f["datapath"])
#             dest_path = os.path.join(static_dir, fname)
#             shutil.copyfile(f["datapath"], dest_path)
#             saved_photos.append({"datapath": dest_path})

#         try:
#             result = delegate_tool(
#                 user_input="Generate a listing",  # allows Gemini to detect tool
#                 params={"property_id": selected_id, "photos": saved_photos},
#                 query_gemini_func=query_gemini
#             )
#             if "listing_markdown" in result:
#                 listing_md_val.set(result["listing_markdown"])
#             else:
#                 listing_md_val.set(f"❌ {result.get('error', 'Unknown error')}")
#         except Exception as e:
#             listing_md_val.set(f"❌ Error: {str(e)}")

#     # === Manager: Plots ===
#     df_monthly = pd.read_csv(os.path.join(BASE_DIR, "..", "app/database/monthly_tracker.csv"))

#     @output
#     @render.plot
#     def revenue_plot():
#         import matplotlib.pyplot as plt
#         monthly = df_monthly.groupby("month")["rent_received"].sum()
#         plt.plot(monthly.index, monthly.values, marker="o")
#         plt.title("Monthly Revenue")
#         plt.xlabel("Month")
#         plt.ylabel("Revenue ($)")
#         plt.xticks(rotation=45)
#         plt.tight_layout()

#     @output
#     @render.plot
#     def costs_plot():
#         import matplotlib.pyplot as plt
#         monthly_costs = df_monthly[["month", "water", "maintenance"]].copy()
#         monthly_costs["total_cost"] = monthly_costs[["water", "maintenance"]].sum(axis=1)
#         monthly = monthly_costs.groupby("month")["total_cost"].sum()
#         plt.plot(monthly.index, monthly.values, marker="o", color="red")
#         plt.title("Monthly Costs")
#         plt.xlabel("Month")
#         plt.ylabel("Costs ($)")
#         plt.xticks(rotation=45)
#         plt.tight_layout()

#     @output
#     @render.plot
#     def income_plot():
#         import matplotlib.pyplot as plt
#         monthly = df_monthly.groupby("month").agg({
#             "rent_received": "sum",
#             "water": "sum",
#             "maintenance": "sum"
#         })
#         monthly["income"] = monthly["rent_received"] - (monthly["water"] + monthly["maintenance"])
#         plt.plot(monthly.index, monthly["income"], marker="o", color="green")
#         plt.title("Monthly Net Income")
#         plt.xlabel("Month")
#         plt.ylabel("Net Income ($)")
#         plt.xticks(rotation=45)
#         plt.tight_layout()

#     @output
#     @render.plot
#     def vacancy_plot():
#         import matplotlib.pyplot as plt
#         monthly_counts = df_monthly.groupby("month").agg(
#             total_apartments=("apartment_id", "nunique"),
#             vacant_apartments=("rent_received", lambda x: (x == 0).sum())
#         )
#         monthly_counts["occupied_apartments"] = monthly_counts["total_apartments"] - monthly_counts["vacant_apartments"]

#         plt.plot(monthly_counts.index, monthly_counts["total_apartments"], marker="o", label="Total Apartments", color="gray")
#         plt.plot(monthly_counts.index, monthly_counts["vacant_apartments"], marker="o", label="Vacant Apartments", color="red")
#         plt.plot(monthly_counts.index, monthly_counts["occupied_apartments"], marker="o", label="Occupied Apartments", color="green")
#         plt.title("Apartment Occupancy Status per Month")
#         plt.xlabel("Month")
#         plt.ylabel("Number of Apartments")
#         plt.legend()
#         plt.xticks(rotation=45)
#         plt.tight_layout()


import os
import shutil
import pandas as pd
from shiny import ui, reactive, render
from delegator import delegate_tool
from dotenv import load_dotenv
import google.generativeai as genai
from google.oauth2 import service_account
from googleapiclient.discovery import build

load_dotenv()

# # === Gemini Wrapper ===
# def query_gemini(messages, model="models/gemini-2.0-flash", temperature=0.4, max_tokens=1000):
#     genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
#     prompt = "\n".join([msg["content"] for msg in messages])
#     config = genai.types.GenerationConfig(temperature=temperature, max_output_tokens=max_tokens)
#     model = genai.GenerativeModel(model_name=model)
#     return model.generate_content(prompt, generation_config=config).text


# def build_server(input, output, session, current_page):
#     # === Google Calendar Setup ===
#     SERVICE_ACCOUNT_FILE = "project/app/credentials.json"
#     SCOPES = ["https://www.googleapis.com/auth/calendar"]
#     CALENDAR_ID = "c_51cc06d1a8c3ff0b655f296b3aecfb428326478c265e91075ddadd5bdf1c0079@group.calendar.google.com"
#     credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
#     calendar_service = build("calendar", "v3", credentials=credentials)

#     # === Page Navigation ===
#     @reactive.effect
#     @reactive.event(input.go_back)
#     def _(): current_page.set("landing")

#     @reactive.effect
#     @reactive.event(input.go_manager)
#     def _(): current_page.set("manager")

#     @reactive.effect
#     @reactive.event(input.go_tenant)
#     def _(): current_page.set("tenant")

#     # === Tenant Chat: Apartments + Scheduling ===
#     tenant_chat = ui.Chat(id="tenant_chat")

#     # Track structured input memory for schedule_tour and apartment queries
#     tenant_memory = reactive.Value({
#         "name": None,
#         "contact": None,
#         "time": None,
#         "unit": None,
#         "notes": None
#     })

#     @tenant_chat.on_user_submit
#     async def _(user_input: str):
#         memory = tenant_memory.get()

#         try:
#             # Call delegate_tool with memory + history
#             result = delegate_tool(
#                 user_input=user_input,
#                 params={
#                     **memory,
#                     "chat_history": [{"role": "user", "content": user_input}],
#                     "query_gemini_func": query_gemini
#                 },
#                 query_gemini_func=query_gemini,
#                 calendar_service=calendar_service,
#                 CALENDAR_ID=CALENDAR_ID
#             )

#             # Send Gemini response to the chat
#             await tenant_chat.append_message(result.get("message", "🤖 I'm not sure how to help with that."))

#             # Merge updated fields into memory if needed
#             if result.get("status") == "awaiting_info" and result.get("params"):
#                 updated = {**memory, **result["params"]}

#                 # Normalize unit (strip "unit", lowercase, trim)
#                 unit = updated.get("unit")
#                 if unit:
#                     updated["unit"] = unit.lower().replace("unit", "").strip()

#                 tenant_memory.set(updated)

#             elif result.get("status") in ("scheduled", "answered", "awaiting_approval"):
#                 # Reset memory if task is complete
#                 tenant_memory.set({k: None for k in memory})

#         except Exception as e:
#             await tenant_chat.append_message(f"❌ Error: {str(e)}")



#     # === Maintenance Chat ===
#     maintenance_chat = ui.Chat(id="maintenance_chat")
#     maintenance_memory = reactive.Value({})

#     @maintenance_chat.on_user_submit
#     async def _(user_input: str):
#         memory = maintenance_memory.get()
#         try:
#             result = delegate_tool(
#                 user_input=user_input,
#                 params={**memory, "chat_history": [{"role": "user", "content": user_input}], "query_gemini_func": query_gemini},
#                 query_gemini_func=query_gemini
#             )
#             await maintenance_chat.append_message(result.get("message", "✅ Maintenance task completed."))

#             if result.get("status") in ("awaiting_approval", "sent"):
#                 maintenance_memory.set({})
#             elif result.get("status") == "awaiting_info" and result.get("params"):
#                 memory.update(result["params"])
#                 maintenance_memory.set(memory)
#         except Exception as e:
#             await maintenance_chat.append_message(f"❌ Error: {str(e)}")

#     # === Manager: Generate Listing ===
#     listing_md_val = reactive.Value("")
#     BASE_DIR = os.path.dirname(os.path.abspath(__file__))
#     APARTMENTS_CSV = os.path.join(BASE_DIR, "..", "app/database", "apartments.csv")
#     df_apartments = pd.read_csv(APARTMENTS_CSV)

#     @output
#     @render.ui
#     def listing_markdown():
#         return ui.markdown(listing_md_val.get()) if listing_md_val.get() else ""

#     @reactive.effect
#     @reactive.event(input.generate_listing)
#     def do_generate_listing():
#         selected_id = input.property_select()
#         match = df_apartments[df_apartments["id"] == selected_id]
#         if match.empty:
#             listing_md_val.set("[❌ Selected property not found in database]")
#             return

#         photos = input.photo_upload() or []
#         static_dir = "app/static"
#         os.makedirs(static_dir, exist_ok=True)
#         saved_photos = []
#         for f in photos:
#             fname = os.path.basename(f["datapath"])
#             dest_path = os.path.join(static_dir, fname)
#             shutil.copyfile(f["datapath"], dest_path)
#             saved_photos.append({"datapath": dest_path})

#         try:
#             result = delegate_tool(
#                 user_input="Generate a listing",
#                 params={"property_id": selected_id, "photos": saved_photos},
#                 query_gemini_func=query_gemini
#             )
#             listing_md_val.set(result.get("listing_markdown", f"❌ {result.get('error', 'Unknown error')}"))
#         except Exception as e:
#             listing_md_val.set(f"❌ Error: {str(e)}")

#     # === Manager: Analytics Plots ===
#     df_monthly = pd.read_csv(os.path.join(BASE_DIR, "..", "app/database/monthly_tracker.csv"))

#     @output
#     @render.plot
#     def revenue_plot():
#         import matplotlib.pyplot as plt
#         monthly = df_monthly.groupby("month")["rent_received"].sum()
#         plt.plot(monthly.index, monthly.values, marker="o")
#         plt.title("Monthly Revenue")
#         plt.xlabel("Month")
#         plt.ylabel("Revenue ($)")
#         plt.xticks(rotation=45)
#         plt.tight_layout()

#     @output
#     @render.plot
#     def costs_plot():
#         import matplotlib.pyplot as plt
#         monthly_costs = df_monthly.copy()
#         monthly_costs["total_cost"] = monthly_costs[["water", "maintenance"]].sum(axis=1)
#         grouped = monthly_costs.groupby("month")["total_cost"].sum()
#         plt.plot(grouped.index, grouped.values, marker="o", color="red")
#         plt.title("Monthly Costs")
#         plt.xlabel("Month")
#         plt.ylabel("Costs ($)")
#         plt.xticks(rotation=45)
#         plt.tight_layout()

#     @output
#     @render.plot
#     def income_plot():
#         import matplotlib.pyplot as plt
#         grouped = df_monthly.groupby("month").agg({
#             "rent_received": "sum",
#             "water": "sum",
#             "maintenance": "sum"
#         })
#         grouped["net_income"] = grouped["rent_received"] - (grouped["water"] + grouped["maintenance"])
#         plt.plot(grouped.index, grouped["net_income"], marker="o", color="green")
#         plt.title("Monthly Net Income")
#         plt.xlabel("Month")
#         plt.ylabel("Income ($)")
#         plt.xticks(rotation=45)
#         plt.tight_layout()

#     @output
#     @render.plot
#     def vacancy_plot():
#         import matplotlib.pyplot as plt
#         grouped = df_monthly.groupby("month").agg(
#             total_apartments=("apartment_id", "nunique"),
#             vacant_apartments=("rent_received", lambda x: (x == 0).sum())
#         )
#         grouped["occupied_apartments"] = grouped["total_apartments"] - grouped["vacant_apartments"]
#         plt.plot(grouped.index, grouped["total_apartments"], marker="o", label="Total", color="gray")
#         plt.plot(grouped.index, grouped["vacant_apartments"], marker="o", label="Vacant", color="red")
#         plt.plot(grouped.index, grouped["occupied_apartments"], marker="o", label="Occupied", color="green")
#         plt.title("Occupancy Overview")
#         plt.xlabel("Month")
#         plt.ylabel("Units")
#         plt.legend()
#         plt.xticks(rotation=45)
#         plt.tight_layout()


# ...[all existing imports]...
from shiny import ui, reactive, render
from delegator import delegate_tool
from dotenv import load_dotenv
import google.generativeai as genai
from google.oauth2 import service_account
from googleapiclient.discovery import build


load_dotenv()

def query_gemini(messages, model="models/gemini-2.0-flash", temperature=0.4, max_tokens=1000):
    genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
    prompt = "\n".join([msg["content"] for msg in messages])
    config = genai.types.GenerationConfig(temperature=temperature, max_output_tokens=max_tokens)
    model = genai.GenerativeModel(model_name=model)
    return model.generate_content(prompt, generation_config=config).text


def build_server(input, output, session, current_page):
    # === Calendar Setup ===
    SERVICE_ACCOUNT_FILE = "project/app/credentials.json"
    SCOPES = ["https://www.googleapis.com/auth/calendar"]
    CALENDAR_ID = "c_51cc06d1a8c3ff0b655f296b3aecfb428326478c265e91075ddadd5bdf1c0079@group.calendar.google.com"
    credentials = service_account.Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    calendar_service = build("calendar", "v3", credentials=credentials)

    # === Navigation ===
    @reactive.effect
    @reactive.event(input.go_back)
    def _(): current_page.set("landing")

    @reactive.effect
    @reactive.event(input.go_manager)
    def _(): current_page.set("manager")

    @reactive.effect
    @reactive.event(input.go_tenant)
    def _(): current_page.set("tenant")

    # === Tenant Chat ===
    tenant_chat = ui.Chat(id="tenant_chat")
    tenant_memory = reactive.Value({
        "name": None, "contact": None, "time": None, "unit": None, "notes": None
    })

    @tenant_chat.on_user_submit
    async def _(user_input: str):
        memory = tenant_memory.get()
        try:
            result = delegate_tool(
                user_input=user_input,
                params={
                    **memory,
                    "chat_history": [{"role": "user", "content": user_input}],
                    "query_gemini_func": query_gemini
                },
                query_gemini_func=query_gemini,
                calendar_service=calendar_service,
                CALENDAR_ID=CALENDAR_ID
            )

            await tenant_chat.append_message(result.get("message", "🤖 I'm not sure how to help."))

            if result.get("status") == "awaiting_info" and result.get("params"):
                updated = {**memory, **result["params"]}
                if updated.get("unit"):
                    updated["unit"] = updated["unit"].lower().replace("unit", "").strip()
                tenant_memory.set(updated)
            elif result.get("status") in ("scheduled", "answered", "awaiting_approval"):
                tenant_memory.set({k: None for k in memory})
        except Exception as e:
            await tenant_chat.append_message(f"❌ Error: {str(e)}")

    # === Maintenance Chat ===
    maintenance_chat = ui.Chat(id="maintenance_chat")
    maintenance_memory = reactive.Value({})

    @maintenance_chat.on_user_submit
    async def _(user_input: str):
        memory = maintenance_memory.get()
        try:
            result = delegate_tool(
                user_input=user_input,
                params={**memory, "chat_history": [{"role": "user", "content": user_input}], "query_gemini_func": query_gemini},
                query_gemini_func=query_gemini
            )
            await maintenance_chat.append_message(result.get("message", "✅ Maintenance task complete."))
            if result.get("status") in ("awaiting_approval", "sent"):
                maintenance_memory.set({})
            elif result.get("status") == "awaiting_info" and result.get("params"):
                memory.update(result["params"])
                maintenance_memory.set(memory)
        except Exception as e:
            await maintenance_chat.append_message(f"❌ Error: {str(e)}")

    # === Applicant Scoring Chat ===
    applicant_chat = ui.Chat(id="applicant_chat")
    applicant_memory = reactive.Value({})

    @applicant_chat.on_user_submit
    async def _(user_input: str):
        try:
            result = delegate_tool(
                user_input=user_input,
                params={"chat_history": [{"role": "user", "content": user_input}], "query_gemini_func": query_gemini},
                query_gemini_func=query_gemini
            )
            await applicant_chat.append_message(result.get("message", "📊 Scoring complete."))
        except Exception as e:
            await applicant_chat.append_message(f"❌ Error: {str(e)}")

    # === Applicant Ranking Chat ===
    ranking_chat = ui.Chat(id="ranking_chat")
    ranking_memory = reactive.Value({})

    @ranking_chat.on_user_submit
    async def _(user_input: str):
        try:
            result = delegate_tool(
                user_input=user_input,
                params={"chat_history": [{"role": "user", "content": user_input}], "query_gemini_func": query_gemini},
                query_gemini_func=query_gemini
            )
            await ranking_chat.append_message(result.get("message", "📋 Ranking complete."))
        except Exception as e:
            await ranking_chat.append_message(f"❌ Error: {str(e)}")

    # === Manager: Listing + Dashboard ===
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    APARTMENTS_CSV = os.path.join(BASE_DIR, "..", "app/database", "apartments.csv")
    df_apartments = pd.read_csv(APARTMENTS_CSV)
    listing_md_val = reactive.Value("")


    @output
    @render.text
    def listing_markdown():
        return listing_md_val.get() or ""

    @output
    @render.text
    def listing_text():
        return listing_md_val.get()

    @reactive.effect
    @reactive.event(input.generate_listing)
    def do_generate_listing():
        selected_id = input.property_select()
        match = df_apartments[df_apartments["id"] == selected_id]
        if match.empty:
            listing_md_val.set("[❌ Selected property not found in database]")
            return

        photos = input.photo_upload() or []
        static_dir = "app/static"
        os.makedirs(static_dir, exist_ok=True)
        saved_photos = []
        for f in photos:
            fname = os.path.basename(f["datapath"])
            dest_path = os.path.join(static_dir, fname)
            shutil.copyfile(f["datapath"], dest_path)
            saved_photos.append({"datapath": dest_path})

        try:
            result = delegate_tool(
                user_input="generate_listing",
                params={"property_id": selected_id, "photos": saved_photos},
                query_gemini_func=query_gemini
            )

            # ✅ Replace this line:
            # listing_md_val.set(result)

            # ✅ With this:
            listing_md_val.set(f"{result['message']}\n\n{result['listing_markdown']}")

        except Exception as e:
            listing_md_val.set(f"❌ Error: {str(e)}")


    # # === Manager: Charts ===
    # df_monthly = pd.read_csv(os.path.join(BASE_DIR, "..", "app/database/monthly_tracker.csv"))

    # df_monthly["month"] = pd.to_datetime(df_monthly["month"], format="%Y-%m")
    # df_monthly["year"] = df_monthly["month"].dt.year
    # df_monthly["month_name"] = df_monthly["month"].dt.strftime("%B")

    # year = input.filter_year()
    # month = input.filter_month()

    # filtered_df = df_monthly.copy()
    # if year:
    #     filtered_df = filtered_df[filtered_df["year"] == int(year)]
    # if month:
    #     filtered_df = filtered_df[filtered_df["month_name"] == month]

    # @reactive.Calc
    # def selected_year():
    #     return input.overview_year()

    # @reactive.Calc
    # def selected_month():
    #     return input.overview_month()

    # @reactive.Calc
    # def selected_year():
    #     return input.overview_year()

    # @reactive.Calc
    # def selected_month():
    #     return input.overview_month()
    
    # @reactive.Calc
    # def filtered_df():
    #     if selected_year() == "Overall":
    #         return df_monthly
    #     elif selected_month() == "Overall":
    #         return df_monthly[df_monthly["year"] == selected_year()]
    #     else:
    #         return df_monthly[
    #             (df_monthly["year"] == selected_year()) &
    #             (df_monthly["month_name"] == selected_month())
    #         ]

    # @reactive.Calc
    # def df_comparison():
    #     if input.compare_mode() == "Previous Year":
    #         return df_monthly[df_monthly["year"] == str(int(selected_year()) - 1)]
    #     return None  # Or implement "Previous Month"


    # @output
    # @render.plot
    # def revenue_plot():
    #     import matplotlib.pyplot as plt
    #     df = filtered_df()

    #     if df.empty:
    #         plt.text(0.5, 0.5, "No data for selected filters", ha="center", va="center")
    #         return

    #     grouped = df.groupby("month")["rent_received"].sum()
    #     plt.plot(grouped.index, grouped.values, marker="o")
    #     plt.title("Monthly Revenue")
    #     plt.xticks(rotation=45)
    #     plt.tight_layout()

    # @output
    # @render.plot
    # def costs_plot():
    #     import matplotlib.pyplot as plt
    #     df = filtered_df().copy()  # ✅ Use the filtered version
    #     if df.empty:
    #         plt.text(0.5, 0.5, "No data for selected filters", ha="center", va="center")
    #         return

    #     df["total_cost"] = df[["water", "maintenance"]].sum(axis=1)
    #     monthly = df.groupby("month")["total_cost"].sum()

    #     plt.plot(monthly.index, monthly.values, marker="o", color="red")
    #     plt.title("Monthly Costs")
    #     plt.xticks(rotation=45)
    #     plt.tight_layout()


    # @output
    # @render.plot
    # def income_plot():
    #     import matplotlib.pyplot as plt
    #     df = filtered_df()
    #     if df.empty:
    #         plt.text(0.5, 0.5, "No data for selected filters", ha="center", va="center")
    #         return

    #     grouped = df.groupby("month").agg({
    #         "rent_received": "sum",
    #         "water": "sum",
    #         "maintenance": "sum"
    #     })
    #     grouped["net_income"] = grouped["rent_received"] - (grouped["water"] + grouped["maintenance"])

    #     plt.plot(grouped.index, grouped["net_income"], marker="o", color="green")
    #     plt.title("Monthly Net Income")
    #     plt.xticks(rotation=45)
    #     plt.tight_layout()


    # @output
    # @render.plot
    # def vacancy_plot():
    #     import matplotlib.pyplot as plt
    #     grouped = df_monthly.groupby("month").agg(
    #         total_apartments=("apartment_id", "nunique"),
    #         vacant_apartments=("rent_received", lambda x: (x == 0).sum())
    #     )
    #     grouped["occupied_apartments"] = grouped["total_apartments"] - grouped["vacant_apartments"]
    #     plt.plot(grouped.index, grouped["total_apartments"], marker="o", label="Total", color="gray")
    #     plt.plot(grouped.index, grouped["vacant_apartments"], marker="o", label="Vacant", color="red")
    #     plt.plot(grouped.index, grouped["occupied_apartments"], marker="o", label="Occupied", color="green")
    #     plt.title("Apartment Occupancy Status")
    #     plt.legend()
    #     plt.xticks(rotation=45)
    #     plt.tight_layout()
    
# === Manager: Charts ===
    df_monthly = pd.read_csv(os.path.join(BASE_DIR, "..", "app/database/monthly_tracker.csv"))
    df_monthly["month"] = pd.to_datetime(df_monthly["month"], format="%Y-%m")
    df_monthly["year"] = df_monthly["month"].dt.year
    df_monthly["month_name"] = df_monthly["month"].dt.strftime("%B")

    @reactive.Calc
    def selected_year():
        return input.overview_year()

    @reactive.Calc
    def selected_month():
        return input.overview_month()

    @reactive.Calc
    def filtered_df():
        df = df_monthly.copy()

        year = input.filter_year()
        month = input.filter_month()

        if year and year != "Overall":
            df = df[df["year"] == int(year)]
        if month and month != "Overall":
            df = df[df["month_name"] == month]

        return df
    
    # @reactive.Calc
    # def df_comparison():
    #     mode = input.compare_mode()
    #     current_year_str = input.filter_year()
    #     current_month = input.filter_month()

    #     # Handle missing/invalid year
    #     if not current_year_str or current_year_str == "Overall":
    #         print("⚠️ Skipping comparison: no year selected.")
    #         return pd.DataFrame()

    #     try:
    #         current_year = int(current_year_str)
    #     except ValueError:
    #         print("⚠️ Invalid year format:", current_year_str)
    #         return pd.DataFrame()

    #     # Previous Year comparison
    #     if mode == "Previous Year":
    #         compare_year = current_year - 1
    #         df = df_monthly[df_monthly["year"] == compare_year]

    #         if current_month and current_month != "Overall":
    #             df = df[df["month_name"] == current_month]

    #         print(f"📊 Previous Year ({compare_year}) rows:", len(df))
    #         return df

    #     # Previous Month comparison
    #     elif mode == "Previous Month" and current_month and current_month != "Overall":
    #         from calendar import month_name
    #         months = list(month_name)[1:]  # ["January", ..., "December"]

    #         try:
    #             idx = months.index(current_month)
    #         except ValueError:
    #             print("⚠️ Invalid month name:", current_month)
    #             return pd.DataFrame()

    #         if idx > 0:
    #             prev_month = months[idx - 1]
    #             df = df_monthly[
    #                 (df_monthly["year"] == current_year) &
    #                 (df_monthly["month_name"] == prev_month)
    #             ]
    #             print(f"📊 Previous Month ({prev_month}) rows:", len(df))
    #             return df

    #     print("⚠️ No valid comparison found.")
    #     return pd.DataFrame()

    @reactive.Calc
    def df_comparison():
        mode = input.compare_mode()
        current_year_str = input.filter_year()
        current_month = input.filter_month()

        # Fallback to latest available if no filter provided
        latest_entry = df_monthly.sort_values("month").iloc[-1]
        fallback_year = int(latest_entry["year"])
        fallback_month = latest_entry["month_name"]

        # Use provided filter or fallback
        current_year = int(current_year_str) if current_year_str and current_year_str != "Overall" else fallback_year
        current_month = current_month if current_month and current_month != "Overall" else fallback_month

        print(f"🟨 Effective current year: {current_year}")
        print(f"🟨 Effective current month: {current_month}")

        if mode == "Previous Year":
            compare_year = current_year - 1
            df = df_monthly[df_monthly["year"] == compare_year]

            if current_month:
                df = df[df["month_name"] == current_month]

            print(f"📊 Previous Year ({compare_year}) rows:", len(df))
            return df

        elif mode == "Previous Month":
            from calendar import month_name
            months = list(month_name)[1:]  # January to December

            try:
                idx = months.index(current_month)
            except ValueError:
                print("⚠️ Invalid month name:", current_month)
                return pd.DataFrame()

            if idx > 0:
                prev_month = months[idx - 1]
                df = df_monthly[
                    (df_monthly["year"] == current_year) &
                    (df_monthly["month_name"] == prev_month)
                ]
                print(f"📊 Previous Month ({prev_month}) rows:", len(df))
                return df

        print("⚠️ No valid comparison logic executed.")
        return pd.DataFrame()


    # @output
    # @render.ui
    # def kpi_boxes():
    #     # Your logic here:
    #     # filtered_df, df_comparison, pct_change, format_caption...

    #     def pct_change(current, prev):
    #         if prev in (None, 0) or pd.isna(prev):
    #             return None
    #         return round(((current - prev) / prev) * 100, 2)

    #     def format_caption(delta):
    #         if delta is None:
    #             return None
    #         color = "green" if delta > 0 else "red"
    #         emoji = "📈" if delta > 0 else "📉"
    #         return ui.HTML(f'<span style="color:{color};">{emoji} {delta:+.2f}%</span>')


    #     df = filtered_df()
    #     compare_df = df_comparison()

    #     current_rev = df["rent_received"].sum()
    #     previous_rev = compare_df["rent_received"].sum() if not compare_df.empty else None

    #     current_costs = df[["water", "maintenance"]].sum().sum()
    #     previous_costs = compare_df[["water", "maintenance"]].sum().sum() if not compare_df.empty else None

    #     current_opp = df["opportunity_cost"].sum()
    #     previous_opp = compare_df["opportunity_cost"].sum() if not compare_df.empty else None

    #     return ui.layout_column_wrap(
    #         ui.value_box("Total Revenue", f"${int(current_rev):,}", caption=format_caption(pct_change(current_rev, previous_rev)), theme="dark"),
    #         ui.value_box("Total Costs", f"${int(current_costs):,}", caption=format_caption(pct_change(current_costs, previous_costs)), theme="dark"),
    #         ui.value_box("Opportunity Cost", f"${int(current_opp):,}", caption=format_caption(pct_change(current_opp, previous_opp)), theme="dark"),
    #         width=1/4,
    #     )


    @output
    @render.ui
    def kpi_boxes():
        df = filtered_df()
        compare_df = df_comparison()

        def pct_change(current, prev):
            if prev in (None, 0) or pd.isna(prev):
                return None
            return round(((current - prev) / prev) * 100, 2)

        def styled_delta(label, value, delta, currency=True):
            emoji = "📈" if delta is not None and delta > 0 else "📉"
            color = "green" if delta is not None and delta > 0 else "red"
            caption = f"{emoji} {delta:+.2f}%" if delta is not None else ""
            formatted_value = f"${int(value):,}" if currency else f"{int(value):,}"
            
            return ui.div(
                ui.value_box(label, formatted_value, theme="dark"),
                ui.div(
                    f"{emoji} {delta:+.1f}%" if delta is not None else "N/A",
                    class_="text-center",
                    style=f"color:{color}; font-weight:bold; margin-top:-10px;"
                ),
                class_="p-2")


        rev_now = df["rent_received"].sum()
        rev_prev = compare_df["rent_received"].sum() if not compare_df.empty else None
        rev_delta = pct_change(rev_now, rev_prev)

        cost_now = df[["water", "maintenance"]].sum().sum()
        cost_prev = compare_df[["water", "maintenance"]].sum().sum() if not compare_df.empty else None
        cost_delta = pct_change(cost_now, cost_prev)

        opp_now = df["opportunity_cost"].sum()
        opp_prev = compare_df["opportunity_cost"].sum() if not compare_df.empty else None

        opp_delta = pct_change(opp_now, opp_prev)
        vacant_now = (df_apartments["vacant"] == "yes").sum()
        # Optional: compare with previous period — if you have historical snapshot data
        vacant_delta = None  # or use previous saved state if available


        return ui.layout_column_wrap(
            styled_delta("Total Revenue", rev_now, rev_delta, currency=True),
            styled_delta("Total Costs", cost_now, cost_delta, currency=True),
            styled_delta("Opportunity Cost", opp_now, opp_delta, currency=True),
            styled_delta("Vacant Units", vacant_now, vacant_delta, currency=False),
            width=1/4
        )


    @output
    @render.plot
    def revenue_plot():
        import matplotlib.pyplot as plt
        df = filtered_df()
        if df.empty:
            plt.text(0.5, 0.5, "No data for selected filters", ha="center", va="center")
            return

        grouped = df.groupby(df["month"].dt.to_period("M"))["rent_received"].sum()
        grouped.index = grouped.index.astype(str)
        plt.plot(grouped.index, grouped.values, marker="o")
        plt.title("Monthly Revenue")
        plt.xticks(rotation=45)
        plt.tight_layout()

    @output
    @render.plot
    def costs_plot():
        import matplotlib.pyplot as plt
        df = filtered_df().copy()
        if df.empty:
            plt.text(0.5, 0.5, "No data for selected filters", ha="center", va="center")
            return

        df["total_cost"] = df[["water", "maintenance"]].sum(axis=1)
        grouped = df.groupby(df["month"].dt.to_period("M"))["total_cost"].sum()
        grouped.index = grouped.index.astype(str)

        plt.plot(grouped.index, grouped.values, marker="o", color="red")
        plt.title("Monthly Costs")
        plt.xticks(rotation=45)
        plt.tight_layout()

    @output
    @render.plot
    def income_plot():
        import matplotlib.pyplot as plt
        df = filtered_df()
        if df.empty:
            plt.text(0.5, 0.5, "No data for selected filters", ha="center", va="center")
            return

        grouped = df.groupby(df["month"].dt.to_period("M")).agg({
            "rent_received": "sum",
            "water": "sum",
            "maintenance": "sum"
        })
        grouped["net_income"] = grouped["rent_received"] - (grouped["water"] + grouped["maintenance"])
        grouped.index = grouped.index.astype(str)

        plt.plot(grouped.index, grouped["net_income"], marker="o", color="green")
        plt.title("Monthly Net Income")
        plt.xticks(rotation=45)
        plt.tight_layout()

    @output
    @render.plot
    def vacancy_plot():
        import matplotlib.pyplot as plt
        df = filtered_df()
        if df.empty:
            plt.text(0.5, 0.5, "No data for selected filters", ha="center", va="center")
            return

        grouped = df.groupby(df["month"].dt.to_period("M")).agg(
            total_apartments=("apartment_id", "nunique"),
            vacant_apartments=("rent_received", lambda x: (x == 0).sum())
        )
        grouped["occupied_apartments"] = grouped["total_apartments"] - grouped["vacant_apartments"]
        grouped.index = grouped.index.astype(str)

        plt.plot(grouped.index, grouped["total_apartments"], marker="o", label="Total", color="gray")
        plt.plot(grouped.index, grouped["vacant_apartments"], marker="o", label="Vacant", color="red")
        plt.plot(grouped.index, grouped["occupied_apartments"], marker="o", label="Occupied", color="green")
        plt.title("Apartment Occupancy Status")
        plt.legend()
        plt.xticks(rotation=45)
        plt.tight_layout()


    @reactive.effect
    @reactive.event(input.filter_reset)
    def reset_filters():
        session.update_input("filter_year", None)
        session.update_input("filter_month", None)

    # === Image Describer 🖼️ ===
    image_description_val = reactive.Value("")

    @output
    @render.ui
    def image_description_md():
        return ui.markdown(image_description_val.get()) if image_description_val.get() else ""

    @reactive.effect
    @reactive.event(input.describe_image)
    def do_describe_uploaded_image():
        print("🟢 Image upload triggered")
        uploaded = input.upload_image()
        if not uploaded:
            image_description_val.set("❌ Please upload an image.")
            return

        # ✅ These lines MUST be indented inside the function
        static_dir = "app/static"
        os.makedirs(static_dir, exist_ok=True)
        uploaded_filename = os.path.basename(uploaded[0]["datapath"])
        uploaded_path = os.path.join(static_dir, uploaded_filename)
        shutil.copyfile(uploaded[0]["datapath"], uploaded_path)

        try:
            # Call Gemini tool
            result = delegate_tool(
                user_input="describe_image",
                params={"image_path": uploaded_path},
                query_gemini_func=query_gemini
            )
            if result.get("status") == "success":
                image_description_val.set(result["markdown"])
            else:
                image_description_val.set(f"❌ Error: {result.get('error')}")
        except Exception as e:
            image_description_val.set(f"❌ Error: {str(e)}")


# === Contract Generator ===
    # contract_md_val = reactive.Value("")
    # @output
    # @render.ui
    # def contract_preview():
    #     return ui.markdown(contract_md_val.get()) if contract_md_val.get() else "ℹ️ No contract generated yet."

    # @reactive.effect
    # @reactive.event(input.generate_contract)

    # def do_generate_contract():
    #     params = {
    #         "tenant_name": input.contract_tenant_name(),
    #         "landlord_name": input.contract_landlord_name(),
    #         "address": input.contract_address(),
    #         "apartment": input.contract_unit(),
    #         "start_date": input.contract_start(),
    #         "end_date": input.contract_end(),
    #         "rent": input.contract_rent(),  # <-- rename from 'monthly_rent' to 'rent'
    #         "security_deposit": input.contract_deposit()
    #     }


    #     try:
    #         result = delegate_tool(
    #             user_input="generate_contract",
    #             params=params,
    #             query_gemini_func=query_gemini
    #         )
    #         if result.get("status") == "success":
    #             contract_md_val.set(result["markdown"])
    #         else:
    #             contract_md_val.set(f"❌ {result.get('error')}")
    #     except Exception as e:
    #         contract_md_val.set(f"❌ Error: {str(e)}")

    contract_message = reactive.Value("")
    contract_pdf_path = reactive.Value("")
    contract_markdown_val = reactive.Value("")

    @output
    @render.text
    def contract_status():
        return contract_message.get()

    @output
    @render.ui
    def contract_preview():
        return ui.markdown(contract_message.get()) if contract_message.get() else "📝 Contract will appear here."


    @reactive.effect
    @reactive.event(input.generate_contract)
    def do_generate_contract():
        params = {
            "tenant_name": input.contract_tenant_name(),
            "landlord_name": input.contract_landlord_name(),
            "property_address": input.contract_address(),
            "unit": input.contract_unit(),
            "start_date": input.contract_start(),
            "end_date": input.contract_end(),
            "rent": input.contract_rent(),
            "security_deposit": input.contract_deposit()
        }

        try:
            result = delegate_tool(
                user_input="generate_contract",
                params=params,
                query_gemini_func=query_gemini
            )

            if result.get("status") == "success":
                contract_message.set(result["message"])  # This is the markdown content
                contract_pdf_path.set(result["pdf_path"])
            else:
                contract_message.set(f"❌ {result.get('error', 'Unknown error')}")
        except Exception as e:
            contract_message.set(f"❌ Error: {str(e)}")



    @output
    @render.download
    def download_contract():
        path = contract_pdf_path.get()
        if not path or not os.path.exists(path):
            raise FileNotFoundError("Contract PDF not found.")
        return path

