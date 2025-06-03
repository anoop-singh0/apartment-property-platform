from shiny import ui

def landing_page():
    return ui.tags.html(
        ui.tags.head(
            ui.tags.link(rel="stylesheet", href="styles.css")
        ),
        ui.tags.body(
            ui.tags.div(
                {"class": "landing-wrapper"},
                
                # Background images
                ui.tags.div(
                    {"class": "landing-block background-content"},
                    ui.tags.img(src="images/home.jpg", alt="Apartment 1"),
                    ui.tags.img(src="images/home2.jpg", alt="Apartment 2"),
                    ui.tags.img(src="images/home3.jpg", alt="Apartment 3"),
                    ui.tags.img(src="images/home4.jpg", alt="Apartment 4"),
                ),

                # Foreground content
                ui.tags.div(
                    {"class": "landing-block foreground-content"},
                    ui.tags.div(
                        {"class": "foreground-text"},
                        ui.tags.h1("Welcome!"),
                        ui.input_action_button("go_tenant", "Looking for an Apartment?", class_="btn btn-primary m-3"),
                        ui.input_action_button("go_manager", "Apartment Management", class_="btn btn-secondary m-3")
                    )
                )
            )
        )
    )
