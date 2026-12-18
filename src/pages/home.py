import base64
import io

import dash
import dash_bootstrap_components as dbc
import pandas as pd
from dash import Input, Output, State, callback, dcc, html
from dash import dash_table

dash.register_page(__name__, path="/", title="Cargar Datos")

layout = dbc.Container(
    [
        html.H1("Carga de Datos"),
        html.P("Sube un archivo CSV para iniciar el análisis.", className="lead"),
        html.Div(
            dcc.Upload(
                id="upload-csv",
                children=html.Div(["Arrastra o ", html.B("selecciona un archivo CSV")]),
                multiple=False,
                accept=".csv",
                className="upload-box",
            ),
        ),
        html.Div(id="upload-status", style={"marginTop": "1rem", "fontWeight": "bold"}),
        html.Hr(),
        html.H4("Vista previa (primeras 10 filas)"),
        html.Div(id="preview-table"),
    ],
    fluid=True,
)


@callback(
    Output("store-df", "data"),
    Output("store-df-original", "data"),
    Output("upload-status", "children"),
    Output("preview-table", "children"),
    Input("upload-csv", "contents"),
    State("upload-csv", "filename"),
    prevent_initial_call=True,
)
def load_csv(contents, filename):
    if contents is None:
        return None, None, "No se ha cargado ningún archivo", ""

    try:
        _, payload = contents.split(",", 1)
        decoded = base64.b64decode(payload)

        try:
            text = decoded.decode("utf-8")
        except UnicodeDecodeError:
            text = decoded.decode("latin-1")

        df = pd.read_csv(io.StringIO(text))
        data = df.to_dict("records")
        columns = [{"name": c, "id": c} for c in df.columns]

        table = dash_table.DataTable(
            data=data[:10],
            columns=columns,
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "left", "padding": "6px", "fontFamily": "Arial"},
            style_header={
                "backgroundColor": "#000000",
                "color": "#ffb300",
                "fontWeight": "bold",
            },
            page_size=10,
        )

        status = f"✅ {filename} — {len(df)} filas × {len(df.columns)} columnas"
        return data, data, status, table

    except Exception as e:
        return None, None, f"❌ Error al leer el CSV: {e}", ""