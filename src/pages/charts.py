import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Input, Output, callback, dcc, html

dash.register_page(__name__, path="/charts", title="Gráficas")

layout = dbc.Container(
    [
        html.H1("Visualización Gráfica"),
        html.P("Selecciona columnas y tipo de gráfica.", className="lead"),
        dbc.Row(
            [
                dbc.Col([html.Label("Columna X"), dcc.Dropdown(id="x-col")], md=4),
                dbc.Col([html.Label("Columna Y"), dcc.Dropdown(id="y-col")], md=4),
                dbc.Col(
                    [
                        html.Label("Tipo de gráfica"),
                        dcc.Dropdown(
                            id="chart-type",
                            options=[
                                {"label": "Histograma", "value": "hist"},
                                {"label": "Barras", "value": "bar"},
                                {"label": "Dispersión", "value": "scatter"},
                                {"label": "Box", "value": "box"},
                                {"label": "Líneas", "value": "line"},
                            ],
                            value="hist",
                            clearable=False,
                        ),
                    ],
                    md=4,
                ),
            ],
            className="mb-4",
        ),
        dcc.Graph(id="main-chart"),
    ],
    fluid=True,
)


@callback(
    Output("x-col", "options"),
    Output("y-col", "options"),
    Output("x-col", "value"),
    Output("y-col", "value"),
    Input("store-df", "data"),
)
def populate_dropdowns(data):
    if not data:
        return [], [], None, None
    df = pd.DataFrame(data)
    cols = df.columns.tolist()
    options = [{"label": c, "value": c} for c in cols]
    return options, options, cols[0], cols[1] if len(cols) > 1 else cols[0]


@callback(
    Output("main-chart", "figure"),
    Input("x-col", "value"),
    Input("y-col", "value"),
    Input("chart-type", "value"),
    Input("store-df", "data"),
)
def update_chart(x, y, chart_type, data):
    if not data or not x or not y:
        return px.scatter(title="Carga un CSV y selecciona columnas")

    df = pd.DataFrame(data)

    if chart_type == "hist":
        fig = px.histogram(df, x=x, title=f"Histograma de {x}", template="plotly_white")
    elif chart_type == "bar":
        counts = df[x].value_counts().reset_index()
        counts.columns = [x, "count"]
        fig = px.bar(counts, x=x, y="count", title=f"Frecuencia de {x}", template="plotly_white")
    elif chart_type == "scatter":
        fig = px.scatter(df, x=x, y=y, title=f"{y} vs {x}", template="plotly_white")
    elif chart_type == "box":
        fig = px.box(df, x=x, y=y, title=f"Box: {y} por {x}", template="plotly_white")
    elif chart_type == "line":
        fig = px.line(df, x=x, y=y, title=f"{y} a lo largo de {x}", template="plotly_white")
    else:
        fig = px.scatter(title="Tipo no soportado")

    fig.update_layout(margin=dict(l=40, r=20, t=50, b=40))
    return fig