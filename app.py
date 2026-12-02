from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

from contenido import (
    CONCLUSIONES,
    DISCUSION,
    LECTURAS,
    REFERENCIAS,
)
from euler import (
    PROBLEMAS,
    energia_oscilador,
    factor_decaimiento,
    interpretar_factor,
    refinamiento_lineal,
)
from estudio import implementacion, inicio, teoria
from graficas import AMBAR, EULER, ROJO, TINTA, curva, figura, latex_numero, mostrar_grafica, numero


def tabla(datos):
    df = pd.DataFrame(datos)
    formato = {
        columna: st.column_config.NumberColumn(format="%.7g")
        for columna in df.select_dtypes(include="floating")
    }
    st.dataframe(df, hide_index=True, width="stretch", column_config=formato)


def graficas_solucion(clave, modelo, t, calculado):
    t_continuo = np.linspace(t[0], t[-1], 300)
    exacto = modelo.exacta(t_continuo).reshape(-1, len(modelo.simbolos))
    if clave == "poblacion":
        st.caption("La línea punteada indica la capacidad de carga de 1000 individuos.")
    for i, magnitud in enumerate(modelo.magnitudes):
        grafica = figura(modelo.eje_t, magnitud)
        curva(grafica, t_continuo, exacto[:, i], "Solución exacta", TINTA)
        curva(grafica, t, calculado[:, i], "Euler explícito", EULER,
              trazo="dash", simbolo="circle")
        if clave == "poblacion":
            curva(grafica, [t[0], t[-1]], [1000, 1000], "Capacidad de carga", AMBAR,
                  trazo="dot")
        mostrar_grafica(grafica, f"{clave}_solucion_{i}")


def convergencia():
    st.subheader("Qué cambia al dividir el paso por dos")
    filas = refinamiento_lineal()
    pasos = np.array([fila["Paso h"] for fila in filas])
    errores = [fila["Error final"] for fila in filas]
    grafica = figura("Tamaño de paso h", "Error absoluto en t = 0,5", x_log=True, y_log=True)
    curva(grafica, pasos, errores, "Error medido", EULER, simbolo="circle")
    curva(grafica, pasos, pasos * errores[0] / pasos[0], "Referencia proporcional a h", TINTA,
          trazo="dash")
    grafica.update_xaxes(tickvals=pasos, ticktext=[numero(paso) for paso in pasos])
    grafica.update_yaxes(tickvals=[0.01, 0.02, 0.04, 0.08],
                        ticktext=["0,01", "0,02", "0,04", "0,08"])
    mostrar_grafica(grafica, "refinamiento_lineal")
    tabla([
        {**fila, "Orden observado": numero(fila["Orden observado"])
         if fila["Orden observado"] is not None else "—"}
        for fila in filas
    ])
    st.caption(
        "El orden observado compara dos mallas consecutivas. En la primera fila aún "
        "falta una malla previa. Las dos curvas tienen pendientes similares en escala logarítmica."
    )


def error_en_nodos(clave, modelo, t, calculado, exacto):
    error = abs(calculado[:, 0] - exacto[:, 0])
    mayor = int(np.argmax(error))
    st.subheader("Error a lo largo del intervalo")
    st.markdown(
        f"En la malla seleccionada, el mayor error en un nodo es **{numero(error[mayor])}** "
        f"y se alcanza en **t = {numero(t[mayor])}**."
    )
    unidad_error = "°C" if clave == "enfriamiento" else "individuos"
    grafica = figura(modelo.eje_t, f"Error absoluto ({unidad_error})")
    curva(grafica, t, error, "Error por nodo", EULER, simbolo="circle")
    mostrar_grafica(grafica, f"{clave}_error")


def energia(t, calculado, exacto, h):
    st.subheader("Energía mecánica")
    energia_euler = energia_oscilador(calculado)
    grafica = figura("Tiempo (s)", "Energía (J)")
    curva(grafica, [t[0], t[-1]], [2, 2], "Energía exacta", TINTA)
    curva(grafica, t, energia_euler, "Energía con Euler", EULER, trazo="dash")
    st.markdown(
        f"Con la malla seleccionada, cada paso multiplica la energía por "
        f"**{numero(1 + 4 * h**2)}**. Al final se obtienen **{numero(energia_euler[-1])} J**."
    )
    evolucion, fase = st.columns(2)
    with evolucion:
        mostrar_grafica(grafica, "energia_oscilador")
    with fase:
        retrato = figura("Posición (m)", "Velocidad (m/s)")
        referencia = PROBLEMAS["oscilador"].exacta(np.linspace(t[0], t[-1], 300))
        curva(retrato, referencia[:, 0], referencia[:, 1], "Trayectoria exacta", TINTA)
        curva(retrato, calculado[:, 0], calculado[:, 1], "Trayectoria de Euler", EULER,
              trazo="dash", simbolo="circle")
        retrato.update_layout(hovermode="closest")
        mostrar_grafica(retrato, "fase_oscilador")
    st.caption("En el plano posición–velocidad, Euler traza una espiral hacia afuera y el modelo exacto recorre una elipse.")
    magnitudes = [
        ("Posición (m)", calculado[-1, 0], exacto[-1, 0]),
        ("Velocidad (m/s)", calculado[-1, 1], exacto[-1, 1]),
        ("Energía (J)", energia_euler[-1], 2.0),
    ]
    tabla([
        {"Magnitud final": nombre, "Euler": y, "Exacta": ref, "Error absoluto": abs(y - ref)}
        for nombre, y, ref in magnitudes
    ])


def estabilidad(modelo, h):
    st.subheader("Comportamiento del paso elegido")
    factor = factor_decaimiento(h)
    estado = interpretar_factor(factor)
    texto = f"Con h = {numero(h)}, el factor de Euler es {numero(factor)}. {estado}."
    if abs(factor) > 1 and not np.isclose(abs(factor), 1, atol=1e-12, rtol=0):
        st.warning(texto)
    else:
        st.info(texto)
    st.subheader("Comparación de los tres pasos del informe")
    signos = figura("Variable t", "Valor con signo y")
    magnitudes = figura("Variable t", "|y| (escala logarítmica)", y_log=True)
    t_continuo = np.linspace(0, 1, 300)
    exacta_continua = modelo.exacta(t_continuo)
    for grafica in (signos, magnitudes):
        curva(grafica, t_continuo, exacta_continua, "Solución exacta", TINTA)
    final_exacto = modelo.exacta(1.0)
    filas = []
    for pasos, color, simbolo in ((20, EULER, "circle"), (10, AMBAR, "square"),
                                 (5, ROJO, "triangle-up")):
        h_caso = 1 / pasos
        factor_caso = factor_decaimiento(h_caso)
        t, y = modelo.resolver(pasos)
        etiqueta = f"h = {numero(h_caso)}"
        curva(signos, t, y, etiqueta, color, trazo="dash", simbolo=simbolo)
        curva(magnitudes, t, abs(y), etiqueta, color, trazo="dash", simbolo=simbolo)
        filas.append({
            "Paso h": h_caso, "Factor": factor_caso, "Euler en t = 1": y[-1],
            "Error final": abs(y[-1] - final_exacto),
            "Comportamiento": interpretar_factor(factor_caso),
        })
    magnitudes.update_layout(margin=dict(l=12, r=20, t=64, b=8))
    signos.update_layout(margin=dict(l=12, r=20, t=64, b=8))
    signos_col, magnitudes_col = st.columns(2)
    with signos_col:
        mostrar_grafica(signos, "signos_decaimiento")
    with magnitudes_col:
        mostrar_grafica(magnitudes, "magnitudes_decaimiento")
    tabla(filas)
    st.caption(
        "El eje logarítmico permite comparar magnitudes muy distintas. "
        "La gráfica de valores con signo muestra cuándo y toma valores negativos."
    )


def iteraciones(clave, modelo, t, y, calculado, exacto, h):
    st.subheader("Sustitución en un paso")
    n = st.slider("Iteración n", 0, len(t) - 2, value=0, key=f"{clave}_iteracion")
    st.caption(
        f"Se evalúa la pendiente en t = {numero(t[n])} y se avanza hasta "
        f"t = {numero(t[n + 1])}. Las expresiones muestran valores redondeados."
    )
    pendientes = np.array([modelo.f(t_i, y_i) for t_i, y_i in zip(t, y)]).reshape(calculado.shape)
    lineas = []
    for i, simbolo in enumerate(modelo.simbolos):
        actual = latex_numero(calculado[n, i])
        pendiente = latex_numero(pendientes[n, i])
        siguiente = latex_numero(calculado[n + 1, i])
        lineas.append(
            rf"{simbolo}_{{{n + 1}}} &= {actual}+\left({latex_numero(h)}\right)"
            rf"\left({pendiente}\right)\approx {siguiente}"
        )
    st.latex(r"\begin{aligned}" + r" \\ ".join(lineas) + r"\end{aligned}")
    st.subheader("Tabla de nodos")
    datos = {"n": np.arange(t.size), "tₙ": t}
    for i, simbolo in enumerate(modelo.simbolos):
        datos.update({
            f"{simbolo}ₙ Euler": calculado[:, i],
            f"Pendiente de {simbolo}": pendientes[:, i],
            f"{simbolo} exacta": exacto[:, i],
            f"Error en {simbolo}": abs(calculado[:, i] - exacto[:, i]),
        })
    tabla(datos)
    st.caption("El nodo n = 0 es el dato inicial. En cada fila se compara el mismo tiempo.")


def restaurar_malla(clave, pasos):
    st.session_state[f"{clave}_pasos"] = pasos


def ejercicio(clave):
    modelo = PROBLEMAS[clave]
    lectura = LECTURAS[clave]
    orden = list(PROBLEMAS).index(clave) + 1

    with st.container(key="ficha_problema"):
        st.html(f'<p class="euler-kicker">Problema {orden:02d} / {lectura.tema}</p>')
        st.title(modelo.titulo)
        st.markdown(lectura.enunciado)
    with st.container(key="ecuacion", horizontal=True, horizontal_alignment="center"):
        for expresion in lectura.ecuacion:
            st.latex(expresion, width="content")
    st.html("""
        <nav class="euler-anclas" aria-label="Contenido del ejercicio">
            <a href="#desarrollo">Desarrollo del ejercicio</a>
            <a href="#simulacion">Simulación y resultados</a>
        </nav>
    """)
    st.header("Desarrollo del ejercicio", anchor="desarrollo")
    desarrollo, calculo_manual = st.columns((0.91, 1.09), gap="medium")
    with desarrollo, st.container(key="lectura_modelo"):
        st.subheader("Modelo y solución exacta")
        st.markdown(lectura.modelo)
    with calculo_manual, st.container(key="lectura_pasos"):
        st.subheader("Resolución paso a paso")
        st.markdown(lectura.pasos)

    st.header("Simulación y resultados", anchor="simulacion")
    clave_pasos = f"{clave}_pasos"
    if clave_pasos not in st.session_state:
        st.session_state[clave_pasos] = modelo.pasos
    with st.container(key="controles_simulacion"):
        ajuste, base = st.columns((1.6, 1), vertical_alignment="center", gap="medium")
        with ajuste:
            pasos = st.slider(
                "Número de pasos N", min_value=2, max_value=120, key=clave_pasos,
                help="El intervalo se conserva. Al aumentar N, disminuye el tamaño de paso h.",
            )
        with base:
            st.button("Restablecer la malla del informe", on_click=restaurar_malla,
                      args=(clave, modelo.pasos))
    t, y = modelo.resolver(pasos)
    h = modelo.tf / pasos
    calculado = y.reshape(-1, len(modelo.simbolos))
    exacto = modelo.exacta(t).reshape(calculado.shape)
    medida = f"{numero(h)} {modelo.unidad_paso}".rstrip()
    medidas = st.columns(4)
    medidas[0].metric("Tamaño de paso h", medida)
    if clave == "oscilador":
        medidas[1].metric("Posición final de Euler", f"{numero(calculado[-1, 0])} m")
        medidas[2].metric("Velocidad final de Euler", f"{numero(calculado[-1, 1])} m/s")
        medidas[3].metric("Energía final de Euler", f"{numero(energia_oscilador(calculado)[-1])} J")
    else:
        medidas[1].metric("Euler en el punto final", numero(calculado[-1, 0]))
        medidas[2].metric("Valor exacto final", numero(exacto[-1, 0]))
        medidas[3].metric("Error absoluto final", numero(abs(calculado[-1, 0] - exacto[-1, 0])))

    tab_solucion, tab_analisis, tab_pasos = st.tabs(
        ["Solución", "Error y análisis", "Tabla e iteraciones"]
    )
    with tab_solucion:
        graficas_solucion(clave, modelo, t, calculado)
    with tab_analisis:
        st.markdown(lectura.interpretacion)
        if clave == "lineal":
            convergencia()
        elif clave == "oscilador":
            energia(t, calculado, exacto, h)
        elif clave == "estabilidad":
            estabilidad(modelo, h)
        else:
            error_en_nodos(clave, modelo, t, calculado, exacto)
    with tab_pasos:
        iteraciones(clave, modelo, t, y, calculado, exacto, h)


def cierre():
    st.html('<p class="euler-kicker">Resultados del informe</p>')
    st.title("Discusión y conclusiones")
    discusion, conclusiones = st.columns(2, gap="medium")
    with discusion, st.container(key="lectura_discusion"):
        st.subheader("Discusión")
        st.markdown(DISCUSION)
    with conclusiones, st.container(key="lectura_conclusiones"):
        st.subheader("Conclusiones")
        st.markdown(CONCLUSIONES)
    st.divider()
    st.header("Referencias bibliográficas")
    st.markdown(REFERENCIAS)


def pagina_problema(clave):
    def mostrar():
        ejercicio(clave)

    return st.Page(mostrar, title=PROBLEMAS[clave].titulo, url_path=clave)


def ejecutar():
    st.set_page_config(page_title="Euler explícito | Métodos Numéricos II", layout="wide")
    st.html(Path(__file__).with_name("estilos.css"))

    pagina_teoria = st.Page(teoria, title="Fundamento teórico", url_path="teoria")
    pagina_codigo = st.Page(implementacion, title="Implementación en Python", url_path="implementacion")
    paginas_problemas = {clave: pagina_problema(clave) for clave in PROBLEMAS}
    pagina_cierre = st.Page(cierre, title="Discusión y referencias", url_path="discusion")

    def mostrar_inicio():
        inicio(pagina_teoria, paginas_problemas["lineal"])

    pagina_inicio = st.Page(mostrar_inicio, title="Inicio", default=True)
    pagina_actual = st.navigation(
        [pagina_inicio, pagina_teoria, pagina_codigo, *paginas_problemas.values(), pagina_cierre],
        position="hidden",
    )

    def enlaces_del_indice():
        st.html('<p class="euler-grupo">Estudio</p>')
        st.page_link(pagina_inicio, icon=":material/home:", width="stretch")
        st.page_link(pagina_teoria, icon=":material/menu_book:", width="stretch")
        st.page_link(pagina_codigo, icon=":material/code:", width="stretch")
        st.html('<p class="euler-grupo">Problemas</p>')
        for orden, pagina in enumerate(paginas_problemas.values(), 1):
            st.page_link(pagina, label=f"{orden:02d} · {pagina.title}", width="stretch")
        st.html('<p class="euler-grupo">Síntesis</p>')
        st.page_link(pagina_cierre, icon=":material/summarize:", width="stretch")

    with st.sidebar:
        st.html("""
            <div class="euler-marca">
                <span class="euler-marca-curso">Métodos Numéricos II</span>
                <span class="euler-marca-nombre">Euler explícito</span>
            </div>
        """)
        with st.container(key="navegacion_app"):
            enlaces_del_indice()

    with st.container(key="indice_compacto"):
        with st.popover("Índice y ejercicios", icon=":material/menu_book:"):
            with st.container(key="navegacion_compacta"):
                enlaces_del_indice()

    pagina_actual.run()


if __name__ == "__main__":
    ejecutar()
