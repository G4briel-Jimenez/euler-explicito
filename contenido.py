from dataclasses import dataclass


@dataclass(frozen=True)
class Lectura:
    tema: str
    enunciado: str
    ecuacion: tuple[str, ...]
    modelo: str
    pasos: str
    interpretacion: str


LECTURAS = {
    "lineal": Lectura(
        "Convergencia",
        "Estima cuánto vale $y(0{,}5)$ si la pendiente está dada por $t+y$ y la "
        "solución parte de 1. Empieza con cinco pasos y analiza cuánto mejora al refinar.",
        (r"y'=t+y", r"y(0)=1", r"0\le t\le 0{,}5"),
        r"""
Despejamos $y'-y=t$. Una solución particular es $-t-1$ y la parte homogénea
es $Ce^t$. La condición $y(0)=1$ da $C=2$, por lo que

$$y(t)=2e^t-t-1.$$

Puedes verificarla derivando. Se obtiene $y'=2e^t-1$, que coincide con $t+y(t)$.
En la malla uniforme, el cambio $w_n=y_n+t_n+1$ reduce la recurrencia a
$w_{n+1}=(1+h)w_n$. Como $w_0=2$, también podemos verificar los resultados con
$y_n=2(1+h)^n-t_n-1$.
""",
        r"""
Con $N=5$, el tamaño de paso es $h=0{,}5/5=0{,}1$. En cada nodo sumamos el
$t$ y el $y$ actuales para calcular la pendiente. Las tres primeras son
$0+1=1$, $0{,}1+1{,}1=1{,}2$ y $0{,}2+1{,}22=1{,}42$.

$$
\begin{aligned}
y_1&=1+0{,}1(1)=1{,}1,\\
y_2&=1{,}1+0{,}1(1{,}2)=1{,}22,\\
y_3&=1{,}22+0{,}1(1{,}42)=1{,}362.
\end{aligned}
$$

Completando los cinco pasos, $y_5=1{,}721020$ y $y(0{,}5)\approx1{,}797443$.
La diferencia absoluta es $0{,}076423$.
""",
        r"""
La solución exacta es creciente y convexa porque $y''(t)=2e^t>0$. Desde un punto
exacto, el segmento tangente queda por debajo de la curva. Además, $f(t,y)=t+y$
crece con $y$, por lo que una aproximación baja también produce una pendiente
menor. Esto explica por qué Euler subestima la solución con estos datos.
""",
    ),
    "enfriamiento": Lectura(
        "Transferencia de calor",
        "Un objeto está inicialmente a $85\\,^{\\circ}\\mathrm{C}$ en un ambiente "
        "constante a $22\\,^{\\circ}\\mathrm{C}$. Estima su temperatura tras 10 "
        "minutos con pasos de un minuto.",
        (r"T'=-0{,}12(T-22)", r"T(0)=85", r"0\le t\le 10"),
        r"""
La ley de enfriamiento de Newton hace que el ritmo de cambio sea proporcional a
la diferencia con el ambiente. La constante $0{,}12$ se mide en $\mathrm{min}^{-1}$.
Con $u=T-22$ se obtiene $u'=-0{,}12u$ y $u(0)=63$. Por separación de variables,

$$T(t)=22+63e^{-0{,}12t}.$$

El exceso de temperatura disminuye mientras la temperatura del ambiente
permanece constante.
""",
        r"""
Con $h=1$ min, la pendiente inicial vale
$-0{,}12(85-22)=-7{,}56\,^{\circ}\mathrm{C}/\mathrm{min}$.

$$
\begin{aligned}
T_1&=85+1(-7{,}56)=77{,}44,\\
T_2&=77{,}44+1[-0{,}12(77{,}44-22)]=70{,}7872.
\end{aligned}
$$

La recurrencia equivale a $T_{n+1}-22=(1-0{,}12h)(T_n-22)$. Para $h=1$,
el factor es $0{,}88$ y $T_{10}=22+63(0{,}88)^{10}\approx39{,}5456\,^{\circ}\mathrm C$.
La solución exacta da $40{,}9752\,^{\circ}\mathrm C$, con un error de
$1{,}4297\,^{\circ}\mathrm C$.
""",
        r"""
En un paso de un minuto, el modelo exacto multiplica el exceso de temperatura
por $e^{-0{,}12}\approx0{,}88692$. Euler lo multiplica por $0{,}88$, de modo que
reduce más rápido el exceso y predice una temperatura final menor. El error se
compara en grados Celsius.
""",
    ),
    "poblacion": Lectura(
        "Dinámica de poblaciones",
        "Una población comienza con 100 individuos. Su tasa de crecimiento es "
        "$0{,}45$ por día y su capacidad de carga es de 1000 individuos. "
        "Estima la población al décimo día con pasos de medio día.",
        (r"P'=0{,}45P(1-P/1000)", r"P(0)=100", r"0\le t\le 10"),
        r"""
El factor $1-P/1000$ reduce el crecimiento a medida que $P$ se acerca a 1000.
La ecuación es no lineal porque contiene un término proporcional a $P^2$.
Para separar variables, usamos
$1/[P(1-P/1000)]=1/P+1/(1000-P)$. Al integrar aparecen
$\ln P-\ln(1000-P)$ y la constante sale de $P(0)=100$.

$$
\begin{gathered}
\ln\!\left(\frac{P}{1000-P}\right)=0{,}45t-\ln9,\\
P(t)=\frac{1000}{1+9e^{-0{,}45t}}.
\end{gathered}
$$

El modelo continuo permite calcular aproximaciones con decimales y compararlas
antes de redondear el número de individuos.
""",
        r"""
Con $h=0{,}5$ días, la pendiente inicial es
$0{,}45(100)(1-100/1000)=40{,}5$ individuos por día.

$$
\begin{aligned}
P_1&=100+0{,}5(40{,}5)=120{,}25,\\
f(t_1,P_1)&=0{,}45(120{,}25)(1-120{,}25/1000)\\
          &\approx47{,}605472,\\
P_2&=120{,}25+0{,}5 f(t_1,P_1)\approx144{,}0527.
\end{aligned}
$$

En 20 pasos se obtiene $P_{20}\approx909{,}8422$ frente a $909{,}1066$ de la
solución analítica. El error final es de aproximadamente $0{,}7355$ individuos.
""",
        r"""
La pendiente aumenta hasta que $P$ alcanza la mitad de la capacidad de carga
y luego disminuye. Con el paso de referencia, el error al día 5 es de
aproximadamente $28{,}8522$ individuos y al día 10 es menor que uno. Para juzgar
la precisión de la trayectoria conviene observar también los nodos intermedios.
""",
    ),
    "oscilador": Lectura(
        "Sistemas de ecuaciones",
        "Una masa de 1 kg unida a un resorte de 4 N/m parte a 1 m del equilibrio, "
        "con velocidad inicial cero y sin amortiguamiento. Estima su posición "
        "y velocidad a los 4 segundos usando inicialmente $h=0{,}1$ s.",
        (r"x''=-4x", r"x(0)=1", r"v(0)=0", r"0\le t\le4"),
        r"""
La fuerza del resorte es $-4x$ y, para una masa de 1 kg, la aceleración es
$-4x$. Con $v=x'$ se obtiene un sistema de primer orden.

$$
\begin{aligned}
x'&=v, & x(t)&=\cos(2t),\\
v'&=-4x, & v(t)&=-2\sin(2t).
\end{aligned}
$$

La energía mecánica es $E=\tfrac12 v^2+2x^2$. Es constante e igual a 2 J
en la solución exacta.
""",
        r"""
Euler evalúa **ambas** pendientes en el estado anterior. Las actualizaciones
son $x_{n+1}=x_n+hv_n$ y $v_{n+1}=v_n-4hx_n$.

$$
\begin{aligned}
x_1&=1+0{,}1(0)=1, & v_1&=0-0{,}4(1)=-0{,}4,\\
x_2&=1+0{,}1(-0{,}4)=0{,}96, & v_2&=-0{,}4-0{,}4(1)=-0{,}8.
\end{aligned}
$$

Con los 40 pasos del informe, Euler aproxima $x(4)\approx-0{,}091652$ m y
$v(4)\approx-4{,}378411$ m/s. Los valores exactos son $-0{,}145500$ m
y $-1{,}978716$ m/s.
""",
        r"""
Al sustituir las actualizaciones en $E_{n+1}$, los términos cruzados se cancelan.

$$\tfrac12(v_n-4hx_n)^2+2(x_n+hv_n)^2=(1+4h^2)E_n.$$

El factor es $1{,}04$ para $h=0{,}1$ s. Después de 40 pasos, Euler da
$2(1{,}04)^{40}\approx9{,}602041$ J. Ese aumento artificial de energía se refleja
en la amplitud de la posición y la velocidad.
""",
    ),
    "estabilidad": Lectura(
        "Estabilidad numérica",
        "Una magnitud comienza en 1 y satisface una ecuación de decaimiento rápido. "
        "Compara los pasos $0{,}05$, $0{,}10$ y $0{,}20$ sobre el mismo intervalo.",
        (r"y'=-15y", r"y(0)=1", r"0\le t\le1"),
        r"""
Separando variables, $y(t)=e^{-15t}$. La solución exacta es positiva y decreciente.
Cada paso de Euler multiplica el valor anterior por un mismo número.

$$y_{n+1}=(1-15h)y_n,\qquad y_n=(1-15h)^n.$$

Para que decrezca la magnitud se necesita $|1-15h|<1$, equivalente a
$0<h<2/15\approx0{,}13333$.
""",
        r"""
Como $y_0=1$, el primer valor coincide con el factor. El segundo es su cuadrado.

$$
\begin{aligned}
h=0{,}05&:\quad y_1=0{,}25,\qquad y_2=0{,}0625,\\
h=0{,}10&:\quad y_1=-0{,}50,\qquad y_2=0{,}25,\\
h=0{,}20&:\quad y_1=-2,\qquad y_2=4.
\end{aligned}
$$

Con $h=0{,}20$ se necesitan cinco pasos para llegar a $t=1$. Euler da $-32$
y la solución exacta es aproximadamente $3{,}0590\times10^{-7}$.
""",
        r"""
El signo del factor determina si los valores alternan. Su magnitud determina
si esas oscilaciones disminuyen, se mantienen o crecen. Con $h=0{,}10$ hay
decaimiento numérico en magnitud aunque el modelo predice valores positivos.
Con $h=0{,}20$ hay crecimiento artificial porque el factor es $-2$.
Para que los valores de Euler se mantengan positivos y decrecientes se requiere
$0<h<1/15$. Si $h=1/15$, Euler llega a cero en un solo paso.
""",
    ),
}

INTRODUCCION = """
Una ecuación diferencial ordinaria (EDO) expresa una ley de cambio. Por
ejemplo, la temperatura de un objeto cambia según la diferencia con el
ambiente, y la aceleración de una masa unida a un resorte depende de su
posición. Conocer el estado inicial permite plantear cómo evoluciona el sistema.

Euler explícito construye aproximaciones en una malla de puntos. En cada
uno calcula la pendiente que indica la ecuación y la usa para avanzar al
siguiente. El informe estudia ese procedimiento con paso uniforme y usa
soluciones analíticas en los cinco problemas para medir la aproximación en
condiciones controladas.
"""

OBJETIVOS = """
**Objetivo general**

Aplicar Euler explícito a ecuaciones y sistemas de primer orden y evaluar el efecto
del paso en el error y la estabilidad.

- Deducir la actualización a partir de Taylor.
- Implementar una misma función para estados escalares y vectoriales.
- Comparar cinco aproximaciones con soluciones analíticas.
- Medir el orden de convergencia y estudiar la estabilidad y la energía.
"""

METODOLOGIA = r"""
1. Revisar la formulación y el comportamiento del error en los materiales
   de la Universidad de Columbia Británica y del MIT.
2. Plantear la ecuación, su condición inicial y el intervalo en cada caso.
3. Dividir el intervalo en $N$ pasos uniformes y calcular las primeras iteraciones a mano.
4. Ejecutar el algoritmo de Python en el notebook y evaluar la solución exacta
   en los mismos nodos. Registrar el error absoluto, con las unidades del modelo.
5. Refinar la malla del caso lineal, medir la energía del oscilador y estudiar el
   factor de amplificación en el decaimiento.
"""

MALLA = r"""
Un problema de valor inicial indica cómo cambia una variable y desde dónde parte.
La condición inicial suministra el primer estado. La función $f$ determina
qué pendiente corresponde a cada tiempo y estado.

$$
y'=f(t,y),\quad y(t_0)=y_0,\qquad
h=\frac{t_f-t_0}{N},\quad t_n=t_0+nh.
$$

En $N$ pasos hay $N+1$ nodos, desde $t_0$ hasta $t_N=t_f$. Escribimos $y_n$ para
la aproximación y $y(t_n)$ para el valor exacto en ese mismo tiempo.
"""

FUNDAMENTO = r"""
Si $y$ es dos veces diferenciable con segunda derivada continua, Taylor da

$$
\begin{aligned}
y(t_n+h)&=y(t_n)+h f(t_n,y(t_n))+\frac{h^2}{2}y''(\xi_n),\\
&\quad t_n<\xi_n<t_n+h.
\end{aligned}
$$

Omitimos el término que contiene $h^2$ y usamos el estado disponible $y_n$.
El avance queda dado por

$$
\boxed{\begin{aligned}
t_{n+1}&=t_n+h,\\
y_{n+1}&=y_n+h f(t_n,y_n).
\end{aligned}}
$$

El cálculo es explícito porque los valores del lado derecho ya se conocen.
Geométricamente, la aproximación sigue la recta que pasa por $(t_n,y_n)$
con pendiente $f(t_n,y_n)$. En un sistema, cada componente usa pendientes
evaluadas en el mismo estado anterior $\mathbf y_n$.
"""

INTEGRAL = r"""
En un paso, el cambio exacto es la integral de la pendiente.

$$
y(t_{n+1})-y(t_n)=\int_{t_n}^{t_{n+1}} f(s,y(s))\,ds.
$$

Euler aproxima el área por un rectángulo de base $h$ y altura
$f(t_n,y(t_n))$, tomada en el extremo izquierdo. Al reemplazar el estado
exacto por el disponible, el esquema define $y_{n+1}=y_n+h f(t_n,y_n)$.
"""

ERRORES = r"""
**Error local de un paso.** Imagina que comienzas la iteración en el valor
exacto $y(t_n)$. La diferencia entre la solución exacta siguiente y el paso
de Euler desde ese valor es

$$
y(t_{n+1})-\bigl[y(t_n)+h f(t_n,y(t_n))\bigr]
=\frac{h^2}{2}y''(\xi_n)=O(h^2).
$$

**Error global.** Después de varios pasos, se compara el valor calculado
$y_n$ con el exacto $y(t_n)$. En un intervalo fijo, si $f$ es Lipschitz
respecto de $y$ y la segunda derivada de la solución es acotada,
el error global $E_n=|y(t_n)-y_n|$ es $O(h)$.

Euler es de **primer orden**. En el régimen de convergencia, dividir el
paso por dos suele reducir aproximadamente a la mitad el error final.
El primer ejercicio comprueba esta tendencia midiendo
$p_{\mathrm{obs}}=\log_2(E_h/E_{h/2})$.

El error local anterior mide la diferencia en el estado, en las mismas
unidades que $y$. Si se divide por $h$, el defecto de la ecuación discreta
tiene orden $O(h)$. Estas dos convenciones explican por qué algunos textos
expresan el error de truncamiento con un exponente distinto.
"""

COTA_GLOBAL = r"""
Si $|f(t,a)-f(t,b)|\le L|a-b|$ y $\max|y''|\le 2C$, al restar el paso numérico
del desarrollo de Taylor y aplicar la desigualdad triangular se obtiene

$$ E_{n+1}\le (1+hL)E_n+Ch^2,\qquad E_0=0.$$

Para $L>0$, la suma geométrica da
$E_n\le (C/L)h[(1+hL)^n-1]\le (C/L)h[e^{L(t_f-t_0)}-1]$.
El factor que multiplica a $h$ es constante en un intervalo fijo.
Si $L=0$, la suma da directamente $E_n\le C(t_f-t_0)h$.
"""

ESTABILIDAD = r"""
Para la ecuación de prueba $y'=\lambda y$ la solución exacta es
$y(t)=y_0 e^{\lambda(t-t_0)}$. Si $\lambda<0$ es real, su magnitud decae.
Euler actualiza $y_{n+1}=y_n+h\lambda y_n$ y por repetición
$y_n=(1+h\lambda)^n y_0$. Una perturbación inicial se multiplica por el mismo
factor en cada paso.

- Si $|1+h\lambda|<1$, las perturbaciones decaen con los pasos.
- Si $|1+h\lambda|=1$, su magnitud se mantiene. Para un factor de $-1$,
  el signo alterna.
- Si $|1+h\lambda|>1$, las perturbaciones crecen.

Para $\lambda<0$ real, $-1<1+h\lambda<1$ equivale a
$-2<h\lambda<0$ y de allí sale $0<h<2/|\lambda|$. Si $\lambda$ es
complejo, la condición $|1+z|<1$, con $z=h\lambda$, define un disco de radio
1 centrado en $-1$.

La estabilidad describe la amplificación entre pasos.
La precisión se mide comparando con una referencia, y ciertas propiedades
físicas como la conservación de energía requieren comprobaciones propias.
"""

ALGORITMO = r"""
1. Recibir $f$, los extremos $t_0$ y $t_f$, el estado inicial $y_0$
   y el número de pasos $N$.
2. Construir la malla con $h=(t_f-t_0)/N$ y reservar los $N+1$ estados.
   Guardar $y_0$ en la primera posición.
3. Para $n=0,\ldots,N-1$, evaluar la pendiente $f(t_n,y_n)$ y guardar
   $y_{n+1}=y_n+h f(t_n,y_n)$.
4. Devolver los tiempos y las aproximaciones. Para medir el error, evaluar
   la solución exacta en la misma malla y comparar fila por fila.

La función evalúa $f$ una sola vez por paso. Para un sistema de dos variables,
como el oscilador, el estado contiene posición y velocidad, y la función
devuelve las dos pendientes juntas. Ambas se obtienen del mismo estado anterior.
"""

DISCUSION = r"""
Euler avanza con una sola evaluación de $f$ por paso. Su fórmula permite
revisar cada iteración a mano y ver de dónde viene el error. En el caso
lineal, duplicar el número de pasos reduce el error aproximadamente a la
mitad. Cuando se busca precisión alta, el costo aumenta al refinar la malla.

El error se interpreta en la unidad del problema. En el enfriamiento se mide
en grados Celsius y en el crecimiento logístico se mide en individuos.
Conviene mirar el error en todo el intervalo, pues el error final puede ser
pequeño aunque haya diferencias apreciables en nodos intermedios.

En el oscilador, la energía aumenta en cada paso numérico. En el
decaimiento rápido, algunos pasos producen signos alternantes, incluso
cuando la magnitud disminuye. El error final, la estabilidad, el signo y
las propiedades físicas se comprueban por separado.

Una comprobación práctica es repetir el cálculo con $h/2$ sobre el mismo
intervalo y comparar los nodos comunes. Si se conoce una restricción de
estabilidad, se comprueba además que el paso elegido la satisfaga. Cuando
el problema exige pasos muy cortos para mantener el decaimiento, resulta
costoso usar Euler explícito durante intervalos largos.
"""

CONCLUSIONES = r"""
1. La actualización de Euler permite aproximar ecuaciones escalares y sistemas
   vectoriales a partir del estado conocido.
2. Al refinar el caso lineal hasta $h=0{,}0125$, se obtiene un orden de
   $0{,}9860$, cercano al primer orden previsto.
3. El enfriamiento y la población muestran cómo el método reproduce tendencias
   físicas y cómo el error varía durante la simulación.
4. En el decaimiento, $h=0{,}20$ produce inestabilidad. En el oscilador,
   la energía numérica crece a pesar de que la energía exacta es constante.
"""

REFERENCIAS = """
- Feldman, J., Rechnitzer, A. y Yeager, E. (2024). *CLP-2 Integral Calculus*.
  University of British Columbia. [Derivación del método](https://personal.math.ubc.ca/~CLP/CLP2/clp_2_ic/ap_derivation.html)
  y [comportamiento del error](https://personal.math.ubc.ca/~CLP/CLP2/clp_2_ic/ap_error_behaviour.html).
- Patera, A. T. y Yano, M. (2014). *Numerical Treatment of IVP ODEs… in a Nutshell*.
  MIT OpenCourseWare. [Sección 4 sobre Euler explícito](https://ocw.mit.edu/courses/2-086-numerical-computation-for-mechanical-engineers-fall-2014/068775dca10e75dabec9e5eedd4b5dcf_MIT2_086F14_IVP_V1.3.pdf#page=10).
"""
