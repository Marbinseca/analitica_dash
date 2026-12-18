import dash
import dash_bootstrap_components as dbc
import pandas as pd
from dash import Input, Output, callback, dash_table, dcc, html

dash.register_page(__name__, path="/descriptive", title="Estadísticas")

layout = dbc.Container(
    [
        html.H1("Estadísticas Descriptivas"),
        html.P("Resumen numérico y categórico del dataset cargado.", className="lead"),
        html.Div(id="descriptive-content"),
    ],
    fluid=True,
)


def build_descriptive(df: pd.DataFrame):
    n_rows, n_cols = df.shape

    basic = dbc.Row(
        [
            dbc.Col(dbc.Card([html.H5("Filas"), html.H3(n_rows)], body=True), md=3),
            dbc.Col(dbc.Card([html.H5("Columnas"), html.H3(n_cols)], body=True), md=3),
            dbc.Col(dbc.Card([html.H5("Numéricas"), html.H3(len(df.select_dtypes(include="number").columns))], body=True), md=3),
            dbc.Col(dbc.Card([html.H5("Categóricas"), html.H3(len(df.select_dtypes(exclude="number").columns))], body=True), md=3),
        ],
        className="mb-4",
    )

    # Estadísticas numéricas
    num_cols = df.select_dtypes(include="number").columns.tolist()
    if num_cols:
        desc = df[num_cols].describe().T.reset_index()
        desc.columns = ["columna"] + list(desc.columns[1:])
        desc = desc.round(2)
        num_table = dash_table.DataTable(
            data=desc.to_dict("records"),
            columns=[{"name": c, "id": c} for c in desc.columns],
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "left", "padding": "6px", "fontFamily": "Arial"},
            style_header={"backgroundColor": "#00324D", "color": "white", "fontWeight": "bold"},
            page_size=15,
        )
    else:
        num_table = html.P("No hay columnas numéricas.")

    # Estadísticas categóricas
    cat_cols = df.select_dtypes(exclude="number").columns.tolist()
    if cat_cols:
        cat_rows = []
        for c in cat_cols:
            cat_rows.append(
                {
                    "columna": c,
                    "únicos": df[c].nunique(),
                    "moda": df[c].mode().iloc[0] if not df[c].mode().empty else None,
                    "nulos": int(df[c].isna().sum()),
                }
            )
        cat_table = dash_table.DataTable(
            data=cat_rows,
            columns=[{"name": c, "id": c} for c in ["columna", "únicos", "moda", "nulos"]],
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "left", "padding": "6px", "fontFamily": "Arial"},
            style_header={"backgroundColor": "#00324D", "color": "white", "fontWeight": "bold"},
            page_size=15,
        )
    else:
        cat_table = html.P("No hay columnas categóricas.")

    # Nulos por columna
    nulls = df.isna().sum().reset_index()
    nulls.columns = ["columna", "nulos"]
    nulls["porcentaje"] = (nulls["nulos"] / len(df) * 100).round(2)
    null_table = dash_table.DataTable(
        data=nulls.to_dict("records"),
        columns=[{"name": c, "id": c} for c in nulls.columns],
        style_table={"overflowX": "auto"},
        style_cell={"textAlign": "left", "padding": "6px", "fontFamily": "Arial"},
        style_header={"backgroundColor": "#00324D", "color": "white", "fontWeight": "bold"},
        page_size=15,
    )

    return html.Div(
        [
            basic,
            html.H4("Estadísticas numéricas"),
            num_table,
            html.Hr(),
            html.H4("Estadísticas categóricas"),
            cat_table,
            html.Hr(),
            html.H4("Valores faltantes"),
            null_table,
        ]
    )


@callback(
    Output("descriptive-content", "children"),
    Input("store-df", "data"),
)
def update_descriptive(data):
    if not data:
        return dbc.Alert("⚠️ Primero carga un CSV en la página 'Cargar Datos'.", color="warning")
    df = pd.DataFrame(data)
    return build_descriptive(df)