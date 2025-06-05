# from shiny import ui
# import pandas as pd
# import os

# BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# CSV_PATH = os.path.join(BASE_DIR, "database", "apartments.csv")
# df_apartments = pd.read_csv(CSV_PATH)
# df_vacant = df_apartments[df_apartments["vacant"].str.lower() == "yes"]
# PROPERTY_CHOICES = {
#     row["id"]: f'{row["name"]} — {row["bed"]} Bed / {row["bath"]} Bath'
#     for _, row in df_vacant.iterrows()
# }

# cost_columns = ["water", "maintenance", "opportunity_cost"]
# for col in cost_columns + ["rent"]:
#     df_apartments[col] = pd.to_numeric(df_apartments[col], errors="coerce").fillna(0)

# # Only count rent from non-vacant units
# total_revenue = df_apartments.loc[df_apartments["vacant"].str.lower() == "no", "rent"].sum()
# total_costs = df_apartments[cost_columns].sum().sum()
# num_vacant = (df_apartments["vacant"].str.lower() == "yes").sum()
# total_opportunity_cost = df_apartments["opportunity_cost"].sum()


# BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# CSV_PATH = os.path.join(BASE_DIR, "database", "monthly_tracker.csv")
# df_monthly = pd.read_csv(CSV_PATH)

# # Ensure correct format for dropdowns
# df_monthly["month"] = pd.to_datetime(df_monthly["month"])
# df_monthly["year"] = df_monthly["month"].dt.year
# df_monthly["month_name"] = df_monthly["month"].dt.strftime("%B")

# # Only count rent from non-vacant units
# total_revenue = df_apartments.loc[df_apartments["vacant"].str.lower() == "no", "rent"].sum()
# total_costs = df_apartments[cost_columns].sum().sum()
# total_opportunity_cost = df_apartments["opportunity_cost"].sum()

# # ✅ Convert from NumPy/float to pure Python int
# total_revenue = int(total_revenue)
# total_costs = int(total_costs)
# total_opportunity_cost = int(total_opportunity_cost)    


# def manager_dashboard():
#     return ui.page_navbar(
#        # ui.include_css("project/app/static/styles.css"),

#         ui.nav_panel(
#             "Overview",
#             ui.div(
#                 # Top title bar
#                 ui.div(
#                     ui.h4("🏢 Rady Property Manager", class_="text-white mb-4"),
#                     style="background-color:#111827; padding:1rem;"
#                 ),
#                 # ✅ KPI Summary — Add this below the filter row
#                 ui.output_ui("kpi_boxes"),

#                 # View By Filter
#                 ui.layout_columns(
#                     ui.input_radio_buttons(
#                         "view_by", 
#                         "View By", 
#                         choices=["Yearly", "Quarterly", "Monthly"], 
#                         selected="Monthly",
#                         inline=True
#                     ),
#                 ),


#                 # Top Charts
#                 ui.layout_columns(
#                     ui.card(
#                         ui.card_header("Sales Revenue", class_="fw-bold fs-5 text-primary"),
#                         ui.output_plot("revenue_plot"),
#                         full_screen=True,
#                         class_="bg-white shadow mt-3"
#                     ),
#                     ui.card(
#                         ui.card_header("Cost Overview", class_="fw-bold fs-5 text-danger"),
#                         ui.output_plot("costs_plot"),
#                         full_screen=True,
#                         class_="bg-white shadow mt-3"
#                     ),
#                 ),

#                 # Bottom Charts
#                 ui.layout_columns(
#                     ui.card(
#                         ui.card_header("Net Income", class_="fw-bold fs-5 text-success"),
#                         ui.output_plot("income_plot"),
#                         full_screen=True,
#                         class_="bg-white shadow mt-3"
#                     ),
#                     ui.card(
#                         ui.card_header("Apartment Occupancy Status", class_="fw-bold fs-5 text-secondary"),
#                         ui.output_plot("vacancy_plot"),
#                         full_screen=True,
#                         class_="bg-white shadow mt-3"
#                     ),
#                 ),

#                 # Back Button
#                 ui.div(
#                     ui.input_action_button("go_back", "← Back to Home", class_="btn btn-outline-light mt-4"),
#                     class_="text-end"
#                 ),
#                 class_="p-4",
#                 style="background-color:#f5f6fa; min-height:100vh;"
#             )
#         ),

#         # 🟢 Listing Generator Tab
#         ui.nav_panel(
#             "Listing Generator",
#             ui.layout_sidebar(
#                 ui.sidebar(
#                     ui.input_select("property_select", "Choose a unit", choices=PROPERTY_CHOICES),
#                     ui.input_file("photo_upload", "Upload Apartment Photo(s)", multiple=True),
#                     ui.input_action_button("generate_listing", "📝 Generate Listing", class_="btn-primary mb-3"),
#                     ui.input_text_area("revised_listing", "✏️ Edit Listing", rows=15),
#                     ui.input_text_area("feedback_text", "💬 Feedback (optional)", rows=3),
#                     ui.input_action_button("apply_feedback", "💾 Apply Feedback", class_="btn-info mt-2"),
#                     ui.input_action_button("request_changes", "❌ Request Changes", class_="btn-warning mt-2"),
#                     ui.input_action_button("publish_listing", "✅ Publish", class_="btn-success mt-2"),
#                     class_="sidebar-panel"
#                 ),
#                 ui.div(
#                     ui.output_text_verbatim("listing_markdown"),
#                     class_="main-panel"
#                 )
#             )
#         ),

#         # 🟢 Image Describer
#         ui.nav_panel(
#             "Image Describer",
#             ui.layout_sidebar(
#                 ui.sidebar(
#                 ui.input_file("upload_image", "Upload Image", accept=[".png", ".jpg", ".jpeg"]),
#                 ui.input_action_button("describe_image", "Describe Image", class_="btn-primary mt-2"),
#                 class_="sidebar-panel"
#                 ),
#                 ui.card(
#                     ui.output_ui("image_description_md"),
#                     class_="main-panel p-3"
#                 )
#             )
#         ),

#         # 🟢 Maintenance Tab
#         ui.nav_panel(
#             "Maintenance",
#             ui.page_fillable(
#                 ui.chat_ui(id="maintenance_chat", messages=["Welcome to Maintenance Chat!"]),
#                 fillable_mobile=True
#             )
#         ),
#         # NEW AI Applicant Tools Tab (Button-based, no chat!)
#         ui.nav_panel(
#             "Applicant Evaluation",
#             ui.layout_columns(
#                 ui.card(
#                     ui.h4("📋 Applicant Evaluation"),
#                     ui.p("Use these buttons to evaluate your rental applicants with AI:"),
#                     ui.div(
#                         ui.input_action_button(
#                             "eval_all_applicants", 
#                             "📊 Evaluate All Applicants", 
#                             class_="btn-success w-100 mb-2"
#                         ),
#                         ui.input_action_button(
#                             "show_top_5", 
#                             "🏆 Show Top 5 Applicants", 
#                             class_="btn-info w-100 mb-2"
#                         ),
#                         ui.input_action_button(
#                             "full_ranking", 
#                             "📈 Full Ranking Report", 
#                             class_="btn-warning w-100 mb-2"
#                         ),
#                         class_="d-grid gap-2"
#                     ),
#                     ui.hr(),
#                     ui.h5("📝 Custom Query"),
#                     ui.input_text_area(
#                         "custom_applicant_query", 
#                         "Ask about applicants:",
#                         placeholder="e.g., 'Who has the best credit score?' or 'Show me applicants with stable employment'",
#                         rows=3
#                     ),
#                     ui.input_action_button(
#                         "submit_custom_query", 
#                         "🚀 Submit Query", 
#                         class_="btn-primary w-100 mt-2"
#                     )
#                 ),
#                 ui.card(
#                     ui.h4("📊 Results"),
#                     ui.div(
#                         ui.output_ui("applicant_results_display"),
#                         class_="border rounded p-3 bg-light",
#                         style="min-height: 400px; max-height: 600px; overflow-y: auto;"
#                     ),
#                     ui.div(
#                         ui.output_ui("applicant_loading_indicator"),
#                         class_="text-center mt-2"
#                     )
#                 )
#             )
#         ),
#         ui.nav_panel(
#             "Contract Generator",
#             ui.layout_sidebar(
#                 ui.sidebar(
#                     ui.input_text("contract_tenant_name", "Tenant Name"),
#                     ui.input_text("contract_landlord_name", "Landlord Name"),
#                     ui.input_text("contract_address", "Property Address"),
#                     ui.input_text("contract_unit", "Apartment #"),
#                     ui.input_date("contract_start", "Start Date"),
#                     ui.input_date("contract_end", "End Date"),
#                     ui.input_numeric("contract_rent", "Monthly Rent ($)", value=1000),
#                     ui.input_numeric("contract_deposit", "Security Deposit ($)", value=1000),
#                     ui.input_action_button("generate_contract", "📄 Generate Contract", class_="btn btn-primary mt-2"),
#                    # ui.output_text("contract_status"),
#                     ui.download_button("download_contract", "📥 Download PDF"),  # optional
#                     class_="sidebar-panel"
#                 ),
#                 ui.card(
#                     ui.output_ui("contract_preview"),
#                     class_="main-panel p-3"
#                 ),
#             )
#         ),
#             ui.nav_panel(
#                 "Pricing Optimizer",
#                 ui.layout_columns(
#                     ui.card(
#                         ui.card_header("💹 Optimized Rent Suggestions"),
#                          ui.output_table("optimization_table"),
#                          ui.input_action_button("optimize_prices", "🔄 Run Price Optimization", class_="btn-primary mt-3"),
#                             full_screen=True,
#                         class_="mt-3"
#                     ),
#                     ui.card(
#                     ui.card_header("🔧 Price Optimization Summary"),
#                     ui.output_ui("price_summary_table"),
#                     full_screen=True,
#                     class_="mt-3"
#                     )

#                 )
#             ),
#         title="Manager Dashboard"
#     )



# Updated with Claude-inspired clean design - REFRESHED
# Updated to Claude-inspired clean white design with Georgia serif font
from shiny import ui
import pandas as pd
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(BASE_DIR, "database", "apartments.csv")
df_apartments = pd.read_csv(CSV_PATH)
df_vacant = df_apartments[df_apartments["vacant"].str.lower() == "yes"]
PROPERTY_CHOICES = {
    row["id"]: f'{row["bed"]} Bed / {row["bath"]} Bath'
    for _, row in df_vacant.iterrows()
}

cost_columns = ["water", "maintenance", "opportunity_cost"]
for col in cost_columns + ["rent"]:
    df_apartments[col] = pd.to_numeric(df_apartments[col], errors="coerce").fillna(0)

# Only count rent from non-vacant units
total_revenue = df_apartments.loc[df_apartments["vacant"].str.lower() == "no", "rent"].sum()
total_costs = df_apartments[cost_columns].sum().sum()
num_vacant = (df_apartments["vacant"].str.lower() == "yes").sum()
total_opportunity_cost = df_apartments["opportunity_cost"].sum()

# Load monthly tracker data
df_monthly = pd.read_csv(os.path.join(BASE_DIR, "database", "monthly_tracker.csv"))

# Ensure correct format for dropdowns
df_monthly["month"] = pd.to_datetime(df_monthly["month"])
df_monthly["year"] = df_monthly["month"].dt.year
df_monthly["month_name"] = df_monthly["month"].dt.strftime("%B")

# Recalculate totals for consistency
total_revenue = df_apartments.loc[df_apartments["vacant"].str.lower() == "no", "rent"].sum()
total_costs = df_apartments[cost_columns].sum().sum()
total_opportunity_cost = df_apartments["opportunity_cost"].sum()

# Convert from NumPy/float to pure Python int
total_revenue = int(total_revenue)
total_costs = int(total_costs)
total_opportunity_cost = int(total_opportunity_cost)


def manager_dashboard():
    return ui.page_navbar(
        # OVERVIEW TAB - Claude-inspired Clean Design
        ui.nav_panel(
            "Overview",
            # Add Claude-inspired CSS styling
            ui.tags.head(
                ui.tags.style("""
                    /* Claude-inspired tan background and typography */
                    body {
                        background-color: #f7f5f3 !important;
                        font-family: 'Georgia', serif !important;
                    }
                    
                    .navbar {
                        background-color: #f7f5f3 !important;
                        font-family: 'Georgia', serif !important;
                        border-bottom: 1px solid #e5e7eb !important;
                        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1) !important;
                    }
                    
                    .navbar-brand {
                        font-family: 'Georgia', serif !important;
                        font-weight: 500 !important;
                        color: #1a1a1a !important;
                    }
                    
                    .nav-link {
                        font-family: 'Georgia', serif !important;
                        color: #4b5563 !important;
                    }
                    
                    .nav-link.active {
                        color: #1a1a1a !important;
                        font-weight: 500 !important;
                    }
                    
                    .container-fluid, .tab-content {
                        background-color: #f7f5f3 !important;
                    }
                """)
            ),
            ui.div(
                # Clean Header with Georgia Font
                ui.div(
                    ui.div(
                        ui.h1("Titan Property Management", 
                              class_="mb-2",
                              style="""
                                  font-family: 'Georgia', serif;
                                  font-size: 2rem;
                                  font-weight: 400;
                                  color: #1a1a1a;
                                  letter-spacing: -0.025em;
                              """),
                        ui.p("Property Management Dashboard", 
                             class_="mb-0",
                             style="""
                                 font-family: 'Georgia', serif;
                                 font-size: 1rem;
                                 color: #6b7280;
                                 font-weight: 400;
                             """),
                        class_="container py-4"
                    ),
                    style="""
                        background-color: #ffffff;
                        border-bottom: 1px solid #e5e7eb;
                        margin: 0;
                        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.05);
                    """
                ),

                # KPI Cards Section
                ui.div(
                    ui.output_ui("kpi_boxes"),
                    class_="container",
                    style="padding: 2rem 0;"
                ),

                # View By Filter
                ui.layout_columns(
                    ui.input_radio_buttons(
                        "view_by", 
                        "View By", 
                        choices=["Yearly", "Quarterly", "Monthly"], 
                        selected="Monthly",
                        inline=True
                    ),
                ),

                # Top Charts
                ui.layout_columns(
                    ui.card(
                        ui.card_header("Sales Revenue", class_="fw-bold fs-5 text-primary"),
                        ui.output_plot("revenue_plot"),
                        full_screen=True,
                        class_="bg-white shadow mt-3"
                    ),
                    ui.card(
                        ui.card_header("Cost Overview", class_="fw-bold fs-5 text-danger"),
                        ui.output_plot("costs_plot"),
                        full_screen=True,
                        class_="bg-white shadow mt-3"
                    ),
                ),

                # Bottom Charts
                ui.layout_columns(
                    ui.card(
                        ui.card_header("Net Income", class_="fw-bold fs-5 text-success"),
                        ui.output_plot("income_plot"),
                        full_screen=True,
                        class_="bg-white shadow mt-3"
                    ),
                    ui.card(
                        ui.card_header("Apartment Occupancy Status", class_="fw-bold fs-5 text-secondary"),
                        ui.output_plot("vacancy_plot"),
                        full_screen=True,
                        class_="bg-white shadow mt-3"
                    ),
                ),

                # Back Button
                ui.div(
                    ui.div(
                        ui.input_action_button(
                            "go_back", 
                            "← Back to Home", 
                            style="""
                                font-family: 'Georgia', serif;
                                background-color: #ffffff;
                                border: 1px solid #e5e7eb;
                                color: #374151;
                                padding: 0.5rem 1rem;
                                border-radius: 0.375rem;
                                font-size: 0.875rem;
                            """
                        ),
                        class_="text-end"
                    ),
                    class_="container",
                    style="padding: 1rem 0 2rem 0; background-color: #f7f5f3;"
                ),

                style="""
                    background-color: #f7f5f3;
                    min-height: 100vh;
                    font-family: 'Georgia', serif;
                """
            )
        ),
        
        # Start of Selection
        # LISTING GENERATOR TAB
        ui.nav_panel(
            "Listing Generator",
            ui.div(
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
                        style="font-family: 'Georgia', serif; background-color: #f9fafb; padding: 1.5rem;"
                    ),
                    ui.div(
                        ui.output_text_verbatim("listing_markdown"),
                        style="font-family: 'Georgia', serif; background-color: #ffffff; padding: 1.5rem;"
                    )
                ),
                style="background-color: #f7f5f3; min-height: 100vh; font-family: 'Georgia', serif;"
            )
        ),

        # IMAGE DESCRIBER TAB
        ui.nav_panel(
            "Image Describer",
            ui.div(
                ui.layout_sidebar(
                    ui.sidebar(
                        ui.input_file("upload_image", "Upload Image", accept=[".png", ".jpg", ".jpeg"]),
                        ui.input_action_button("describe_image", "Describe Image", class_="btn-primary mt-2"),
                        style="font-family: 'Georgia', serif; background-color: #f9fafb; padding: 1.5rem;"
                    ),
                    ui.card(
                        ui.output_ui("image_description_md"),
                        style="font-family: 'Georgia', serif; background-color: #ffffff; border: 1px solid #e5e7eb; padding: 1.5rem; margin: 1.5rem;"
                    )
                ),
                style="background-color: #f7f5f3; min-height: 100vh; font-family: 'Georgia', serif;"
            )
        ),

        # MAINTENANCE TAB
        ui.nav_panel(
            "Maintenance",
            ui.div(
                ui.page_fillable(
                    ui.chat_ui(id="maintenance_chat", messages=["Welcome to Maintenance Chat!"]),
                    fillable_mobile=True
                ),
                style="background-color: #f7f5f3; min-height: 100vh; font-family: 'Georgia', serif;"
            )
        ),

        # APPLICANT EVALUATION TAB
        ui.nav_panel(
            "Applicant Evaluation",
            ui.div(
                ui.layout_columns(
                    ui.card(
                        ui.h4("📋 Applicant Evaluation", style="font-family: 'Georgia', serif; color: #1a1a1a;"),
                        ui.p("Use these buttons to evaluate your rental applicants with AI:", style="font-family: 'Georgia', serif; color: #6b7280;"),
                        ui.div(
                            ui.input_action_button("eval_all_applicants", "📊 Evaluate All Applicants", class_="btn-success w-100 mb-2"),
                            ui.input_action_button("show_top_5", "🏆 Show Top 5 Applicants", class_="btn-info w-100 mb-2"),
                            ui.input_action_button("full_ranking", "📈 Full Ranking Report", class_="btn-warning w-100 mb-2"),
                            class_="d-grid gap-2"
                        ),
                        ui.hr(),
                        ui.h5("📝 Custom Query", style="font-family: 'Georgia', serif; color: #1a1a1a;"),
                        ui.input_text_area("custom_applicant_query", "Ask about applicants:", placeholder="e.g., 'Who has the best credit score?'", rows=3),
                        ui.input_action_button("submit_custom_query", "🚀 Submit Query", class_="btn-primary w-100 mt-2"),
                        style="background-color: #ffffff; border: 1px solid #e5e7eb; padding: 1.5rem; border-radius: 0.5rem;"
                    ),
                    ui.card(
                        ui.h4("📊 Results", style="font-family: 'Georgia', serif; color: #1a1a1a;"),
                        ui.div(
                            ui.output_ui("applicant_results_display"),
                            style="border: 1px solid #e5e7eb; padding: 1rem; background-color: #f9fafb; min-height: 400px; max-height: 600px; overflow-y: auto;"
                        ),
                        ui.div(ui.output_ui("applicant_loading_indicator"), class_="text-center mt-2"),
                        style="background-color: #ffffff; border: 1px solid #e5e7eb; padding: 1.5rem; border-radius: 0.5rem;"
                    )
                ),
                style="background-color: #f7f5f3; min-height: 100vh; font-family: 'Georgia', serif; padding: 2rem;"
            )
        ),

        # CONTRACT GENERATOR TAB
        ui.nav_panel(
            "Contract Generator",
            ui.div(
                ui.layout_sidebar(
                    ui.sidebar(
                        ui.input_text("contract_tenant_name", "Tenant Name"),
                        ui.input_text("contract_landlord_name", "Landlord Name"),
                        ui.input_text("contract_address", "Property Address"),
                        ui.input_text("contract_unit", "Apartment #"),
                        ui.input_date("contract_start", "Start Date"),
                        ui.input_date("contract_end", "End Date"),
                        ui.input_numeric("contract_rent", "Monthly Rent ($)", value=1000),
                        ui.input_numeric("contract_deposit", "Security Deposit ($)", value=1000),
                        ui.input_action_button("generate_contract", "📄 Generate Contract", class_="btn btn-primary mt-2"),
                        ui.download_button("download_contract", "📥 Download PDF"),
                        style="font-family: 'Georgia', serif; background-color: #f9fafb; padding: 1.5rem;"
                    ),
                    ui.card(
                        ui.output_ui("contract_preview"),
                        style="font-family: 'Georgia', serif; background-color: #ffffff; border: 1px solid #e5e7eb; padding: 1.5rem; margin: 1.5rem;"
                    )
                ),
                style="background-color: #ffffff; min-height: 100vh; font-family: 'Georgia', serif;"
            )
        ),

        ui.nav_panel(
            "Pricing Optimizer",
            ui.layout_columns(
                ui.card(
                    ui.card_header("💹 Optimized Rent Suggestions"),
                    ui.output_table("optimization_table"),
                    ui.input_action_button("optimize_prices", "🔄 Run Price Optimization", class_="btn-primary mt-3"),
                    full_screen=True,
                    class_="mt-3"
                ),
                ui.card(
                    ui.card_header("🔧 Price Optimization Summary"),
                    ui.output_ui("price_summary_table"),
                    full_screen=True,
                    class_="mt-3"
                )
            )
        ),

        title="Manager Dashboard"
    )