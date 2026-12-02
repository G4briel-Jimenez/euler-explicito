import numpy as np
import plotly.graph_objects as go
import streamlit as st

from euler import PROBLEMAS, exacta_lineal


TINTA = "#26284b"
EULER = "#6243d0"
AMBAR = "#a65c12"
ROJO = "#ba3e6d"
GRIS = "#53546c"
REJILLA = "#ebE8f4"

CONFIG = {
    "displaylogo": False,
    "scrollZoom": False,
    "modeBarButtonsToRemove": ["lasso2d", "select2d"],
}


def numero(valor):
    return f"{valor:.7g}".replace(".", ",")


def latex_numero(valor):
    mantisa, separador, exponente = numero(valor).partition("e")
    mantisa = mantisa.replace(",", "{,}")
    if separador:
        return rf"{mantisa}\times 10^{{{int(exponente)}}}"
    return mantisa


def figura(eje_x, eje_y, *, altura=365, x_log=False, y_log=False):
    grafica = go.Figure()
    grafica.update_layout(
        template="plotly_white",
        height=altura,
        margin=dict(l=12, r=20, t=48, b=8),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#ffffff",
        font=dict(family="system-ui, sans-serif", size=13, color=GRIS),
        hovermode="x unified",
        legend=dict(
            orientation="h", x=0, y=1.03, yanchor="bottom",
            font=dict(size=12, color=TINTA),
        ),
        separators=",.",
    )
    grafica.update_xaxes(
        title_text=eje_x, gridcolor=REJILLA, zerolinecolor=REJILLA,
        type="log" if x_log else "linear", automargin=True,
    )
    grafica.update_yaxes(
        title_text=eje_y, gridcolor=REJILLA, zerolinecolor=REJILLA,
        type="log" if y_log else "linear", automargin=True,
    )
    return grafica


def curva(grafica, t, y, nombre, color, *, trazo="solid", simbolo=None):
    grafica.add_trace(go.Scatter(
        x=t, y=y, name=nombre,
        mode="lines+markers" if simbolo else "lines",
        line=dict(color=color, width=2.4, dash=trazo),
        marker=dict(size=6, symbol=simbolo),
        hovertemplate="%{y:.7g}",
    ))


def mostrar_grafica(grafica, clave, *, estatica=False):
    st.plotly_chart(
        grafica, key=clave, theme=None, width="stretch",
        config={**CONFIG, "staticPlot": estatica},
    )


def portada():
    nodos, y = PROBLEMAS["lineal"].resolver(5)
    t = np.linspace(0, nodos[-1], 130)
    exacta = exacta_lineal(nodos)
    grafica = go.Figure()
    curva(grafica, t, exacta_lineal(t), "Solución exacta", "#cbbdff")
    curva(grafica, nodos, y, "Nodos de Euler", "#f5f7ad", trazo="dash", simbolo="circle")
    grafica.update_traces(line_width=3, marker_size=7)
    grafica.add_shape(
        type="line", x0=nodos[-1], x1=nodos[-1], y0=y[-1], y1=exacta[-1],
        line=dict(color="#f4a9f0", width=3),
    )
    grafica.add_annotation(
        x=nodos[-1], y=(y[-1] + exacta[-1]) / 2, text="Error final",
        showarrow=True, arrowhead=0, arrowcolor="#f4a9f0", ax=-49, ay=-10,
        font=dict(color="#f4c1ee", size=13),
        bgcolor="#242142",
    )
    grafica.add_annotation(
        x=0, y=1, text="y(0) = 1", showarrow=False,
        xshift=32, yshift=-18, font=dict(color="#eee6f8", size=12),
    )
    grafica.update_layout(
        template="plotly_dark",
        height=300,
        margin=dict(l=25, r=13, t=42, b=23),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="system-ui, sans-serif", color="#e7ddf8"),
        legend=dict(orientation="h", x=0, y=1.03, yanchor="bottom", font=dict(size=12)),
        xaxis=dict(range=[-0.025, 0.543], dtick=0.1, title="t", gridcolor="#443c64",
                   zeroline=False),
        yaxis=dict(range=[0.89, 1.88], dtick=0.2, title="y", gridcolor="#443c64",
                   zeroline=False),
        separators=",.",
    )
    return grafica


def avance_lineal(t, y, n):
    grafica = figura("Variable t", "Solución y(t)", altura=340)
    t_continuo = np.linspace(t[0], t[-1], 200)
    curva(grafica, t_continuo, exacta_lineal(t_continuo), "Solución exacta", TINTA)
    curva(grafica, t, y, "Malla de Euler", GRIS, trazo="dot", simbolo="circle-open")
    tramo = slice(n, n + 2)
    curva(grafica, t[tramo], y[tramo], "Paso elegido", EULER, simbolo="circle")
    grafica.add_vrect(x0=t[n], x1=t[n + 1], line_width=0, fillcolor="#ebe3ff", layer="below")
    return grafica


def region_estable(z):
    grafica = figura("Parte real de z", "Parte imaginaria de z", altura=335)
    angulo = np.linspace(0, 2 * np.pi, 241)
    grafica.add_trace(go.Scatter(
        x=-1 + np.cos(angulo), y=np.sin(angulo), mode="lines",
        line=dict(color=EULER, dash="dash", width=2), fill="toself",
        fillcolor="#ede6fc", name="|1 + z| < 1",
        hoverinfo="skip",
    ))
    grafica.add_trace(go.Scatter(
        x=[z], y=[0], mode="markers", marker=dict(color=ROJO, size=11, symbol="diamond"),
        name="z seleccionado", hovertemplate="z = %{x:.2f}",
    ))
    grafica.update_xaxes(range=[-3.2, 1], dtick=1, zeroline=True)
    grafica.update_yaxes(range=[-1.3, 1.3], scaleanchor="x", scaleratio=1, zeroline=True)
    return grafica
