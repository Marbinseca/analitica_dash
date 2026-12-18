import dash
import dash_bootstrap_components as dbc
import numpy as np
import pandas as pd
import plotly.express as px
from dash import Input, Output, State, callback, dash_table, dcc, html

dash.register_page(__name__, path="/outliers", title="Valores Atípicos")

layout = dbc.Container(
    [
        html.H1("Análisis de Valores Atípicos"),
        html.P(
            "Detecta valores atípicos con IQR o Z-score, visualízalos y decide si eliminarlos.",
            className="lead",
        ),
        dbc.Row(
    [
        dbc.Col(
            [
                html.Label("Método", className="small-label"),
                dcc.Dropdown(
                    id="outlier-method",
                    options=[
                        {"label": "IQR", "value": "iqr"},
                        {"label": "Z-score", "value": "zscore"},
                    ],
                    value="iqr",
                    clearable=False,
                ),
            ],
            md=3,
        ),
        dbc.Col(
            [
                html.Label("Columna numérica", className="small-label"),
                dcc.Dropdown(id="outlier-col"),
            ],
            md=3,
        ),
        dbc.Col(
            [
                html.Label("Umbral", className="small-label"),
                dcc.Input(
                    id="outlier-threshold",
                    type="number",
                    value=1.5,
                    step=0.1,
                    min=0.1,
                    style={"width": "100%"},
                ),
            ],
            md=2,
        ),
        dbc.Col(
            [
                html.Label("Acciones", className="small-label"),
                dbc.Stack(
                    [
                        dbc.Button(
                            "🗑️ Eliminar",
                            id="btn-remove-outliers",
                            color="danger",
                            size="sm",
                            className="w-50",
                        ),
                        dbc.Button(
                            "↩️ Restaurar",
                            id="btn-restore",
                            color="secondary",
                            size="sm",
                            className="w-50",
                        ),
                    ],
                    gap=2,
                ),
            ],
            md=4,
        ),
    ],
    className="mb-4 align-items-end",
),
        html.Div(id="outlier-summary", className="mb-3"),
        dcc.Graph(id="outlier-boxplot"),
        html.Hr(),
        html.H4("Valores atípicos detectados"),
        html.Div(id="outlier-table"),
        dcc.ConfirmDialog(
            id="confirm-remove",
            message="¿Seguro que deseas eliminar los valores atípicos detectados del dataset? Esta acción modifica los datos en la sesión.",
        ),
    ],
    fluid=True,
)


def detect_outliers(df, col, method, threshold):
    series = df[col].dropna()
    if series.empty:
        return pd.Series(False, index=df.index), 0

    if method == "iqr":
        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - threshold * iqr
        upper = q3 + threshold * iqr
        mask = (df[col] < lower) | (df[col] > upper)
    else:  # zscore
        mean = series.mean()
        std = series.std()
        if std == 0 or np.isnan(std):
            mask = pd.Series(False, index=df.index)
        else:
            z = (df[col] - mean) / std
            mask = z.abs() > threshold

    mask = mask.fillna(False)
    return mask, int(mask.sum())


@callback(
    Output("outlier-col", "options"),
    Output("outlier-col", "value"),
    Input("store-df", "data"),
)
def populate_cols(data):
    if not data:
        return [], None
    df = pd.DataFrame(data)
    num_cols = df.select_dtypes(include="number").columns.tolist()
    options = [{"label": c, "value": c} for c in num_cols]
    return options, (num_cols[0] if num_cols else None)


@callback(
    Output("outlier-summary", "children"),
    Output("outlier-boxplot", "figure"),
    Output("outlier-table", "children"),
    Input("outlier-col", "value"),
    Input("outlier-method", "value"),
    Input("outlier-threshold", "value"),
    Input("store-df", "data"),
)
def update_outliers(col, method, threshold, data):
    if not data:
        return (
            dbc.Alert("⚠️ Primero carga un CSV en 'Cargar Datos'.", color="warning"),
            px.box(title="Sin datos"),
            "",
        )
    if not col:
        return (
            dbc.Alert("Selecciona una columna numérica.", color="info"),
            px.box(title="Selecciona una columna"),
            "",
        )

    df = pd.DataFrame(data)
    try:
        threshold = float(threshold) if threshold is not None else 1.5
    except (TypeError, ValueError):
        threshold = 1.5

    mask, n_out = detect_outliers(df, col, method, threshold)

    summary = dbc.Alert(
        f"Columna: {col} | Método: {method.upper()} | Umbral: {threshold} | "
        f"Atípicos detectados: {n_out} de {len(df)} filas "
        f"({n_out / len(df) * 100:.2f}%)",
        color="danger" if n_out > 0 else "success",
    )

    fig = px.box(
        df,
        y=col,
        points="outliers",
        template="plotly_dark",
        title=f"Box plot de {col}",
    )
    fig.update_traces(marker_color="#ffb300", line_color="#d32f2f")
    fig.update_layout(margin=dict(l=40, r=20, t=50, b=40))

    if n_out == 0:
        table = html.P(
            "No se detectaron valores atípicos con este criterio.",
            style={"color": "#9e9e9e"},
        )
    else:
        out_df = df[mask][[col]].copy()
        out_df.insert(0, "índice", out_df.index)
        table = dash_table.DataTable(
            data=out_df.head(200).to_dict("records"),
            columns=[{"name": c, "id": c} for c in out_df.columns],
            style_table={"overflowX": "auto"},
            style_cell={"textAlign": "left", "padding": "6px", "fontFamily": "Arial"},
            style_header={
                "backgroundColor": "#000000",
                "color": "#ffb300",
                "fontWeight": "bold",
            },
            page_size=15,
        )

    return summary, fig, table


@callback(
    Output("confirm-remove", "displayed"),
    Input("btn-remove-outliers", "n_clicks"),
    prevent_initial_call=True,
)
def open_confirm(n_clicks):
    if n_clicks:
        return True
    return False


@callback(
    Output("store-df", "data", allow_duplicate=True),
    Input("confirm-remove", "submit_n_clicks"),
    State("outlier-col", "value"),
    State("outlier-method", "value"),
    State("outlier-threshold", "value"),
    State("store-df", "data"),
    prevent_initial_call=True,
)
def remove_outliers(submit_n_clicks, col, method, threshold, data):
    if not submit_n_clicks or not data or not col:
        return dash.no_update

    df = pd.DataFrame(data)
    try:
        threshold = float(threshold) if threshold is not None else 1.5
    except (TypeError, ValueError):
        threshold = 1.5

    mask, n_out = detect_outliers(df, col, method, threshold)
    if n_out == 0:
        return dash.no_update

    cleaned = df[~mask].reset_index(drop=True)
    return cleaned.to_dict("records")


@callback(
    Output("store-df", "data", allow_duplicate=True),
    Input("btn-restore", "n_clicks"),
    State("store-df-original", "data"),
    prevent_initial_call=True,
)
def restore_original(n_clicks, original_data):
    if n_clicks and original_data:
        return original_data
    return dash.no_update