# v8: los event studies que muestran un patrón y la historia que cuentan (1 de diciembre de 2026)

Esta carpeta reúne, por tema, todas las figuras de event studies del libro v7 (`WP_paperagro_v7_master_estimates.xlsx`, base HS 2007)
que muestran un patrón claro. La selección no es a ojo: un script clasifica cada serie de cada panel con la misma regla y copia las
figuras. Ningún event study del libro quedó fuera de la revisión: se revisaron 1,041 figuras y 4,895 series, incluidas las 18 variantes de v6 que graficó el equipo (`v6x_fig01` a `v6x_fig19`, sin la fig05, que es de promedios), redibujadas sobre HS 2007 (`docs/notes/v6_variant_figures_hs07/`, script `stylized_facts/python/wp_agro_v8_v6x_figures.py`).

**Para compartir:** `docs/notes/entrega_v8_2026-12-01/` (README, 17 figuras clave, respaldo filtrado por resultado relevante, tablas y código). Esta carpeta v8 es el material de trabajo completo.

Script: `stylized_facts/python/wp_agro_v8_select.py` (lee las hojas 8.0 y 8.2 del libro, no necesita variables de entorno).
Tabla completa: `v8_event_study_selection.xlsx` (hojas Rule, Story series by topic, Figures, Every series) y `v8_every_series.csv`.

## 1. Regla de selección

Para cada serie (una estimación x un resultado x un grupo), con los coeficientes e intervalos al 95 por ciento de la hoja 8.2:

| Clase | Condición |
|---|---|
| **Fuerte (A_)** | ningún coeficiente en k = -3, -2 significativo al 5 por ciento; al menos dos de k = 0, 1, 2 significativos con el mismo signo y ninguno con el contrario; los tres del mismo signo; el mayor coeficiente previo mide menos de la mitad del efecto medio posterior; k = -4 no significativo |
| **Moderado (B_)** | sin problema previo y: patrón fuerte pero con k = -4 significativo o con previos grandes frente al efecto; o un solo año de 0 a 2 significativo, los tres con el mismo signo y k = 3 o 4 significativo con ese signo |
| Pretendencia | algún año posterior significativo, pero también un coeficiente en k = -3 o -2 |
| Nulo | el resto |

No cuentan como historia:
- **Series cuyo propio placebo falla** (misma especificación, resultado y grupo; agregado al incluir las v6x).
- **Resultados mecánicos:** número de MNEs, al menos una MNE, nuevos exportadores al mismo destino o a otros destinos, y anyXL en celdas de producto con la regla R(g). Esas celdas exportan en g por construcción.
- **Placebos:** van a su propia carpeta con su veredicto.
- **Tendencia pt:** no se lee (registro v7, sección 7b).
- **Grupo residual "Not classified".**

| Diseño | Figuras revisadas | Seleccionadas |
|---|---|---|
| v6x (variantes del equipo, R(g), HS 2007) | 18 | 11 |
| v7 (pilas alineadas, R+(g)) | 150 | 86 |
| v6 (pilas alineadas, R(g)) | 72 | 25 |
| v7 con tendencia lineal en toda la ventana (lt) | 111 | 26 |
| v7 con tendencia previa (pt, no se lee) | 15 | 0 |
| v5 (diseño anterior: regla de comparación desalineada por cohorte, superada en v6) | 675 | 175 |

## 2. Carpetas

Nombres de archivo: `A_` patrón fuerte o `B_` moderado, luego el diseño (`v6`, `v7`, `v7lt`, `v5`) y el nombre original de la figura
(el PDF está en `figures_v7` con el mismo nombre). Una figura con patrón en varios temas aparece en cada uno.

| Carpeta | Figuras | Qué contiene |
|---|---|---|
| `01_primera_etapa_entrada_MNE` | 4 | las estimaciones principales, para mostrar que la entrada ocurre (N y D, mecánicos) |
| `02_producto_exportaciones_totales` | 13 | ln X en celdas origen x producto |
| `04_producto_exportadores_locales_y_nuevos` | 29 | NL, ln NL, NEWL en celdas origen x producto |
| `05_producto_margen_extensivo_y_salida` | 7 | anyXL y supervivencia en celdas de producto (**no creíble: los placebos de anyXL fallan**) |
| `06_destino_expansion_de_destinos` | 45 | celdas origen x producto x destino: la MNE agrega el destino |
| `07_heterogeneidad_por_producto` | 28 | cortes por complejidad, tipo de producción, Rauch, etapa x capital |
| `08_segunda_y_ultima_MNE` | 3 | llega la segunda MNE; se va la última |
| `09_derrames_otros_productos_de_la_partida` | 3 | exportadores locales de los otros HS6 de la partida (ring) |
| `10_robustez_tendencia_lineal` | 26 | las mismas estimaciones con tendencia lineal por celda (lt) y la figura 8 |
| `11_placebos` | 60 | todos los placebos: `NULO_` pasa, `PATRON_` alerta, `NO_SE_LEE_` tendencia pt |
| `90_diseno_v5_anterior/` | 175 | lo seleccionado del diseño v5, por tema; solo como referencia |

No existe la carpeta 03 (exportaciones de firmas locales en celdas de producto): ninguna estimación vigente de ln XL a nivel producto
pasa la regla. Es un resultado, no un olvido.

## 3. La historia que sale de las figuras

### 3.1 El resultado central: cuando la MNE agrega un destino, más firmas locales empiezan a exportar ese producto a ese destino

Figuras: `06_.../A_v7_v7_ev_B_all_e`, `A_v7_16_1_00_R_g_main_EV6c_CL_B_ols`, `A_v7_v7_fig4_destination_pattern`.

- **Nuevos exportadores locales (NEWL):** +0.17, +0.18 y +0.18 en k = 0, 1, 2, con k = -3 y -2 en cero. Pasa la regla en 42 de 64 estimaciones vigentes (37 fuertes).
- **ln NL:** de +0.10 a +0.13 (+11 a +14 por ciento), en 22 de 40.
- **NL:** crece de +0.16 a +0.45 entre k = 0 y k = 2.
- **Quiénes son:** firmas **nuevas en el producto** (+0.13 a +0.17), no firmas que ya lo exportaban a otro destino (cerca de cero en todos los años). Hay entrada nueva, no reasignación de destinos.
- **Placebo en g - 3** (`A_v7_v7_ev_B_all_f`): NEWL da -0.10, +0.11 y +0.02, ninguno significativo; ln NL es plano. El placebo de K4 con EV6c es -0.13 (p 0.12).
- **Robustez:** se sostiene con EV6c (demanda por destino x capítulo x año), PPML, clusters CL2 y CL2-d, composición fija, sin productos con cambio de código HS y quitando cada uno de los nueve orígenes (nueve figuras en la carpeta 06).

Dónde se debilita:
1. Con EV6h (destino x partida x año) NEWL es cero. Esa variante tiene la mitad de las celdas con soporte (932 frente a 1,863), así que no separa "no hay efecto" de "no hay soporte".
2. Con tendencia lineal por celda (lt), K4 sube a +0.286 pero con p 0.059, y ln NL queda en +0.085 (p 0.045). Las estimaciones puntuales se mantienen; pierden precisión.
3. Cohorte por cohorte, las estimaciones puntuales son parecidas (de +0.14 a +0.21), pero cada cohorte sola no alcanza.
4. Donde el grupo ya servía el destino desde otro origen ("served by the group") el efecto es cero. En el resto es +0.20 (p 0.001). Lo que cuenta es que el destino sea nuevo para el grupo.

### 3.2 Dónde ocurre: productos simples, homogéneos y de poco capital

Figuras: `07_.../A_v7_v7_ev_B_NEWL_g`, `A_v7_v7_ev_B_lnNL_g`, `A_v7_15_4_*_EV6_CL_B_ols`.

NEWL en celdas de destino, promedio de k = 0 a 2:

| Corte | Patrón claro | Sin patrón |
|---|---|---|
| Complejidad (PCI) | baja +0.28; C1 baja +0.31 | alta +0.08; C1 alta +0.11 |
| Rauch | no diferenciados +0.24 | diferenciados +0.05 |
| Tipo de producción | ganadería y pesca +0.50; hortícolas y de plantación +0.23 | cultivos de campo +0.14; otros procesados -0.07 |
| Etapa x capital | finca con capital bajo +0.43; procesamiento con capital bajo +0.28 | finca con capital alto +0.06; procesamiento con capital alto +0.01 |

ln NL muestra el mismo orden, con efecto positivo también en los grupos altos pero de la mitad del tamaño. Los placebos de estos cortes
en destino son nulos (carpeta 11, `NULO_v7_15_4_10` a `14`). Es el mismo signo que el gradiente de complejidad de las regresiones (K1):
donde hay más MNEs, las exportaciones crecen menos en productos complejos, y los nuevos exportadores locales aparecen en los simples.

### 3.3 Celdas origen x producto: las MNE entran en productos que ya venían creciendo

Figuras: `02_...`, `04_.../B_v7_v7_ev_A_all_e`, `B_v7_v7_ev_A_all_f`.

- **ln X y ln XL:** suben después de la entrada (ln X de +0.49 a +0.60), pero los coeficientes previos son negativos (-0.35 y -0.23 en k = -3 y -2), y el placebo en g - 3 sube casi lo mismo (+0.33 a +0.50). En estas celdas, el salto es en buena parte crecimiento que ya venía: las MNE eligen productos en expansión. **No es un efecto de la entrada y no conviene contarlo así.**
- **ln NL:** +0.12, +0.16 y +0.16, con previos en cero y placebo plano. Es el resultado más limpio a nivel de producto, pero se pierde con tendencia lineal (-0.003).
- **NEWL a nivel de producto:** débil. Pasa la regla en 10 de 85 estimaciones. K2 no se cumple (p 0.11; con tendencia, p 0.19).
- **anyXL (las firmas locales exportan, 0/1):** sus placebos fallan en todos los diseños, en producto y en destino, con y sin tendencia. No se usa.

### 3.3b Las variantes de v6 del equipo (v6x_fig01, regla R(g))

`v6x_fig01_product_all_outcomes` muestra, en celdas origen x producto:
- **Nuevos exportadores (PPML):** +0.33, +0.24 y +0.37, con previos planos.
- **Número de exportadores (PPML):** +0.22, +0.27 y +0.39, con previos planos.
- **Supervivencia de los exportadores locales:** +0.09 a +0.12.

Con la regla simétrica de v7 (`14_1_02`), los dos PPML se sostienen: nuevos exportadores +0.14, +0.19, +0.32; número +0.07, +0.18, +0.30. **La supervivencia no se sostiene** (-0.03, +0.06, +0.08, no significativos): es la asimetría del año de entrada de R(g) y no se usa.

En `v6x_fig16`, el placebo de nuevos exportadores y de ln número de exportadores es nulo en producto y en destino, y el de anyXL falla en los dos niveles. En destino, los paneles B y D (`v6x_fig07`) y las cohortes (`v6x_fig15`) repiten el resultado central. `v6x_fig17` (panel C, MNE nueva en el producto, controles puros) muestra un efecto negativo en cultivos de campo: es otro evento e impreciso, pero va en contra del resto.

Las v6x originales del equipo (HS 2017, `docs/notes/v6_variant_figures/`) se reproducen píxel por píxel con el script nuevo y son prácticamente iguales a las de HS 2007.

### 3.4 La salida de la última MNE es la imagen espejo; la segunda MNE no agrega

Figura: `08_.../A_v7_v7_fig6_second_and_last_MNE`.

- **Cuando se va la última MNE:** ln XL cae -0.29, -0.50 y -0.29 en k = 0, 1, 2. Los previos son positivos y no significativos (+0.21 y +0.18). Las exportaciones locales dependen de que la MNE siga ahí. ln X total también cae, pero venía alto antes (previos de +0.47), así que no se lee.
- **Cuando llega la segunda MNE:** ln X total sube en k = 0 (+0.47), en buena parte por las propias exportaciones de la MNE. Para las firmas locales no hay efecto (ln XL de +0.19 a -0.08, ninguno significativo).

### 3.5 Derrames a los otros productos de la partida: positivos pero débiles

Figura: `09_.../B_v7_v7_fig7_ring`. Los exportadores locales de los otros HS6 de la partida suben (+1.3 a +2.3), pero con un previo
negativo en k = -3 y solo un año significativo. Sirve como indicio, no como resultado.

## 4. Propuesta de historia para el paper (a discutir)

1. **La MNE abre mercados para las firmas locales.** Cuando una MNE empieza a vender un producto en un destino nuevo para el grupo, en los dos años siguientes entran firmas locales nuevas a exportar ese producto a ese destino. Son firmas nuevas en el producto. Resultado central: figura de destino (06) con su placebo.
2. **El canal opera en productos simples.** Baja complejidad, no diferenciados, ganadería y horticultura, poco capital: tabla de la sección 3.2. Conecta con K1 (gradiente de complejidad en las regresiones).
3. **La dependencia funciona en los dos sentidos.** Cuando se va la última MNE, las exportaciones locales del producto caen.
4. **Lo que no se puede afirmar:** que la MNE eleve las exportaciones totales del producto en el origen (selección en productos que crecen), que desplace o no a las firmas locales (anyXL no es creíble) o que la segunda MNE agregue algo.

## 5. Advertencias

- **Tendencia lineal (lt):** las estimaciones puntuales de destino se mantienen, pero K4 queda en p 0.059.
- **EV6h:** la mitad del soporte; hace falta una versión con controles en la misma partida y destino (sugerencia 1 del registro v7).
- **Diseño v5 (carpeta 90):** usa la regla de comparación que en v6 se encontró desalineada por cohorte. Sus figuras son referencia, no evidencia.
- **Errores estándar:** se reconstruyen de los intervalos de la figura. La regla de clasificación no usa la prueba conjunta de pretendencias del libro; para cada número citado, el libro manda.
