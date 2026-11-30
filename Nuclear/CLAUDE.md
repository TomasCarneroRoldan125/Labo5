# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Contexto

Práctica "Nuclear" de Laboratorio 5 (física experimental). Espectroscopía gamma con un detector de centelleo NaI(Tl) y un multicanal (MCA) de 1024 canales, adquirido con Genie-2000 (Canberra). La consigna completa está en `docs/Guia_Nuclear_completa_2025.pdf`. Todo el código, los comentarios y los textos de los gráficos están en español: mantener ese idioma.

Esta carpeta es un subdirectorio del repo git `Labo5/` (raíz en `..`), que agrupa otras prácticas (`Láser/`, `Pinzas/`, `Si man/`). No hay tests, lint ni build: el trabajo son notebooks de Jupyter.

## Estructura

```
datos/        mediciones crudas, de solo lectura (no renombrar); diccionario en datos/LEEME.md
  poisson/      espectros_15s/ (176) + fondos close/faraway + sal_KCl.CAL  (fine gain 1.0001)
  calibracion/  Sol de Noche, sal y fondo                                  (fine gain 0.79)
  atenuacion/   Sol de Noche con absorbentes de Cu y Al                    (fine gain 0.79)
notebooks/    análisis numerados en orden: 01_poisson, 02_calibracion, 03_compton, 04_atenuacion
src/          código reutilizable: rutas.py (DATOS, RESULTADOS), calibracion.py
resultados/   archivos generados por los notebooks (calibracion_fg079.json)
docs/         guía de la práctica y resúmenes para compartir
```

Flujo de dependencias: `02_calibracion` escribe `resultados/calibracion_fg079.json`, y `03_compton` (y los análisis futuros con fine gain 0.79) lo leen con `src.calibracion`. `01_poisson` es independiente.

## Entorno

- Python 3.11 (`C:\Users\tocha\AppData\Local\Programs\Python\Python311\python`), kernel `python3`.
- Dependencias: `becquerel` (0.7.0), `numpy`, `scipy`, `matplotlib`. `jupyter`/`nbconvert` **no** están instalados en ese Python, así que los notebooks se corren desde VS Code. Para inspeccionar un notebook sin ejecutarlo, leer el JSON del `.ipynb` con Python (`json.load(..., encoding='utf-8')`) y forzar `PYTHONIOENCODING=utf-8`, porque la consola de Windows rompe los acentos.
- Cada notebook empieza con una celda de configuración que busca hacia arriba la carpeta que contiene `src/rutas.py`, la agrega a `sys.path` e importa `DATOS` y `RESULTADOS`. Así funcionan con el directorio de trabajo en `notebooks/` (el default de VS Code) o en `Nuclear/`. Las rutas a archivos se escriben como `DATOS / 'calibracion' / 'archivo.CNF'`, nunca como strings sueltos. Un notebook nuevo tiene que copiar esa celda.

## Datos

- `*.CNF`: espectros de Genie-2000. Se leen con `bq.Spectrum.from_file(path)` (cuentas en `.counts_vals`, tiempo vivo en `.livetime`). becquerel imprime "Reading CNF file…" en cada lectura, y los notebooks lo silencian con `contextlib.redirect_stdout(io.StringIO())`.
- `sal_KCl.CAL`: archivo de calibración de Genie con formato CNF. becquerel no lo acepta por su extensión, así que se copia a un temporal `.cnf` y se lee con `becquerel.parsers.cnf.read()`, que devuelve `(data, cal)`, con los coeficientes en `cal.params`.
- `datos/poisson/espectros_15s/`: 176 espectros de 15 s nominales (unos 2635 s de tiempo vivo en total) para el estudio de estadística de conteo. La numeración tiene huecos y un archivo raro (`1313.CNF`; faltan `131` y `136`). `sorted(glob(...))` los ordena de forma lexicográfica, no por orden temporal.
- `sal_close_bkg.CNF` / `sal_faraway_bkg.CNF`: fondo ambiental de los datos de Poisson (fine gain anterior), que se combina en un único fondo.
- `fondo_calibracion_cubica.CNF`: fondo ambiental de 1800 s con el fine gain nuevo (el mismo de `espectro_sol_de_noche_1.CNF` y `espectro_sal_despues_...`). Se resta a cada espectro por separado, escalado por la razón de tiempos vivos.

## Arquitectura de los notebooks

**`01_poisson.ipynb`**: análisis principal, en cadena. Las celdas dependen de variables globales de celdas anteriores (`p`, `canal_a_energia`/`energia_a_canal`, `cuentas_close`, `cuentas_far`, `t_close`, `t_far`, `archivos`, `espectro_acumulado`, `mu_fit`, `sigma_fit`), así que se ejecuta de arriba hacia abajo. Algunas celdas comprueban `if "canal_a_energia" in globals()` para dibujar el eje en keV solo si existe la calibración. El flujo es:
1. Calibración desde `sal_KCl.CAL`: lineal de un solo punto que pasa por cero (2.31139 keV/canal), con el K-40 (1460.8 keV) en el canal 632.
2. Comparación de los fondos close y faraway, en cuentas y en cps.
3. Suma de los 176 espectros de Poisson y resta del fondo escalado por tiempo, con incerteza poissoniana propagada.
4. Ajuste gaussiano del fotopico del K-40 restringido a [605, 682], para excluir la cola Compton de la izquierda.
5. Ventana μ ± 1.2σ para integrar cada archivo, seguida del test de Poisson: factor de Fano y χ² con bins agrupados hasta que las frecuencias esperadas lleguen a 5 (incluyendo las colas de la Poisson).
6. Poisson variando λ: ventanas μ ± kσ (k = 0.3, 1.2, 3) y tiempos de 15 a 120 s, sumando archivos consecutivos ordenados por `start_time` (`matriz`, `casos`, `chi2_poisson`). Se usan cuentas brutas, sin restar el fondo: restar un promedio rompe varianza = media, y por el teorema de Raikov, si el total es Poisson, la parte del ⁴⁰K también lo es.
7. Controles previos: deriva entre mitades de la serie y autocorrelación de paso 1.

**`02_calibracion.ipynb`**: calibración en energía nueva con varios picos: fuente "Sol de Noche" (cadena del Th-232: 238, 338, 583, 911, 2614 keV) más el K-40 de la sal. Compara polinomios de orden 1, 2 y 3 con χ², y el cuadrático es el que mejor ajusta. Errores (explicados en la celda md "La cadena de errores"): cada centroide lleva error estadístico más sistemático (semi-rango entre 6 ventanas × fondo lineal/cuadrático; el 911 usa su doble gaussiana), y se pasa a energía con la pendiente local de la cuadrática, iterada. Los picos de 238 y 338 keV usan energía efectiva (líneas sin resolver pesadas por intensidad). Controles con picos no usados: 727 keV del Bi-212 (línea sola) y el multiplete de ~1600 keV. Estos espectros se tomaron con **otra ganancia** (fine gain 0.79, con el K-40 cerca del canal 500), así que su calibración no se puede aplicar directo a los datos de `datos/poisson/`.

**`resultados/calibracion_fg079.json` + `src/calibracion.py`**: la última celda de `02_calibracion.ipynb` guarda la calibración cuadrática (coeficientes, covarianza, χ², rango válido de canales 95–851). Para usarla en otro notebook: `from src.calibracion import Calibracion; cal = Calibracion.cargar()`, con `cal.energia(c)`, `cal.canal(E)`, `cal.energia_con_error(mu, dmu)` y `cal.eje_energia(ax)`. Solo vale para fine gain 0.79. Si se rehace la calibración, volver a correr esa celda.

**`03_compton.ipynb`**: bordes Compton (2614 keV del Sol de Noche y 1460 keV de la sal; los de 583 y 911 keV están tapados por otras líneas). Cada borde se ajusta con dos criterios (escalón erfc y Klein-Nishina convolucionada con la resolución, con T_max libre) en 4 ventanas; la diferencia entre criterios entra como sistemático. Compara T medido con T_rel y T_clás y despeja mc² con las ec. (3) y (5) de la guía. Para sumar fuentes nuevas: agregar el archivo en `ARCHIVOS` y el borde en `bordes`.

**`04_atenuacion.ipynb`** (propuesta 3): las mediciones se cargan en la lista `MEDICIONES` (serie, material, espesor en cm, archivo), y cada serie lleva su I₀. Cada fotopico se ajusta con gaussianas y fondo lineal. La posición y el ancho se ajustan una vez por serie sobre la suma de sus mediciones, y en cada medición quedan libres solo la amplitud y el fondo. Las líneas 911 y 969 keV se ajustan ligadas, con el cociente de intensidades fijo. Para cada línea, todos los materiales de una serie se ajustan juntos con R = F + R₀·e^(−(μ/ρ)·ρx), con R₀ común y ρx = masa/área de las láminas pesadas. El fondo de cada serie se define en `FONDO_SERIE`: con `'restar'` se resta el fondo medido (F = 0), y con `'ajustar'` se usa el espectro bruto y F queda libre, con F ≥ 0. (F es el fondo con pico en la energía de la línea; B queda reservado para el factor de buildup.) La clase 3 usa `'ajustar'`, porque el fondo del 18/11 no corresponde a ese armado. μ/ρ se compara con XCOM, con la tabla interpolada en log-log que está en la celda de datos. Las 4 mediciones `ateanuacion_*` de `datos/atenuacion/` son solo piloto (fuente pegada, geometría variable). Las series válidas usan la geometría de `docs/plan_mediciones_atenuacion.md`: detector y fuente fijos en el canal de plomo horizontal, D ≈ 10 cm, y láminas de ~5 × 5 cm que cubren la fuente y el cristal, así que no hay fuga. El mismo I₀ vale para todos los materiales de una sesión si no se movió nada. Usar áreas netas de fotopico (238, 583 y 911 keV; 2614 keV atenúa poco) y tasas por tiempo vivo, porque los tiempos de medición pueden diferir. Si hubiera fuga, ajustar I/I₀ = f + (1 − f)·e^(−μx) con f común.

## Registro de trabajo

`bitacora.md` tiene una entrada corta por sesión (hecho, decisiones, pendientes). La agrega `/cierre`. Para tener contexto alcanza con leer solo la última entrada.

## Convenciones y cuidados

- Gráficos siempre con fondo oscuro: cada celda que grafica llama a `plt.style.use('dark_background')` y usa colores claros.
- Estilo de celda: un bloque con encabezado `# ====` y pasos numerados, un resumen impreso con `print("=" * N)` y un gráfico con cuadro de texto (`ax.text(..., bbox=...)`) y eje superior en keV (`secondary_xaxis`).
- Usar tiempos vivos (`livetime`) y no tiempos nominales. En `01_poisson`, `t_poisson` es la suma de los tiempos vivos de los 176 archivos (≈ 2635 s).
- Varias conclusiones están escritas a mano en strings ("Sigue Poisson", "p-valor > 0.05", "tasas idénticas"). Si cambian los datos o la ventana, hay que actualizarlas o calcularlas a partir de los resultados.
- Las etiquetas LaTeX dentro de f-strings deben ir como `rf"..."` o con `\\`, para evitar los `DeprecationWarning` por escapes inválidos (`\m`, `\l`).
