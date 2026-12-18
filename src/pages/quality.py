import dash
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
from dash import Input, Output, callback, dash_table, dcc, html

dash.register_page(__name__, path="/quality", title="Calidad de Datos")

layout = dbc.Container(
    [
        html.H1("Calidad de Datos"),
        html.P(
            "Informe de salud del dataset: valores faltantes, duplicados, tipos de datos y puntuación global.",
            className="lead",
        ),
        html.Div(id="quality-content"),
    ],
    fluid=True,
)


def compute_quality(df: pd.DataFrame):
    total_cells = df.shape[0] * df.shape[1]
    missing_cells = int(df.isna().sum().sum())
    missing_pct = (missing_cells / total_cells * 100) if total_cells else 0

    dup_rows = int(df.duplicated().sum())
    dup_pct = (dup_rows / len(df) * 100) if len(df) else 0

    # Distribución de tipos
    type_counts = df.dtypes.astype(str).value_counts().reset_index()
    type_counts.columns = ["tipo", "cantidad"]

    # Puntuación simple (0-100)
    score = 100
    score -= missing_pct * 0.5
    score -= dup_pct * 0.5
    score = max(0, min(100, round(score, 1)))

    if score >= 85:
        color, label = "success", "Buena"
    elif score >= 60:
        color, label = "warning", "Aceptable"
    else:
        color, label = "danger", "Baja"

    return {
        "rows": len(df),
        "cols": df.shape[1],
        "missing_cells": missing_cells,
        "missing_pct": round(missing_pct, 2),
        "dup_rows": dup_rows,
        "dup_pct": round(dup_pct, 2),
        "type_counts": type_counts,
        "score": score,
        "color": color,
        "label": label,
    }


def build_quality(df: pd.DataFrame):
    q = compute_quality(df)

    # Tarjetas de indicadores
    cards = dbc.Row(
        [
            dbc.Col(
                dbc.Card(
                    [
                        html.H5("Puntuación"),
                        html.H3(f"{q['score']} / 100"),
                        html.P(q["label"], style={"color": "#ffb300", "margin": 0}),
                    ],
                    body=True,
                ),
                md=3,
            ),
            dbc.Col(
                dbc.Card(
                    [html.H5("Filas"), html.H3(q["rows"])],
                    body=True,
                ),
                md=3,
            ),
            dbc.Col(
                dbc.Card(
                    [html.H5("Columnas"), html.H3(q["cols"])],
                    body=True,
                ),
                md=3,
            ),
            dbc.Col(
                dbc.Card(
                    [html.H5("Duplicados"), html.H3(f"{q['dup_rows']} ({q['dup_pct']}%)")],
                    body=True,
                ),
                md=3,
            ),
        ],
        className="mb-4",
    )

    alert = dbc.Alert(
        f"Valores faltantes: {q['missing_cells']} celdas ({q['missing_pct']}%) | "
        f"Filas duplicadas: {q['dup_rows']} ({q['dup_pct']}%)",
        color=q["color"],
    )

    # Gráfico de faltantes por columna
    nulls = df.isna().sum().reset_index()
    nulls.columns = ["columna", "faltantes"]
    nulls["porcentaje"] = (nulls["faltantes"] / len(df) * 100).round(2)
    nulls = nulls.sort_values("faltantes", ascending=True)

    fig_missing = px.bar(
        nulls,
        x="faltantes",
        y="columna",
        orientation="h",
        text="porcentaje",
        title="Valores faltantes por columna",
        template="plotly_dark",
        color="faltantes",
        color_continuous_scale=["#2a2a2a", "#d32f2f"],
    )
    fig_missing.update_layout(
        margin=dict(l=40, r=20, t=50, b=40),
        coloraxis_showscale=False,
    )

    # Gráfico de tipos de datos
    fig_types = px.pie(
        q["type_counts"],
        names="tipo",
        values="cantidad",
        title="Distribución de tipos de datos",
        template="plotly_dark",
        color_discrete_sequence=["#d32f2f", "#ff8f00", "#ffb300", "#9e9e9e", "#616161"],
    )
    fig_types.update_layout(margin=dict(l=40, r=20, t=50, b=40))

    # Tabla de faltantes
    table = dash_table.DataTable(
        data=nulls.sort_values("faltantes", ascending=False).to_dict("records"),
        columns=[{"name": c, "id": c} for c in nulls.columns],
        style_table={"overflowX": "auto"},
        style_cell={"textAlign": "left", "padding": "6px", "fontFamily": "Arial"},
        style_header={
            "backgroundColor": "#000000",
            "color": "#ffb300",
            "fontWeight": "bold",
        },
        page_size=15,
    )

    return html.Div(
        [
            cards,
            alert,
            dbc.Row(
                [
                    dbc.Col(dcc.Graph(figure=fig_missing), md=7),
                    dbc.Col(dcc.Graph(figure=fig_types), md=5),
                ],
                className="mb-4",
            ),
            html.H4("Detalle de valores faltantes"),
            table,
        ]
    )


@callback(
    Output("quality-content", "children"),
    Input("store-df", "data"),
)
def update_quality(data):
    if not data:
        return dbc.Alert(
            "⚠️ Primero carga un CSV en la página 'Cargar Datos'.",
            color="warning",
        )
    df = pd.DataFrame(data)
    return build_quality(df)