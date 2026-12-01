# Paper agro, v8: los event studies que sostienen la historia (1 de diciembre de 2026)

Esta carpeta resume, para compartir, qué event studies muestran un patrón claro y qué historia cuentan. Parte de todo el universo de
estimaciones de las rondas v6 y v7 (libro `WP_paperagro_v7_master_estimates.xlsx`, base en HS 2007) y de las variantes de v6 que el
equipo graficó a partir del libro v6 (`v6x_fig01` a `v6x_fig19`), redibujadas aquí sobre la base HS 2007 con el mismo código. El texto
del paper sigue en la versión v4.

## Cómo se seleccionó

Cada serie (una estimación por resultado y grupo) se clasificó con la misma regla, a partir de sus coeficientes e intervalos al 95 por ciento:

- **Patrón fuerte (prefijo A_):** ningún coeficiente antes de la entrada (k = -3, -2) es significativo; al menos dos de k = 0, 1, 2 son significativos con el mismo signo; los tres tienen ese signo; y los coeficientes previos miden menos de la mitad del efecto.
- **Patrón moderado (B_):** sin problema antes de la entrada, pero con un solo año significativo que persiste en k = 3 o 4, o con k = -4 significativo.
- **No cuentan:**
  - resultados que se mueven por construcción (número de MNEs; anyXL en celdas de producto con la regla R(g));
  - series cuyo propio placebo falla;
  - la versión con tendencia estimada antes de la entrada, que no pasa sus propias pruebas;
  - el diseño v5, cuya regla de comparación se descartó en v6.

Se revisaron 1,041 figuras y 4,895 series. La tabla completa, con la clase de cada serie, está en `3_tablas/`.

## La historia en cinco puntos

**1. Cuando una multinacional empieza a vender un producto en un destino nuevo para su grupo, más firmas locales empiezan a exportar
ese producto a ese destino** (figuras 01 a 07).

- **Nuevos exportadores locales:** +0.17, +0.18 y +0.18 en los años 0, 1 y 2. Antes de la entrada no hay nada.
- **Número de exportadores locales:** de +10 a +13 por ciento.
- **Quiénes son:** firmas nuevas en el producto (+0.13 a +0.17), no firmas que ya lo vendían en otro destino (cerca de cero).
- **Placebo** (evento movido tres años antes, figura 02): nulo para estos resultados.
- **Robustez:** el patrón aparece en 42 de 64 estimaciones de este resultado. Se mantiene con demanda por destino y capítulo (EV6c, figura 03: +0.195, p 0.0003), con PPML, con otros clusters, con composición fija y quitando cada uno de los nueve países de origen. En el diseño v6 aparece igual en los paneles B y D (figura 06) y cohorte por cohorte (figura 07).
- **Dónde no aparece:** donde el grupo ya servía ese destino desde otro origen (figura 05). Lo que cuenta es que el destino sea nuevo para el grupo.

**2. El efecto está en los productos simples** (figuras 08 y 09).

Nuevos exportadores locales en destino, promedio de los años 0 a 2:

| Corte | Con efecto | Sin efecto |
|---|---|---|
| Complejidad | baja, +0.28 | alta, +0.08 |
| Rauch | no diferenciados, +0.24 | diferenciados, +0.05 |
| Tipo de producción | ganadería y pesca, +0.50; hortícolas, +0.23 | cultivos de campo, +0.14; otros procesados, -0.07 |
| Capital | finca con poco capital, +0.43; procesamiento con poco capital, +0.28 | finca y procesamiento con mucho capital, ~0 |

Los placebos de estos cortes en destino son nulos. Tiene el mismo signo que el gradiente de complejidad de las regresiones (K1).

**3. En el origen, a nivel de producto, aumenta el número de exportadores locales** (figuras 10 a 13).

La figura 10 (`v6x_fig01`, diseño v6) es la que mejor lo muestra:

| Resultado | Años 0, 1 y 2 | Antes de la entrada | Con la regla simétrica de v7 (figura 13) |
|---|---|---|---|
| Nuevos exportadores locales (PPML) | +0.33, +0.24, +0.37 | plano | +0.14, +0.19, +0.32 |
| Número de exportadores locales (PPML) | +0.22, +0.27, +0.39 | plano | +0.07, +0.18, +0.30 |
| ln número de exportadores locales | +0.11, +0.15, +0.16 | previo en el límite | |

- **Placebo** (figura 11): nulo para nuevos exportadores y para ln número de exportadores.
- **Supervivencia de los exportadores locales:** la figura 10 muestra +0.09 a +0.12, pero con la regla simétrica de v7 desaparece (-0.03, +0.06, +0.08, no significativos). Es la asimetría del año de entrada de la regla R(g), así que **no se usa**.
- **Nuevos exportadores con OLS:** no muestran patrón en celdas de producto.

**4. Cuando se va la última multinacional, las exportaciones locales caen** (figura 16): -0.29, -0.50 y -0.29 log puntos, sin
diferencias antes. Cuando llega una segunda multinacional, no hay efecto adicional para las firmas locales.

**5. Lo que no se puede afirmar** (figuras 14, 15 y 17):

- **Que la MNE aumente las exportaciones del producto en el origen:** ln X y ln XL suben después de la entrada, pero los coeficientes previos son negativos y el placebo sube casi lo mismo. Las multinacionales entran en productos que ya venían creciendo; es selección.
- **Que la MNE desplace o no a las firmas locales (anyXL):** sus placebos fallan en todos los diseños.
- **Robustez a tendencia lineal por celda** (figura 17): el resultado de destino conserva el signo y el tamaño (+0.29) pero pierde precisión (p 0.059).

## Carpetas

| Carpeta | Contenido |
|---|---|
| `1_figuras_clave/` | las 17 figuras de arriba, numeradas en el orden de la historia (PNG y PDF) |
| `2_respaldo_por_tema/` | todas las figuras de los diseños vigentes (v6, v7, v7 con tendencia) que la regla selecciona para un resultado usado en la historia, por tema; `11_placebos/` tiene los placebos de esos diseños con su veredicto (`NULO_` pasa; `PATRON_` falla en algún resultado: casi siempre anyXL, y nuevos exportadores en "otros procesados") |
| `3_tablas/` | `v8_event_study_selection.xlsx`: la regla, el resumen por tema, cada figura con sus temas y cada serie con su clase; `v8_every_series.csv` |
| `4_codigo/` | `wp_agro_v8_select.py` (la clasificación), `wp_agro_v8_v6x_figures.py` (las variantes de v6 sobre HS 2007, a partir del script del equipo), `wp_agro_v8_delivery.py` (arma esta carpeta) y el script original del equipo |

Prefijos de archivo en `2_respaldo_por_tema/`:
- **Clase:** `A_` fuerte, `B_` moderado.
- **Diseño:** `v7` (regla simétrica R+(g)), `v6` y `v6x` (regla R(g); `v6x` son las figuras del equipo), `v7lt` (con tendencia lineal).

**Quedaron fuera del respaldo a propósito** (siguen en las tablas):
- ln X y ln XL a nivel de producto (selección);
- anyXL y supervivencia;
- los derrames a otros productos de la partida (débiles);
- el diseño v5.

## Advertencias

1. **EV6h:** con efectos fijos de destino por partida y año, el resultado de destino desaparece, pero esa versión tiene la mitad de las celdas con soporte (932 frente a 1,863).
2. **Panel C de v6** (MNE nueva en el producto, controles puros): muestra un efecto negativo en cultivos de campo (`v6x_fig17`). Es otro evento y es impreciso, pero va en contra del resto y hay que mirarlo.
3. **Errores estándar:** se reconstruyen a partir de los intervalos de las figuras. Para cada número citado, el libro de estimaciones manda.
4. **Base:** todos los números son de la base HS 2007. Las figuras v6x originales del equipo (base HS 2017) son prácticamente iguales; están en `docs/notes/v6_variant_figures/` del repositorio.
