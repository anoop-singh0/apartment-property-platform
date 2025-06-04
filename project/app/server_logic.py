# import os
# import shutil
# import pandas as pd
# from shiny import ui, reactive, render
# #from delegator import delegate_tool
# from dotenv import load_dotenv
# import google.generativeai as genai
# from google.oauth2 import service_account
# from googleapiclient.discovery import build
# from shiny import reactive, render, ui






# # ...[all existing imports]...
# from shiny import ui, reactive, render
# from dotenv import load_dotenv
# import google.generativeai as genai
# from google.oauth2 import service_account
# from googleapiclient.discovery import build


# from tenant_delegator import delegate_tenant_tool as tenant_delegate_tool
# from manager_delegator import delegate_manager_tool as manager_delegate_tool

# import os
# os.environ["MPLCONFIGDIR"] = "/tmp/mplconfig"
# import matplotlib.pyplot as plt
# from shiny import input, output, session, render, ui


import os
import shutil

# === Third-Party Libraries ===
import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
import google.generativeai as genai
from google.oauth2 import service_account
from googleapiclient.discovery import build

# === Shiny for Python ===
from shiny import ui, reactive, render 


# === Local Project Modules ===
from tenant_delegator import delegate_tenant_tool as tenant_delegate_tool
from manager_delegator import delegate_manager_tool as manager_delegate_tool

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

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
    from shiny import ui, reactive, render  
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
            result = tenant_delegate_tool(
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
            result = manager_delegate_tool(
                user_input=user_input,
                params={**memory, "chat_history": [{"role": "user", "content": user_input}], "query_gemini_func": query_gemini},
                query_gemini_func=query_gemini
            )
            # Use the message from the result, with a fallback for debugging
            message = result.get("message", f"No message returned. Status: {result.get('status', 'unknown')}")
            await maintenance_chat.append_message(message)
            
            # Handle different status responses
            if result.get("status") in ("awaiting_approval", "sent"):
                maintenance_memory.set({})
            elif result.get("status") == "awaiting_info" and result.get("params"):
                memory.update(result["params"])
                maintenance_memory.set(memory)
        except Exception as e:
            await maintenance_chat.append_message(f"❌ Error: {str(e)}")


# === Pricing Optimizer ===
    # @reactive.effect
    # @reactive.event(input.optimize_prices)
    # def do_price_optimization():
    #     result = delegate_tool(
    #         user_input="optimize_pricing",
    #         query_gemini_func=query_gemini
    #     )
    #     print("🔧 Optimization result:", result)
    #     if result.get("status") == "success":
    #         df = result.get("summary")
    #         if isinstance(df, pd.DataFrame):
    #             optimize_summary_df.set(df)
    #         else:
    #             print("⚠️ No DataFrame in result['summary']")
    #     else:
    #         print(f"❌ Optimization failed: {result.get('error')}")

    from tools.pricing_optimizer_tool import optimize_pricing_tool  # ✅ import your tool
    from manager_delegator import delegate_manager_tool as manager_delegate_tool


    price_summary_val = reactive.Value([])

    @reactive.effect
    @reactive.event(input.optimize_prices)
    def do_price_optimization():
        result = manager_delegate_tool(
            user_input="optimize_pricing",
            query_gemini_func=query_gemini
        )
        print("🔧 Optimization result:", result)
        if result.get("status") == "success":
            price_summary_val.set(result["summary"])
        else:
            print("❌ Optimization failed:", result.get("error"))



    # optimize_summary_df = reactive.Value(None)

    # @output
    # @render.table
    # def optimization_table():
    #     df = optimize_summary_df.get()
    #     return df if df is not None else pd.DataFrame(columns=["id", "name", "bed", "bath", "sqft", "predicted_rent", "opportunity_cost"])
    @output
    @render.table
    def price_optimization_table():
        import pandas as pd
        data = price_summary_val.get()
        return pd.DataFrame(data) if data else pd.DataFrame(columns=["id", "name", "bed", "bath", "sqft", "predicted_rent", "opportunity_cost"])

    @output
    @render.ui
    def price_summary_table():
        rows = price_summary_val.get()
        if not rows:
            return ui.p("No optimization results yet.")

        return ui.div(
            ui.tags.table(
                ui.tags.thead(
                    ui.tags.tr(*[ui.tags.th(col) for col in rows[0].keys()])
                ),
                ui.tags.tbody(
                    *[ui.tags.tr(*[ui.tags.td(str(cell)) for cell in row.values()]) for row in rows]
                ),
                class_="table table-striped mt-4"
            )
        )

    # === Manager: Applicant Review ===
# ===== AI APPLICANT BUTTON HANDLERS =====
    # AI Applicant Button System
    applicant_results_val = reactive.Value("")
    applicant_loading_val = reactive.Value(False)

    @output
    @render.ui
    def applicant_results_display():
        results = applicant_results_val.get()
        if not results:
            return ui.div(
                ui.div(
                    ui.h5("👋 Welcome to AI Applicant Tools!", class_="text-center text-primary"),
                    ui.p("Click the buttons above to start evaluating your rental applicants with AI.", class_="text-center"),
                    ui.div("🤖", class_="text-center", style="font-size: 3rem; opacity: 0.3;"),
                    class_="text-center p-4"
                )
            )
        return ui.div(ui.markdown(results))

    @output
    @render.ui
    def applicant_loading_indicator():
        if applicant_loading_val.get():
            return ui.div(
                ui.tags.div(
                    ui.tags.div(class_="spinner-border spinner-border-sm me-2"),
                    "🤖 AI is evaluating applicants...",
                    class_="d-flex align-items-center justify-content-center text-primary"
                )
            )
        return ui.div()

    def process_applicant_request(request_type, custom_query=None):
        try:
            applicant_loading_val.set(True)
            
            if request_type == "custom" and custom_query:
                result = manager_delegate_tool(
                    user_input=custom_query,
                    params={"context": "applicant_management"},
                    query_gemini_func=query_gemini
                )
                
                if isinstance(result, dict) and "message" in result:
                    response = f"# 💬 Custom Query Result\n\n{result['message']}"
                else:
                    response = f"# 💬 Custom Query Result\n\n{str(result)}"
            
            else:
                from tools.applicant_ranking_tool import evaluate_applicants
                
                print(f"🔍 Processing applicant {request_type}...")
                result = evaluate_applicants({}, query_gemini)
                
                if result.get("status") == "complete":
                    applicants = result.get('ranked_applicants', [])
                    total_count = result.get('total_applicants', len(applicants))
                    
                    if request_type == "eval_all":
                        response = f"""# 📋 Complete Applicant Evaluation

## 📊 Summary
- **Total Applicants Processed**: {total_count}
- **Evaluation Status**: ✅ Complete
- **Top Applicant**: {applicants[0]['name'] if applicants else 'N/A'}

## 🏆 Top 5 Candidates

"""
                        for i, applicant in enumerate(applicants[:5], 1):
                            medals = ["🥇", "🥈", "🥉", "🏅", "⭐"]
                            medal = medals[i-1] if i <= len(medals) else "📋"
                            
                            response += f"""### {medal} {i}. {applicant['name']} - {applicant['adjusted_score']}/100

- **📧 Email**: {applicant['email']}
- **📞 Phone**: {applicant['phone']}
- **💰 Income Ratio**: {applicant.get('income_ratio', 'N/A')}x rent
- **✅ Requirements**: 
  - Income: {'✅' if applicant.get('meets_income_req') else '❌'}
  - Credit: {'✅' if applicant.get('credit_ok') else '❌'}
  - Employment: {'✅' if applicant.get('stable_employment') else '❌'}

**🤖 AI Assessment**: {applicant['summary']}

---
"""
                    
                    elif request_type == "top_5":
                        response = f"""# 🏆 Top 5 Rental Applicants

**Total Evaluated**: {total_count}

"""
                        medals = ["🥇", "🥈", "🥉", "🏅", "⭐"]
                        for i, applicant in enumerate(applicants[:5], 1):
                            response += f"""## {medals[i-1]} {applicant['name']} - {applicant['adjusted_score']}/100

**Contact**: {applicant['email']} | {applicant['phone']}

**Financial Profile**:
- Income-to-Rent Ratio: {applicant.get('income_ratio', 'N/A')}x
- Meets 3x Income Rule: {'✅ Yes' if applicant.get('meets_income_req') else '❌ No'}

**Qualifications**:
- Credit Score ≥650: {'✅ Yes' if applicant.get('credit_ok') else '❌ No'}
- Stable Employment: {'✅ Yes' if applicant.get('stable_employment') else '❌ No'}

**AI Evaluation**: {applicant['summary']}

---
"""
                    
                    elif request_type == "full_ranking":
                        response = f"""# 📊 Complete Applicant Rankings

**Total Applicants**: {total_count}

## Full Ranking List:

"""
                        for i, applicant in enumerate(applicants, 1):
                            # Create a percentage-based progress indicator
                            score = applicant['adjusted_score']
                            filled_blocks = int(score / 10)
                            progress = "●" * filled_blocks + "○" * (10 - filled_blocks)
                            
                            response += f"**{i}.** {applicant['name']} **{score}/100**\n"
                            response += f"   Rank: {progress} ({score}%)\n\n"
                        
                        response += f"""

## 📈 Quick Stats:
- **Highest Score**: {applicants[0]['adjusted_score']}/100 ({applicants[0]['name']})
- **Average Score**: {sum(a['adjusted_score'] for a in applicants)/len(applicants):.1f}/100
- **Lowest Score**: {applicants[-1]['adjusted_score']}/100 ({applicants[-1]['name']})
"""
                else:
                    response = f"""# ❌ Evaluation Error

**Error**: {result.get('error', 'Unknown error occurred')}

**Message**: {result.get('message', 'No additional details available')}

Please check your data file and try again."""
            
            applicant_results_val.set(response)
            
        except Exception as e:
            error_response = f"""# ❌ Processing Error

An error occurred while evaluating applicants:

**Error Details**: {str(e)}

**Troubleshooting**:
1. Ensure the applicant data file exists
2. Check your internet connection for AI processing
3. Verify your API credentials

Please try again or contact support if the issue persists."""
            
            applicant_results_val.set(error_response)
            print(f"❌ Applicant Processing Error: {e}")
        finally:
            applicant_loading_val.set(False)

    # Button Event Handlers
    @reactive.effect
    @reactive.event(input.eval_all_applicants)
    def _():
        process_applicant_request("eval_all")

    @reactive.effect
    @reactive.event(input.show_top_5)
    def _():
        process_applicant_request("top_5")

    @reactive.effect
    @reactive.event(input.full_ranking)
    def _():
        process_applicant_request("full_ranking")

    @reactive.effect
    @reactive.event(input.submit_custom_query)
    def _():
        query = input.custom_applicant_query()
        if query.strip():
            process_applicant_request("custom", query.strip())
        else:
            applicant_results_val.set("❓ **Please enter a question**\n\nType your question in the text area above and click 'Submit Query'.")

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

    # @reactive.effect
    # @reactive.event(input.generate_listing)
    # def do_generate_listing():
    #     selected_id = input.property_select()
    #     match = df_apartments[df_apartments["id"] == selected_id]
    #     if match.empty:
    #         listing_md_val.set("[❌ Selected property not found in database]")
    #         return

    #     photos = input.photo_upload() or []
    #     static_dir = "app/static"
    #     os.makedirs(static_dir, exist_ok=True)
    #     saved_photos = []
    #     for f in photos:
    #         fname = os.path.basename(f["datapath"])
    #         dest_path = os.path.join(static_dir, fname)
    #         shutil.copyfile(f["datapath"], dest_path)
    #         saved_photos.append({"datapath": dest_path})

    #     try:
    #         result = manager_delegate_tool(
    #             user_input="generate_listing",
    #             params={"property_id": selected_id, "photos": saved_photos},
    #             query_gemini_func=query_gemini
    #         )

    #         # ✅ Replace this line:
    #         # listing_md_val.set(result)

    #         # ✅ With this:
    #         listing_md_val.set(f"{result['message']}\n\n{result['listing_markdown']}")

    #     except Exception as e:
    #         listing_md_val.set(f"❌ Error: {str(e)}")

    @reactive.effect
    @reactive.event(input.generate_listing)
    def do_generate_listing():
        selected_id = input.property_select()
        match = df_apartments[df_apartments["id"] == selected_id]
        if match.empty:
            listing_md_val.set("[❌ Selected property not found in database]")
            return

        photos = input.photo_upload() or []

        try:
            result = manager_delegate_tool(
                user_input="generate_listing",
                params={"property_id": selected_id, "photos": photos},  # Pass raw input
                query_gemini_func=query_gemini
            )

            listing_md_val.set(f"{result['message']}\n\n{result['listing_markdown']}")

        except Exception as e:
            listing_md_val.set(f"❌ Error: {str(e)}")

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


    import os
    os.environ["MPLCONFIGDIR"] = "/tmp/mplconfig"
    os.environ["XDG_CACHE_HOME"] = "/tmp/fontconfig"
    import matplotlib.pyplot as plt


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
    # image_description_val = reactive.Value("")

    # @output
    # @render.ui
    # def image_description_md():
    #     return ui.markdown(image_description_val.get()) if image_description_val.get() else ""

    # @reactive.effect
    # @reactive.event(input.describe_image)
    # def do_describe_uploaded_image():
    #     print("🟢 Image upload triggered")
    #     uploaded = input.upload_image()
    #     if not uploaded:
    #         image_description_val.set("❌ Please upload an image.")
    #         return

    #     # ✅ These lines MUST be indented inside the function
    #     static_dir = "app/static"
    #     os.makedirs(static_dir, exist_ok=True)
    #     uploaded_filename = os.path.basename(uploaded[0]["datapath"])
    #     uploaded_path = os.path.join(static_dir, uploaded_filename)
    #     shutil.copyfile(uploaded[0]["datapath"], uploaded_path)

    #     try:
    #         # Call Gemini tool
    #         result = manager_delegate_tool(
    #             user_input="describe_image",
    #             params={"image_path": uploaded_path},
    #             query_gemini_func=query_gemini
    #         )
    #         if result.get("status") == "success":
    #             image_description_val.set(result["markdown"])
    #         else:
    #             image_description_val.set(f"❌ Error: {result.get('error')}")
    #     except Exception as e:
    #         image_description_val.set(f"❌ Error: {str(e)}")
    from shiny import reactive, render, ui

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

        image_path = uploaded[0]["datapath"]  # use directly without copying

        try:
            result = manager_delegate_tool(
                user_input="describe_image",
                params={"image_path": image_path},
                query_gemini_func=query_gemini
            )
            if result.get("status") == "success":
                image_description_val.set(result["markdown"])
            else:
                image_description_val.set(f"❌ Error: {result.get('error')}")
        except Exception as e:
            image_description_val.set(f"❌ Error: {str(e)}")


# === Contract Generator ===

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
            result = manager_delegate_tool(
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
