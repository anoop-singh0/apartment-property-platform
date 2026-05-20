from shiny import App, ui, render, reactive
import sys
import os
from server_logic import build_server
from views.landing import landing_page
from views.tenant_chat import tenant_chat
from views.manager_dashboard import manager_dashboard
import os
import pandas as pd
import time

current_page = reactive.Value("landing")

def app_ui():
    return ui.page_fluid(ui.output_ui("page_ui"))

def server(input, output, session):
    build_server(input, output, session, current_page)

    @output
    @render.ui
    def page_ui():
        if current_page.get() == "landing":
            return landing_page()
        elif current_page.get() == "manager":
            return manager_dashboard()
        elif current_page.get() == "tenant":
            return tenant_chat()
        return ui.h3("📋 Page not found")

static_path = os.path.join(os.path.dirname(__file__), "static")
app = App(app_ui(), server, static_assets=static_path)
