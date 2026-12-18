import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Input, Output, callback, dash_table, dcc, html

dash.register_page(__name__, path="/correlation", title="Correlación")

layout = dbc.Container(
    [
        html.H1("Análisis de Correlación"),
        html.P("Matriz de correlación y pares más relacionados.", className="lead"),
        html.Div(id="corr-content"),
    ],
    fluid=True,
)


@callback(
    Output("corr-content", "children"),
    Input("store-df", "data"),
)
def update_correlation(data):
    if not data:
        return dbc.Alert("⚠️ Primero carga un CSV en la página 'Cargar Datos'.", color="warning")

    df = pd.DataFrame(data)
    num_df = df.select_dtypes(include="number")

    if num_df.shape[1] < 2:
        return dbc.Alert("Se necesitan al menos dos columnas numéricas para correlación.", color="info")

    corr = num_df.corr().round(2)

    fig = px.imshow(
        corr,
        text_auto=True,
        color_continuous_scale="RdBu_r",
        zmin=-1,
        zmax=1,
        title="Matriz de correlación",
    )
    fig.update_layout(template="plotly_white", margin=dict(l=40, r=20, t=60, b=40))

    # Pares más correlacionados (sin diagonal)
    pairs = []
    cols = corr.columns.tolist()
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            pairs.append({"par": f"{cols[i]} ↔ {cols[j]}", "correlación": corr.iloc[i, j]})
    pairs_df = pd.DataFrame(pairs).sort_values("correlación", key=lambda s: s.abs(), ascending=False)

    table = dash_table.DataTable(
        data=pairs_df.round(3).to_dict("records"),
        columns=[{"name": c, "id": c} for c in pairs_df.columns],
        style_table={"overflowX": "auto"},
        style_cell={"textAlign": "left", "padding": "6px", "fontFamily": "Arial"},
        style_header={"backgroundColor": "#00324D", "color": "white", "fontWeight": "bold"},
        page_size=10,
    )

    return html.Div(
        [
            dcc.Graph(figure=fig),
            html.Hr(),
            html.H4("Pares más correlacionados"),
            table,
        ]
    )