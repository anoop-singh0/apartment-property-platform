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

os.environ["MPLCONFIGDIR"] = "/tmp/mplconfig"
os.environ["XDG_CACHE_HOME"] = "/tmp/fontconfig"
import matplotlib.pyplot as plt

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
    def view_by():
        val = input.view_by()
        return val if val in {"Monthly", "Quarterly", "Yearly"} else "Monthly"


    def get_group_col(df):
        mode = view_by()
        if mode == "Yearly":
            return df["month"].dt.year
        elif mode == "Quarterly":
            return df["month"].dt.to_period("Q")
        else:  # Monthly
            return df["month"].dt.to_period("M")


    @reactive.Calc
    def selected_year():
        return input.overview_year()

    @reactive.Calc
    def selected_month():
        return input.overview_month()

    @reactive.Calc
    def filtered_df():
        df = df_monthly.copy()
        print("✅ df_monthly shape:", df.shape)
        print("✅ filtered_df shape:", df.shape)
        print("✅ filtered_df head:\n", df.head())
        return df


    @reactive.Calc
    def df_comparison():
        df = df_monthly.copy()
        current_mode = view_by()

        if df.empty:
            return pd.DataFrame()

        current_latest = df["month"].max()

        if current_mode == "Yearly":
            previous = current_latest - pd.DateOffset(years=1)
            return df[df["month"].dt.year == previous.year]

        elif current_mode == "Quarterly":
            previous = current_latest - pd.DateOffset(months=3)
            return df[df["month"].dt.to_period("Q") == previous.to_period("Q")]

        else:  # Monthly
            previous = current_latest - pd.DateOffset(months=1)
            return df[df["month"].dt.to_period("M") == previous.to_period("M")]
            
    @output
    @render.ui
    def kpi_boxes():
        print("✅ view_by =", view_by())
        print("✅ filtered_df length =", len(filtered_df()))
        print("✅ df_comparison length =", len(df_comparison()))

        df = filtered_df()
        compare_df = df_comparison()

        def pct_change(current, prev):
            try:
                if prev is None or pd.isna(prev) or prev == 0:
                    return None
                return round(((current - prev) / prev) * 100, 2)
            except Exception as e:
                print(f"⚠️ Error in pct_change: {e}")
                return None

        def styled_delta(label, value, delta, currency=True):
            emoji = "📈" if delta is not None and delta > 0 else "📉"
            color = "green" if delta is not None and delta > 0 else "red"
            caption = f"{emoji} {delta:+.2f}%" if delta is not None else "↔ No change"
            formatted = f"${int(value):,}" if currency else f"{int(value):,}"
            return ui.div(
                ui.value_box(label, formatted, theme="dark"),
                ui.div(caption, class_="text-center", style=f"color:{color}; font-weight:bold; margin-top:-10px;"),
                class_="p-2"
            )

        if not df.empty:
            group_col = get_group_col(df)
            grouped = df.groupby(group_col).agg({
                "rent_received": "sum",
                "water": "sum",
                "maintenance": "sum",
                "opportunity_cost": "sum"
            })

            avg_rev = grouped["rent_received"].mean()
            avg_cost = (grouped["water"] + grouped["maintenance"]).mean()
            avg_opp = grouped["opportunity_cost"].mean()

            # Load valid apartments list
            apartments_df = pd.read_csv("project/app/database/apartments.csv")
            valid_apartment_ids = set(apartments_df["id"].unique())

            # Compute current vacant count for the latest group
            df["group"] = group_col
            latest_group = df["group"].max()
            vacant_now_set = set(df.loc[(df["group"] == latest_group) & (df["vacant"] == "yes"), "apartment_id"])
            vacant_now = len(vacant_now_set & valid_apartment_ids)

            # === Comparison period ===
            if not compare_df.empty:
                compare_group_col = get_group_col(compare_df)
                compare_df["group"] = compare_group_col

                compare_grouped = compare_df.groupby("group").agg({
                    "rent_received": "sum",
                    "water": "sum",
                    "maintenance": "sum",
                    "opportunity_cost": "sum"
                })

                prev_rev = compare_grouped["rent_received"].mean()
                prev_cost = (compare_grouped["water"] + compare_grouped["maintenance"]).mean()
                prev_opp = compare_grouped["opportunity_cost"].mean()

                prev_group = compare_df["group"].max()
                prev_vacant_set = set(compare_df.loc[
                    (compare_df["group"] == prev_group) & (compare_df["vacant"] == "yes"),
                    "apartment_id"
                ])
                prev_vacant = len(prev_vacant_set & valid_apartment_ids)
            else:
                prev_rev = prev_cost = prev_opp = prev_vacant = None

            return ui.layout_column_wrap(
                styled_delta(f"{view_by()} Revenue", avg_rev, pct_change(avg_rev, prev_rev)),
                styled_delta(f"{view_by()} Costs", avg_cost, pct_change(avg_cost, prev_cost)),
                styled_delta(f"{view_by()} Opportunity Cost", avg_opp, pct_change(avg_opp, prev_opp)),
                styled_delta("Vacant Units", vacant_now, pct_change(vacant_now, prev_vacant), currency=False),
                width=1/4
            )

        return ui.div("No data available.")


    @output
    @render.plot
    def revenue_plot():
        import matplotlib.pyplot as plt
        df = filtered_df()
        if df.empty:
            plt.text(0.5, 0.5, "No data", ha="center", va="center")
            return

        grouped = df.groupby(get_group_col(df))["rent_received"].sum()
        grouped.index = grouped.index.astype(str)

        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(grouped.index, grouped.values, marker="o", linewidth=2, color="#2563eb")
        ax.set_ylabel("Revenue ($)", fontsize=11)
        plt.xticks(range(len(grouped.index)), grouped.index, rotation=45, ha="right")
        ax.grid(True, linestyle="--", alpha=0.3)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout()

    @output
    @render.plot
    def costs_plot():
        import matplotlib.pyplot as plt
        df = filtered_df().copy()
        if df.empty:
            plt.text(0.5, 0.5, "No data", ha="center", va="center")
            return

        df["total_cost"] = df[["water", "maintenance"]].sum(axis=1)
        grouped = df.groupby(get_group_col(df))["total_cost"].sum()
        grouped.index = grouped.index.astype(str)

        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(grouped.index, grouped.values, marker="o", linewidth=2, color="#dc2626")
        ax.set_ylabel("Costs ($)", fontsize=11)
        plt.xticks(range(len(grouped.index)), grouped.index, rotation=45, ha="right")
        ax.grid(True, linestyle="--", alpha=0.3)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout()


    @output
    @render.plot
    def income_plot():
        import matplotlib.pyplot as plt
        df = filtered_df()
        if df.empty:
            plt.text(0.5, 0.5, "No data", ha="center", va="center")
            return

        grouped = df.groupby(get_group_col(df)).agg({
            "rent_received": "sum",
            "water": "sum",
            "maintenance": "sum"
        })
        grouped["net_income"] = grouped["rent_received"] - (grouped["water"] + grouped["maintenance"])
        grouped.index = grouped.index.astype(str)

        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(grouped.index, grouped["net_income"], marker="o", linewidth=2, color="#16a34a")
        ax.set_ylabel("Net Income ($)", fontsize=11)
        plt.xticks(range(len(grouped.index)), grouped.index, rotation=45, ha="right")
        ax.grid(True, linestyle="--", alpha=0.3)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout()

    # @output
    # @render.plot
    # def vacancy_plot():
    #     import matplotlib.pyplot as plt
    #     df = filtered_df()
    #     if df.empty:
    #         plt.text(0.5, 0.5, "No data", ha="center", va="center")
    #         return

    #     grouped = df.groupby(get_group_col(df)).agg(
    #         total_apartments=("apartment_id", "nunique"),
    #         vacant_apartments=("rent_received", lambda x: (x == 0).sum())
    #     ).copy()

    #     grouped["occupied_apartments"] = grouped["total_apartments"] - grouped["vacant_apartments"]
    #     grouped.index = grouped.index.astype(str)

    #     x = grouped.index
    #     fig, ax = plt.subplots(figsize=(8, 4))

    #     ax.plot(x, grouped["total_apartments"], marker="o", label="Total", color="#6b7280", linewidth=2)
    #     ax.plot(x, grouped["vacant_apartments"], marker="o", label="Vacant", color="#dc2626", linewidth=2)
    #     ax.plot(x, grouped["occupied_apartments"], marker="o", label="Occupied", color="#16a34a", linewidth=2)

    #     ax.set_ylabel("Units", fontsize=11)
    #     plt.xticks(ticks=range(len(x)), labels=x, rotation=45, ha="right")

    #     ax.legend(loc="best", frameon=False)
    #     ax.grid(True, linestyle="--", alpha=0.3)
    #     ax.spines["top"].set_visible(False)
    #     ax.spines["right"].set_visible(False)
    #     fig.tight_layout()
    @output
    @render.plot
    def vacancy_plot():
        import matplotlib.pyplot as plt

        # Load full apartment list (used for total_apartments)
        apartments_df = pd.read_csv("project/app/database/apartments.csv")
        total_apartments = apartments_df["id"].nunique()
        print(f"✅ Total apartments from apartments.csv: {total_apartments}")

        # Load monthly data and group
        df = filtered_df()
        if df.empty:
            plt.text(0.5, 0.5, "No data", ha="center", va="center")
            return

        df["group"] = get_group_col(df)
        print("📅 Grouped periods:", df["group"].unique())

        # Count vacant apartments (distinct apartment_id) in each group
        def count_vacant(x):
            vacant_count = df.loc[x.index].query('vacant == "yes"')["apartment_id"].nunique()
            print(f"🛑 Vacant in {df.loc[x.index]['group'].iloc[0]}: {vacant_count}")
            return vacant_count

        grouped = df.groupby("group").agg(
            vacant_apartments=("apartment_id", count_vacant)
        )
        grouped["total_apartments"] = total_apartments
        grouped["occupied_apartments"] = grouped["total_apartments"] - grouped["vacant_apartments"]
        grouped.index = grouped.index.astype(str)

        print("📊 Final grouped DataFrame:\n", grouped)

        # Plot
        x = grouped.index
        fig, ax = plt.subplots(figsize=(8, 4))

        ax.plot(x, grouped["total_apartments"], marker="o", label="Total", color="#6b7280", linewidth=2)
        ax.plot(x, grouped["vacant_apartments"], marker="o", label="Vacant", color="#dc2626", linewidth=2)
        ax.plot(x, grouped["occupied_apartments"], marker="o", label="Occupied", color="#16a34a", linewidth=2)

        ax.set_ylabel("Units", fontsize=11)
        plt.xticks(ticks=range(len(x)), labels=x, rotation=45, ha="right")
        ax.legend(loc="best", frameon=False)
        ax.grid(True, linestyle="--", alpha=0.3)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout()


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
