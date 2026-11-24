# Datos crudos

Espectros de Genie-2000 (`.CNF`) de un NaI(Tl) con un MCA de 1024 canales. **No se editan ni se renombran.** Los nombres son los que se pusieron en el laboratorio, con errores de tipeo incluidos, como `ateanuacion`. Lo que significa cada archivo está documentado acá y en el código.

El reloj del MCA está mal: dice 2002. Las horas sirven para saber el **orden** de las mediciones de una misma sesión.

**Equipo** (según `docs/Nuclear_experimental.pdf`, del grupo anterior):
- Detector Rexon NaI-2PX2/2, con cristal NaI(Tl) de 2" × 2" (Ø 5.08 cm) y PMT integrado.
- MCA y amplificador Canberra Unispec, por USB.
- El PMT soporta hasta 1000 V. Ese grupo usó 950 V, fine gain 1×, LLD 0.1 %, ULD 100.19 % y noise 4.31 %.
- La alta tensión de nuestras sesiones no está anotada.

## `poisson/`: estadística de conteo (fine gain 1.0001)

Esta sesión usó **fine gain 1.0001**, distinto del 0.79 de las otras carpetas: el ⁴⁰K cae en el canal ~629. Por eso la calibración de `resultados/` no vale para estos datos.

| Archivo | Qué es | t vivo [s] |
| :--- | :--- | ---: |
| `espectros_15s/*.CNF` | 176 espectros de 15 s de sal de mesa. La numeración tiene huecos: faltan el 131 y el 136, y hay un `1313.CNF`. | ~2635 en total |
| `sal_close_bkg.CNF` | Fondo con el detector cerca | 3034 |
| `sal_faraway_bkg.CNF` | Fondo con el detector lejos | 1941 |
| `sal_KCl.CAL` | Calibración de Genie: lineal, un punto, 2.31139 keV/canal | — |

## `calibracion/`: fine gain 0.79

| Hora | Archivo | Qué es | t vivo [s] | Tasa [cps] |
| :--- | :--- | :--- | ---: | ---: |
| 02:09 | `espectro_sol_de_noche_1.CNF` | Camisa Sol de Noche (cadena del ²³²Th) | 1762 | 837 |
| 02:50 | `espectro_sal_despues_de_..._orden_3.CNF` | Sal de mesa (⁴⁰K) | 1210 | 33 |
| 03:45 | `fondo_calibracion_cubica.CNF` | Fondo ambiental. Se usa también para Compton y atenuación. | 1800 | 23 |

## `atenuacion/`: fine gain 0.79, misma sesión

Fuente: **Sol de Noche**. Las líneas útiles son 238, 338, 583, 911 y 2614 keV. Los picos caen en los mismos canales que en `calibracion/`, así que la ganancia no cambió.

| Hora | Archivo | Absorbente | Espesor | t vivo [s] | Tasa [cps] |
| :--- | :--- | :--- | ---: | ---: | ---: |
| 04:28 | `ateanuacion_cobre_pegado_width5dot15mm_cubica3.CNF` | Cu, 1 lámina | 5.15 mm | 1800 | 164 |
| 05:11 | `ateanuacion_sin_cobre_pegado_width5dot15mm_cubica3.CNF` | **ninguno** (I₀) | — | 1800 | 240 |
| 05:53 | `ateanuacion_aluminio_pegado_width3dot10mm_cubica3.CNF` | Al, 1 lámina | 3.10 mm | 1800 | 194 |
| 06:31 | `ateanuacion_doble_cobre_pegado_width10dot00mm_cubica3.CNF` | Cu, 2 láminas | 10.00 mm | 1245 | 121 |

**Geometría de la clase 1:** todo acostado sobre la mesa, con el detector horizontal en un canal de ladrillos de plomo. La lámina iba contra la cara del detector, sin cubrirla entera, y las camisas sueltas quedaban apoyadas contra la lámina. Por eso la distancia entre la fuente y el detector cambió con el espesor. Estas mediciones sirven como **prueba piloto**, pero no para ajustar μ.

### Clase 3 (19/11): serie válida

Archivos `atenuacion_*` (sin la "a" de más). Notas originales en `docs/cuaderno.txt`.
- **Armado:** misma configuración (fine gain 0.79), camisas en una bolsita dentro de una caja de acrílico, a ~10 cm de la cara del detector.
- **Láminas:** primera lámina a 2.5 cm de la caja; cada lámina nueva se agregó del lado de la fuente, sin mover las anteriores.
- **Fondo:** el de `calibracion/` no sirve para este armado, porque su pico de 238 keV es mayor que lo que queda con 4 láminas de Cu. El notebook ajusta el fondo de cada línea.

| Hora | Archivo | Absorbente | Espesor | ρx [g/cm²] | t vivo [s] |
| :--- | :--- | :--- | ---: | ---: | ---: |
| 02:31 | `atenuacion_cobre1_30min.CNF` | Cu1 | 5.00 mm | 4.35 | 1800 |
| 03:11 | `atenuacion_cobre2_45min.CNF` | Cu1 + Cu2 | 10.30 mm | 8.71 | 2700 |
| 03:59 | `atenuacion_cobre3_30min.CNF` | Cu1–Cu3 | 15.33 mm | 13.14 | 1800 |
| 04:31 | `atenuacion_cobre4_30min.CNF` | Cu1–Cu4 | 20.38 mm | 17.50 | 1800 |
| 05:03 | `atenuacion_sin_30min.CNF` | **ninguno** (I₀) | — | 0 | 1800 |
| 05:51 | `atenuacion_aluminio1_30min.CNF` | Al, 1 lámina | 3.10 mm | 0.82 | 1800 |
| 06:24 | `atenuacion_aluminio5_30min.CNF` | Al, 5 láminas | 16.70 mm | 4.11 | 1800 |

Láminas (calibre y balanza):

| ID | Espesor [mm] | Lados [mm] | Masa [g] |
| :--- | ---: | :--- | ---: |
| Cu1 | 5.00 | 49.80 × 49.80 | 107.79 |
| Cu2 | 5.30 | 49.90 × 50.50 | 109.83 |
| Cu3 | 5.03 | 50.10 × 49.60 | 110.21 |
| Cu4 | 5.05 | 50.00 × 50.50 | 110.10 |
| Al1 | 3.10 | 50.00 × 50.00 | 20.52 |
| Al ×5 | 16.70 | (se suponen 50 × 50) | 102.71 |
