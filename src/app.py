import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import dash
import dash_bootstrap_components as dbc
from dash import Dash, dcc, html

app = Dash(
    __name__,
    use_pages=True,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    suppress_callback_exceptions=True,
)
server = app.server

SIDEBAR_STYLE = {
    "position": "fixed",
    "top": 0,
    "left": 0,
    "bottom": 0,
    "width": "17rem",
    "padding": "2rem 1rem",
    "background-color": "#000000",
    "color": "#e0e0e0",
    "borderRight": "1px solid #2a2a2a",
}

sidebar = html.Div(
    [
        html.Div(
            [
                html.Span("CURSO", className="sidebar-brand-tag"),
                html.H2("Analítica de Datos", className="sidebar-title"),
                html.P(
                    "Programación para Analítica de Datos",
                    className="sidebar-subtitle",
                ),
            ],
            className="sidebar-header",
        ),
        html.Hr(className="sidebar-divider"),
        dbc.Nav(
            [
                dbc.NavLink("📤 Cargar Datos", href="/", active="exact"),
                dbc.NavLink("🧪 Calidad", href="/quality", active="exact"),
                dbc.NavLink("📊 Estadísticas", href="/descriptive", active="exact"),
                dbc.NavLink("📈 Gráficas", href="/charts", active="exact"),
                dbc.NavLink("🔗 Correlación", href="/correlation", active="exact"),
                dbc.NavLink("⚠️ Atípicos", href="/outliers", active="exact"),
            ],
            vertical=True,
            pills=True,
            class_name="sidebar-nav",
        ),
    ],
    style=SIDEBAR_STYLE,
    className="sidebar",
)

CONTENT_STYLE = {
    "marginLeft": "18rem",
    "padding": "2rem 1rem",
}

app.layout = html.Div(
    [
        dcc.Location(id="url"),
        dcc.Store(id="store-df", storage_type="memory"),
        dcc.Store(id="store-df-original", storage_type="memory"),
        sidebar,
        html.Div(id="page-content", style=CONTENT_STYLE, children=dash.page_container),
    ]
)

if __name__ == "__main__":
    app.run(debug=True, port=8050)