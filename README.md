# Método de Euler explícito

[Abrir la app en Streamlit Community Cloud](https://euler-explicito-g4briel.streamlit.app/)

App en español para Métodos Numéricos II. Incluye introducción, objetivos, teoría
con experimentos interactivos, implementación en Python, cinco ejercicios,
discusión, conclusiones y referencias. La sección **Material de estudio**
ofrece las tres descargas del proyecto.

- [Informe ampliado en PDF](material/Informe_Euler_Explicito.pdf).
- [Fuente LaTeX para MiKTeX](material/Informe_Euler_Explicito.tex).
- [Notebook ejecutado con los cinco ejercicios](material/Euler_Explicito.ipynb).

## Ejecutar en Windows

Haz doble clic en **Abrir app Euler.cmd**. La app se abre en el navegador.
Deja abierta la ventana de comandos mientras la uses.

Si prefieres iniciarla desde PowerShell, abre la terminal en esta carpeta con
Python 3.12 y ejecuta lo siguiente.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
~~~

## Publicar en Streamlit Community Cloud

Esta carpeta es la raíz del repositorio. En Streamlit Community Cloud, el
archivo de entrada es **app.py**, la rama es **main** y el entorno usa
**Python 3.12**.
