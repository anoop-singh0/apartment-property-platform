from shiny import ui

def tenant_chat():
    return ui.page_fillable(
        # Background image (fixed, behind everything)
        ui.img(
            src="images/home.jpg",
            alt="Background",
            style="position:fixed; top:0; left:0; width:100vw; height:100vh; object-fit:cover; z-index:-1;"
        ),
        # Back button
        ui.input_action_button(
            "go_back", "← Back to Home",
            class_="btn btn-link",
            style="position:absolute; top:10px; left:10px; z-index:1;"
        ),
        # Centered chatbox
        ui.div(
            ui.chat_ui(
                id="tenant_chat",
                messages=["Hi! Ask me anything about our apartments or book a tour."],
                height="80vh"  # Use 80vh for some margin, or 100vh for full height
            ),
            style="display:flex; justify-content:center; align-items:center; height:100vh; width:100vw; background-color:rgba(255,255,255,0.9);"
        )
    )