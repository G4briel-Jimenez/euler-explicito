import inspect
from pathlib import Path

import numpy as np
import streamlit as st

from contenido import (
    ALGORITMO,
    COTA_GLOBAL,
    ERRORES,
    ESTABILIDAD,
    FUNDAMENTO,
    INTEGRAL,
    INTRODUCCION,
    MALLA,
    METODOLOGIA,
    OBJETIVOS,
)
from euler import PROBLEMAS, euler_explicito, exacta_lineal, refinamiento_lineal
from graficas import (
    AMBAR,
    EULER,
    TINTA,
    avance_lineal,
    curva,
    figura,
    latex_numero,
    mostrar_grafica,
    numero,
    portada,
    region_estable,
)


def inicio(pagina_teoria, primer_problema):
    with st.container(key="portada"):
        presentacion, visual = st.columns((1, 1.06), gap="large", vertical_alignment="center")
        with presentacion:
            st.html("""
                <div class="euler-portada">
                    <p class="euler-kicker">Ecuaciones diferenciales ordinarias</p>
                    <h1>Método de<br><em>Euler explícito</em></h1>
                    <p class="euler-intro">Sigue la pendiente de una ecuación diferencial
                    y observa cómo cada paso cambia la solución. Aprende la regla,
                    mide el error y comprueba cuándo la aproximación deja de ser estable.</p>
                </div>
            """)
            with st.container(key="acciones_portada", horizontal=True, gap="small"):
                st.page_link(pagina_teoria, label="Estudiar la teoría")
                st.page_link(primer_problema, label="Resolver el primer ejercicio")
        with visual:
            with st.container(key="portada_visual"):
                st.html('<h2 class="euler-visual-titulo">La aproximación en cinco pasos</h2>')
                mostrar_grafica(portada(), "nodos_portada", estatica=True)
                st.html('<p class="euler-visual-nota">Ecuación lineal · h = 0,1 · t final = 0,5</p>')

    with st.container(key="reglas_portada"):
        reglas = (
            ("Regla de avance", r"y_{n+1}=y_n+h\,f(t_n,y_n)"),
            ("Error global", r"E_N=O(h)"),
            ("Decaimiento del modo de prueba", r"|1+h\lambda|<1"),
        )
        for columna, (titulo, formula) in zip(st.columns(3), reglas):
            with columna, st.container(key="regla_" + titulo.split()[0].lower()):
                st.markdown(f"**{titulo}**")
                st.latex(formula, width="content")

    st.header("Introducción")
    st.markdown(INTRODUCCION)
    objetivos, metodologia = st.columns(2, gap="medium")
    with objetivos, st.container(key="lectura_objetivos"):
        st.subheader("Objetivos")
        st.markdown(OBJETIVOS)
    with metodologia, st.container(key="lectura_metodologia"):
        st.subheader("Metodología")
        st.markdown(METODOLOGIA)

    st.header("Material de estudio")
    st.markdown("Consulta el informe ampliado o abre el notebook con los cinco ejercicios ejecutados.")
    carpeta = Path(__file__).parent / "material"
    with st.container(horizontal=True, gap="small"):
        for texto, nombre, mime in (
            ("Descargar informe PDF", "Informe_Euler_Explicito.pdf", "application/pdf"),
            ("Descargar notebook", "Euler_Explicito.ipynb", "application/x-ipynb+json"),
            ("Descargar fuente LaTeX", "Informe_Euler_Explicito.tex", "application/x-tex"),
        ):
            st.download_button(
                texto, (carpeta / nombre).read_bytes(), file_name=nombre,
                mime=mime, on_click="ignore", icon=":material/download:",
            )


def explorar_pendiente():
    with st.container(key="experimento_pendiente"):
        st.subheader("Inspecciona un paso", anchor="inspeccionar-un-paso")
        st.markdown(r"Usa $y'=t+y$, $y(0)=1$. La franja sombrea el intervalo $[t_n,t_{n+1}]$.")
        controles, visual = st.columns((0.9, 1.6), gap="medium", vertical_alignment="center")
        with controles:
            pasos = st.slider("Pasos de la malla", 2, 12, 5, key="teoria_pasos")
            n = st.slider("Paso a inspeccionar", 0, pasos - 1, 0, key="teoria_n")
            t, y = PROBLEMAS["lineal"].resolver(pasos)
            h = 0.5 / pasos
            pendiente = t[n] + y[n]
            st.markdown(
                f"En **t = {numero(t[n])}**, la pendiente vale **{numero(pendiente)}** "
                f"y el ancho del paso es **{numero(h)}**."
            )
            st.latex(
                rf"y_{{{n+1}}} = {latex_numero(y[n])}"
                rf" + ({latex_numero(h)})({latex_numero(pendiente)})"
                rf"\approx {latex_numero(y[n+1])}",
                width="content",
            )
        with visual:
            mostrar_grafica(avance_lineal(t, y, n), "teoria_avance")


def comparar_errores():
    filas = refinamiento_lineal()
    pasos = np.array([fila["Paso h"] for fila in filas])
    local = abs(exacta_lineal(pasos) - (1 + pasos))
    globales = [fila["Error final"] for fila in filas]
    grafica = figura("Tamaño del paso h", "Error absoluto", altura=327, x_log=True, y_log=True)
    curva(grafica, pasos, local, "Primer paso desde el dato exacto", AMBAR, simbolo="square")
    curva(grafica, pasos, globales, "Todos los pasos hasta t = 0,5", EULER, simbolo="circle")
    grafica.update_xaxes(tickvals=pasos, ticktext=[numero(h) for h in pasos])
    with st.container(key="experimento_error"):
        st.subheader("Dos errores en la misma escala")
        mostrar_grafica(grafica, "teoria_errores")
        st.caption(
            "En escala logarítmica la línea del primer paso tiene pendiente cercana a 2. "
            "La del error final tiene pendiente cercana a 1."
        )


def explorar_estabilidad():
    with st.container(key="experimento_estabilidad"):
        st.subheader("Mueve el paso escalado en la región de estabilidad")
        z = st.slider(
            "Paso escalado z = hλ", -3.0, 0.75, -1.5, 0.05, key="teoria_z",
            help="El punto se mueve por el eje real del disco de estabilidad de Euler.",
        )
        factor = 1 + z
        if np.isclose(abs(factor), 1, atol=1e-12, rtol=0):
            resultado = "La magnitud se mantiene."
        elif abs(factor) < 1:
            resultado = "La magnitud disminuye."
        else:
            resultado = "La magnitud aumenta."
        st.markdown(
            f"El factor es **{numero(factor)}**. {resultado}"
            + (" El signo alterna en cada paso." if factor < 0 else "")
        )
        disco, sucesion = st.columns(2, gap="medium")
        with disco:
            mostrar_grafica(region_estable(z), "teoria_disco")
        with sucesion:
            grafica = figura("Iteración n", "Estado yₙ", altura=335)
            n = np.arange(11)
            curva(grafica, n, factor**n, "Evolución desde y₀ = 1", EULER, simbolo="diamond")
            mostrar_grafica(grafica, "teoria_amplificacion")
        st.caption("En el disco, la frontera indica magnitud constante. El exterior indica amplificación.")


def teoria():
    st.html('<p class="euler-kicker">Problemas de valor inicial</p>')
    st.title("Fundamento teórico")
    st.markdown(
        "De la ecuación y el dato inicial a una malla de aproximaciones. "
        "La deducción explica la fórmula y los experimentos muestran el efecto de cambiar el paso."
    )
    st.html("""
        <nav class="euler-anclas" aria-label="Contenido de teoría">
            <a href="#malla">Malla</a><a href="#deduccion">Deducciones</a>
            <a href="#error">Error y orden</a><a href="#estabilidad">Estabilidad</a>
        </nav>
    """)

    st.header("El problema de valor inicial y su malla", anchor="malla")
    st.markdown(MALLA)
    with st.container(key="lectura_notacion"):
        st.markdown(
            r"**Un ejemplo de malla.** En $[0,0{,}5]$ con $N=5$, se obtiene $h=0{,}1$ "
            r"y se guardan los seis tiempos $0$, $0{,}1$, $0{,}2$, $0{,}3$, $0{,}4$ y $0{,}5$."
        )
    st.header("Dos caminos hacia la fórmula", anchor="deduccion")
    taylor, integral = st.columns((1.18, 1), gap="medium")
    with taylor, st.container(key="lectura_taylor"):
        st.subheader("Expansión de Taylor")
        st.markdown(FUNDAMENTO)
    with integral, st.container(key="lectura_integral"):
        st.subheader("Integral de la pendiente")
        st.markdown(INTEGRAL)
    explorar_pendiente()

    st.header("Error local, error global y orden", anchor="error")
    st.markdown(ERRORES)
    st.subheader("Por qué el error global es de primer orden")
    st.markdown(COTA_GLOBAL)
    comparar_errores()

    st.header("Estabilidad absoluta", anchor="estabilidad")
    st.markdown(ESTABILIDAD)
    explorar_estabilidad()


def implementacion():
    st.html('<p class="euler-kicker">Del modelo al programa</p>')
    st.title("Implementación en Python")
    explicacion, codigo = st.columns((0.9, 1.1), gap="medium")
    with explicacion, st.container(key="lectura_algoritmo"):
        st.subheader("Entradas, iteración y salida")
        st.markdown(ALGORITMO)
    with codigo:
        st.subheader("Función usada en la app")
        st.code("import numpy as np\n\n" + inspect.getsource(euler_explicito), language="python")
    st.header("Cómo se verifica el resultado")
    st.markdown(
        r"Primero se compara el paso inicial calculado a mano con el que devuelve Python. "
        r"Después se comprueba que el último tiempo sea $t_f$ y se evalúa el error "
        r"$|y(t_n)-y_n|$. Para los sistemas se comparan las componentes por separado, "
        r"porque posición y velocidad tienen unidades distintas."
    )
    st.code(
        "t, y = euler_explicito(lambda t, y: t + y, 0.0, 0.5, 1.0, 5)\n"
        "exacta = 2 * np.exp(t) - t - 1\n"
        "errores = np.abs(exacta - y)\n"
        'print(f"Euler: {y[-1]:.6f}, error: {errores[-1]:.6f}")',
        language="python",
    )
