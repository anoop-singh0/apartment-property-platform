# from shiny import ui

# def tenant_chat():
#     return ui.page_fillable(
#         # Background image (fixed, behind everything)
#         ui.img(
#             src="images/home.jpg",
#             alt="Background",
#             style="position:fixed; top:0; left:0; width:100vw; height:100vh; object-fit:cover; z-index:-1;"
#         ),
#         # Back button
#         ui.input_action_button(
#             "go_back", "← Back to Home",
#             class_="btn btn-link",
#             style="position:absolute; top:10px; left:10px; z-index:1;"
#         ),
#         # Centered chatbox
#         ui.div(
#             ui.chat_ui(
#                 id="tenant_chat",
#                 messages=["Hi! Ask me anything about our apartments or book a tour."],
#                 height="80vh"  # Use 80vh for some margin, or 100vh for full height
#             ),
#             style="display:flex; justify-content:center; align-items:center; height:100vh; width:100vw; background-color:rgba(255,255,255,0.9);"
#         )
#     )

from shiny import ui

def tenant_chat():
    return ui.page_fillable(
        # Add elegant styling to match landing page and manager dashboard
        ui.tags.head(
            ui.tags.style("""
                /* Elegant tan background and Georgia typography */
                body {
                    background-color: #f7f5f3 !important;
                    font-family: 'Georgia', serif !important;
                    margin: 0;
                    padding: 0;
                }
                
                /* Chat container styling */
                .chat-container {
                    background: linear-gradient(135deg, #f7f5f3 0%, #e8e0d3 100%);
                    min-height: 100vh;
                    font-family: 'Georgia', serif;
                }
                
                /* Header styling */
                .tenant-header {
                    background-color: #ffffff;
                    border-bottom: 1px solid #d4af94;
                    box-shadow: 0 2px 8px rgba(60, 36, 21, 0.1);
                    padding: 1.5rem 2rem;
                }
                
                /* Chat interface styling */
                .chat-wrapper {
                    max-width: 900px;
                    margin: 0 auto;
                    padding: 2rem;
                    background-color: #ffffff;
                    border-radius: 15px;
                    box-shadow: 0 8px 25px rgba(60, 36, 21, 0.1);
                    border: 1px solid #d4af94;
                }
                
                /* Back button styling */
                .back-button {
                    font-family: 'Georgia', serif !important;
                    background-color: #8b4513 !important;
                    color: #f7f5f3 !important;
                    border: 2px solid #8b4513 !important;
                    padding: 0.75rem 1.5rem !important;
                    border-radius: 10px !important;
                    font-weight: bold !important;
                    transition: all 0.3s ease !important;
                }
                
                .back-button:hover {
                    background-color: #6b3410 !important;
                    transform: translateY(-2px) !important;
                    box-shadow: 0 6px 15px rgba(139, 69, 19, 0.3) !important;
                }
            """)
        ),
        
        # Main container with elegant styling
        ui.div(
            # Header section
            ui.div(
                ui.div(
                    ui.h1(
                        "Rady Property Management",
                        style="""
                            font-family: 'Georgia', serif;
                            font-size: 2rem;
                            font-weight: 400;
                            color: #3c2415;
                            margin: 0 0 0.5rem 0;
                            letter-spacing: -0.025em;
                        """
                    ),
                    ui.p(
                        "Find Your Perfect Home",
                        style="""
                            font-family: 'Georgia', serif;
                            font-size: 1.1rem;
                            color: #8b7355;
                            margin: 0;
                            font-style: italic;
                        """
                    ),
                    class_="container"
                ),
                class_="tenant-header"
            ),
            
            # Back button positioned elegantly
            ui.div(
                ui.input_action_button(
                    "go_back", 
                    "← Back to Home",
                    class_="back-button"
                ),
                style="position: absolute; top: 1.5rem; right: 2rem; z-index: 10;"
            ),
            
            # Chat section with elegant container
            ui.div(
                ui.div(
                    ui.h3(
                        "Chat with Our Assistant",
                        style="""
                            font-family: 'Georgia', serif;
                            color: #3c2415;
                            text-align: center;
                            margin-bottom: 1rem;
                            font-weight: bold;
                        """
                    ),
                    
                    # Example prompts section
                    ui.div(
                        ui.p(
                            "Try asking about:",
                            style="""
                                font-family: 'Georgia', serif;
                                color: #8b7355;
                                text-align: center;
                                margin-bottom: 1rem;
                                font-style: italic;
                            """
                        ),
                        ui.div(
                            ui.input_action_button(
                                "example_1", 
                                "🏠 Show me available apartments",
                                style="""
                                    font-family: 'Georgia', serif;
                                    background-color: #ffffff;
                                    border: 1px solid #d4af94;
                                    color: #8b7355;
                                    padding: 0.5rem 1rem;
                                    border-radius: 8px;
                                    font-size: 0.9rem;
                                    margin: 0.25rem;
                                    transition: all 0.3s ease;
                                """
                            ),
                            ui.input_action_button(
                                "example_2", 
                                "💰 What are the rental prices?",
                                style="""
                                    font-family: 'Georgia', serif;
                                    background-color: #ffffff;
                                    border: 1px solid #d4af94;
                                    color: #8b7355;
                                    padding: 0.5rem 1rem;
                                    border-radius: 8px;
                                    font-size: 0.9rem;
                                    margin: 0.25rem;
                                    transition: all 0.3s ease;
                                """
                            ),
                            ui.input_action_button(
                                "example_3", 
                                "🎯 I need a 2-bedroom apartment",
                                style="""
                                    font-family: 'Georgia', serif;
                                    background-color: #ffffff;
                                    border: 1px solid #d4af94;
                                    color: #8b7355;
                                    padding: 0.5rem 1rem;
                                    border-radius: 8px;
                                    font-size: 0.9rem;
                                    margin: 0.25rem;
                                    transition: all 0.3s ease;
                                """
                            ),
                            ui.input_action_button(
                                "example_4", 
                                "📅 Schedule a tour",
                                style="""
                                    font-family: 'Georgia', serif;
                                    background-color: #ffffff;
                                    border: 1px solid #d4af94;
                                    color: #8b7355;
                                    padding: 0.5rem 1rem;
                                    border-radius: 8px;
                                    font-size: 0.9rem;
                                    margin: 0.25rem;
                                    transition: all 0.3s ease;
                                """
                            ),
                            ui.input_action_button(
                                "example_5", 
                                "🏊 What amenities are available?",
                                style="""
                                    font-family: 'Georgia', serif;
                                    background-color: #ffffff;
                                    border: 1px solid #d4af94;
                                    color: #8b7355;
                                    padding: 0.5rem 1rem;
                                    border-radius: 8px;
                                    font-size: 0.9rem;
                                    margin: 0.25rem;
                                    transition: all 0.3s ease;
                                """
                            ),
                            ui.input_action_button(
                                "example_6", 
                                "📍 Tell me about the neighborhood",
                                style="""
                                    font-family: 'Georgia', serif;
                                    background-color: #ffffff;
                                    border: 1px solid #d4af94;
                                    color: #8b7355;
                                    padding: 0.5rem 1rem;
                                    border-radius: 8px;
                                    font-size: 0.9rem;
                                    margin: 0.25rem;
                                    transition: all 0.3s ease;
                                """
                            ),
                            style="""
                                display: flex;
                                flex-wrap: wrap;
                                justify-content: center;
                                gap: 0.5rem;
                                margin-bottom: 1.5rem;
                            """
                        ),
                        style="text-align: center;"
                    ),
                    
                    ui.chat_ui(
                        id="tenant_chat",
                        messages=["Hi! I'm here to help you find your perfect apartment. Ask me anything about our properties, amenities, or schedule a tour!"],
                        height="60vh"
                    ),
                    class_="chat-wrapper"
                ),
                style="padding: 3rem 2rem; display: flex; justify-content: center; align-items: flex-start; min-height: calc(100vh - 120px);"
            ),
            
            class_="chat-container"
        )
    )