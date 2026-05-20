# from shiny import ui

# def landing_page():
#     return ui.tags.html(
#         ui.tags.head(
#             ui.tags.link(rel="stylesheet", href="styles.css")
#         ),
#         ui.tags.body(
#             ui.tags.div(
#                 {"class": "landing-wrapper"},
                
#                 # Background images
#                 ui.tags.div(
#                     {"class": "landing-block background-content"},
#                     ui.tags.img(src="images/home.jpg", alt="Apartment 1"),
#                     ui.tags.img(src="images/home2.jpg", alt="Apartment 2"),
#                     ui.tags.img(src="images/home3.jpg", alt="Apartment 3"),
#                     ui.tags.img(src="images/home4.jpg", alt="Apartment 4"),
#                 ),

#                 # Foreground content
#                 ui.tags.div(
#                     {"class": "landing-block foreground-content"},
#                     ui.tags.div(
#                         {"class": "foreground-text"},
#                         ui.tags.h1("Welcome!"),
#                         ui.input_action_button("go_tenant", "Looking for an Apartment?", class_="btn btn-primary m-3"),
#                         ui.input_action_button("go_manager", "Apartment Management", class_="btn btn-secondary m-3")
#                     )
#                 )
#             )
#         )
#     )

from shiny import ui

def landing_page():
    return ui.tags.html(
        ui.tags.head(
            ui.tags.link(rel="stylesheet", href="styles.css"),
            #ui.include_css("styles.css"),
            ui.tags.link(
                rel="stylesheet",
                href="https://fonts.googleapis.com/css2?family=Georgia:wght@400;700&display=swap"
            )
        ),
        ui.tags.body(
            ui.tags.div(
                {"class": "landing-wrapper"},
                
                # Header section
                ui.tags.div(
                    {"class": "landing-header"},
                    ui.tags.h1(
                        "Welcome to Rady Property Management",
                        {"class": "main-title"}
                    ),
                    ui.tags.div(
                        {"class": "scroll-indicator"},
                        ui.tags.p("Scroll down to get started", {"class": "scroll-text"}),
                        ui.tags.div({"class": "scroll-arrow"}, "↓")
                    )
                ),

                # Image Gallery section
                ui.tags.div(
                    {"class": "gallery-section"},
                    ui.tags.div(
                        {"class": "gallery-container"},
                        ui.tags.h2("Premium Properties", {"class": "gallery-title"}),
                        ui.tags.div(
                            {"class": "gallery-scroll"},
                            ui.tags.div(
                                {"class": "gallery-grid"},
                                ui.tags.div(
                                    {"class": "gallery-item"},
                                    ui.tags.img(src="images/home1.jpg", alt="Luxury Apartment Complex"),
                                    ui.tags.div(
                                        {"class": "gallery-overlay"},
                                        ui.tags.h4("Modern Living Spaces")
                                    )
                                ),
                                ui.tags.div(
                                    {"class": "gallery-item"},
                                    ui.tags.img(src="images/home2.jpg", alt="Beautiful Home Interior"),
                                    ui.tags.div(
                                        {"class": "gallery-overlay"},
                                        ui.tags.h4("Elegant Interiors")
                                    )
                                ),
                                ui.tags.div(
                                    {"class": "gallery-item"},
                                    ui.tags.img(src="images/home3.jpg", alt="Scenic Property View"),
                                    ui.tags.div(
                                        {"class": "gallery-overlay"},
                                        ui.tags.h4("Prime Locations")
                                    )
                                ),
                                ui.tags.div(
                                    {"class": "gallery-item"},
                                    ui.tags.img(src="images/home4.jpg", alt="Quality Property"),
                                    ui.tags.div(
                                        {"class": "gallery-overlay"},
                                        ui.tags.h4("Quality Amenities")
                                    )
                                ),
                                ui.tags.div(
                                    {"class": "gallery-item"},
                                    ui.tags.img(src="images/home5.jpg", alt="Luxury Living"),
                                    ui.tags.div(
                                        {"class": "gallery-overlay"},
                                        ui.tags.h4("Luxury Features")
                                    )
                                ),
                                ui.tags.div(
                                    {"class": "gallery-item"},
                                    ui.tags.img(src="images/home6.jpg", alt="Comfortable Spaces"),
                                    ui.tags.div(
                                        {"class": "gallery-overlay"},
                                        ui.tags.h4("Comfortable Living")
                                    )
                                ),
                                ui.tags.div(
                                    {"class": "gallery-item"},
                                    ui.tags.img(src="images/home7.jpg", alt="Modern Design"),
                                    ui.tags.div(
                                        {"class": "gallery-overlay"},
                                        ui.tags.h4("Contemporary Design")
                                    )
                                ),
                                ui.tags.div(
                                    {"class": "gallery-item"},
                                    ui.tags.img(src="images/home8.jpg", alt="Premium Finishes"),
                                    ui.tags.div(
                                        {"class": "gallery-overlay"},
                                        ui.tags.h4("Premium Finishes")
                                    )
                                ),
                                ui.tags.div(
                                    {"class": "gallery-item"},
                                    ui.tags.img(src="images/home9.jpg", alt="Stunning Views"),
                                    ui.tags.div(
                                        {"class": "gallery-overlay"},
                                        ui.tags.h4("Stunning Views")
                                    )
                                ),
                                ui.tags.div(
                                    {"class": "gallery-item"},
                                    ui.tags.img(src="images/home10.jpg", alt="Exceptional Quality"),
                                    ui.tags.div(
                                        {"class": "gallery-overlay"},
                                        ui.tags.h4("Exceptional Quality")
                                    )
                                )
                            )
                        )
                    )
                ),

                # Options section
                ui.tags.div(
                    {"class": "landing-options"},
                    ui.tags.div(
                        {"class": "options-container"},
                        ui.tags.h2("How can we help you today?", {"class": "options-title"}),
                        ui.tags.div(
                            {"class": "button-container"},
                            ui.tags.div(
                                {"class": "option-card"},
                                ui.tags.h3("Property Manager", {"class": "card-title"}),
                                ui.tags.p("Access your dashboard to manage properties, track revenue, and monitor occupancy.", {"class": "card-description"}),
                                ui.input_action_button("go_manager", "Management Dashboard", class_="btn btn-manager")
                            ),
                            ui.tags.div(
                                {"class": "option-card"},
                                ui.tags.h3("Tenant", {"class": "card-title"}),
                                ui.tags.p("Browse available apartments and find your perfect home.", {"class": "card-description"}),
                                ui.input_action_button("go_tenant", "Browse Apartments", class_="btn btn-tenant")
                            )
                        )
                    )
                )
            )
        )
    )
