# Airbnb CDMX: precio, oferta y oportunidad

Proyecto final de **INC-2505 Análisis y exploración de datos**. El dashboard responde una
pregunta de decisión propia con datos reales de Airbnb en la Ciudad de México: **qué tipo
de alojamiento, capacidad y alcaldía conviene ofrecer, y a qué precio, para competir en
el mercado de rentas de corta estancia**.

- **Dashboard publicado:** <https://proyectofina.streamlit.app/>
- **Repositorio:** <https://github.com/Tukan08/airbnb-cdmx-inc2505>
- **Presentación:** `entregables/presentacion_airbnb_cdmx.pptx` y su versión PDF.
- **Informe:** `entregables/informe_airbnb_cdmx.pdf`.
- **Fuente de datos:** Inside Airbnb, corte del **23 de septiembre de 2026**, Ciudad de
  México. <https://insideairbnb.com/get-the-data/>

## 1. Situación y pregunta de decisión

Un anfitrión que evalúa entrar al mercado de rentas cortas en CDMX debe decidir qué
espacio ofrecer, dónde ubicarlo y a qué precio. La oferta es heterogénea y el precio no
depende de una sola variable. La pregunta que guía el proyecto es:

> ¿Qué combinación de tipo de alojamiento, capacidad y alcaldía ofrece una posición
> competitiva en el mercado de Airbnb de la CDMX, y qué segmentos de oferta permiten
> fijar una estrategia de precio diferenciada?

La unidad de análisis es el **anuncio**, que es la unidad sobre la que decide el
anfitrión. El precio está en pesos mexicanos por noche, tal como se anuncia.

## 2. Dataset y protocolo ético

El archivo `data/listings_cdmx.csv` contiene **30,468 anuncios y 17 variables**,
seleccionadas de las 90 originales de Inside Airbnb. El corte incluye 16 alcaldías y
cuatro tipos de cuarto.

| Variable | Tipo | Uso |
|---|---|---|
| `alcaldia` | Categórica | Comparación territorial |
| `latitud`, `longitud` | Numérica | Mapa contextual (redondeadas) |
| `tipo_cuarto` | Categórica | Comparación principal |
| `tipo_propiedad` | Categórica | Perfil del anuncio |
| `capacidad` | Numérica | Regresión y segmentación |
| `recamaras`, `camas` | Numérica | Segmentación |
| `precio` | Texto | Variable objetivo; se limpia |
| `noches_minimas`, `noches_maximas` | Numérica | Restricciones de estancia |
| `disponibilidad_365` | Numérica | Actividad |
| `num_resenas` | Numérica | Experiencia |
| `calificacion` | Numérica | Calidad percibida |
| `resenas_por_mes` | Numérica | Actividad reciente |
| `anuncios_por_anfitrion` | Numérica | Profesionalización |
| `superanfitrion` | Categórica | Comparación de subgrupos |

**Protocolo de manejo ético y privacidad**

- **Minimización de datos:** se excluyeron `host_id`, `host_name`, `host_profile_id` y
  `license`. El repositorio y el dashboard no contienen identificadores de personas.
- **Redondeo de coordenadas:** a 3 decimales (≈110 m) para reducir el riesgo de
  reidentificación. No se muestran direcciones exactas.
- **Agregación:** los resultados se presentan por alcaldía, tipo de cuarto o segmento.
  Los anuncios individuales solo aparecen como ejemplos sin identificadores.
- **Datos completos:** la pestaña 7 permite consultar y descargar las 30,468 filas, pero
  solo con las 17 variables anonimizadas; no expone identificadores ni texto libre.
- **Riesgo y límites:** los datos provienen de un raspado público de Airbnb y pueden
  estar desactualizados, duplicados o incompletos. No representan todo el mercado de
  hospedaje ni los precios efectivamente transaccionados. No se intenta reidentificar
  anfitriones ni inferir información personal.
- **Uso académico y atribución:** se cita a Inside Airbnb y el corte utilizado.

El dataset es adecuado porque tiene **variabilidad real** de precios, **problemas de
calidad reales** (precio faltante en 6.9%, reseñas faltantes en 13.4%), **outliers
documentables** con la regla de Tukey y variables suficientes para los seis análisis
solicitados.

## 3. Cómo ejecutar el proyecto

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Para regenerar la presentación y el informe (ambos generan sus PDF):

```bash
python scripts/generar_presentacion.py
python scripts/generar_informe.py
```

Para regenerar el archivo de datos desde la fuente original:

```bash
python scripts/prepare_data.py
```

El script descarga el corte, selecciona las columnas, redondea coordenadas y elimina
identificadores. Requiere conexión a internet.

## 4. Estructura

```text
app.py                            Dashboard Streamlit con siete pestañas
analysis.py                       Carga, limpieza, EDA, t-test, regresión y K-means
data/listings_cdmx.csv            Datos anonimizados del corte 2026-09-23
scripts/prepare_data.py           Descarga y anonimización reproducible
scripts/entregables_utils.py      Cálculos y gráficas compartidas de los entregables
scripts/generar_presentacion.py   Genera la presentación PPTX y su PDF
scripts/generar_informe.py        Genera el informe PDF
entregables/                      Presentación, informe, gráficas y capturas
requirements.txt                  Dependencias de la app
.streamlit/config.toml            Tema visual
README.md                         Documentación, rúbrica y guion de exposición
```

## 5. Metodología y mapeo a la rúbrica

| # | Requisito | Peso | Dónde se ve | Cómo se alcanza el nivel Completo |
|---|---|---|---|---|
| 1 | Situación y datos (U1) | 10 | Pestaña 1 | Situación y pregunta propias; diccionario, fuente y fecha; protocolo ético y justificación de por qué el dataset responde la pregunta |
| 2 | Estadística descriptiva y exploratoria (U2) | 10 | Pestaña 2 | Media, mediana, desviación estándar, rango, histograma y caja; regla de Tukey; comparación de distribuciones por alcaldía, tipo de cuarto y superhost con conclusión accionable |
| 3 | Preparación y limpieza (U3) | 15 | Pestaña 3 | Imputación por mediana, capping por winsorización P1–P99 y estandarización z-score; justificación de cada técnica; tabla y gráficas de antes/después; impacto sobre la correlación |
| 4 | Análisis inferencial (U4) | 10 | Pestaña 4 | Prueba t de Welch con IC 95%, valor p y tamaño del efecto; regresión simple con Pearson; diagnóstico de supuestos y límites explícitos |
| 5 | Técnica de exploración (U5) | 15 | Pestaña 5 | K-means con elección de k por silueta; perfil de cada segmento, nombre propio y acción distinta por segmento; lectura honesta de la separación |
| 6 | Dashboard en Streamlit (U6) | 40 | App completa | Siete pestañas, filtros, selector de k, calculadora de precio, tabla completa con privacidad y descarga, storytelling y recomendación sustentada; publicado en línea |

Los pesos suman 100 puntos. La rúbrica es acumulativa: cada requisito se evalúa en
Funcional, Comprendido, Original y Completo.

## 6. Resultados principales

- **Mercado:** 30,468 anuncios; 28,360 con precio. Mediana de **$1,500** por noche.
  La media limpia es **$2,039** y la media cruda **$2,340**, señal de una cola derecha
  de anuncios de lujo.
- **Outliers:** la regla de Tukey (Q1 = $942, Q3 = $2,327, IQR = $1,384) marca
  **2,103 anuncios atípicos (7.4%)**, casi todos en la cola alta.
- **Limpieza:** al winsorizar P1–P99, la media baja de $2,340 a $2,039 y la desviación
  estándar de $14,094 a $1,981; la mediana se mantiene en $1,500. La correlación entre
  capacidad y precio pasa de **0.10 a 0.53**, mostrando que los valores extremos
  ocultaban la relación.
- **Inferencia:** los alojamientos completos se anuncian en promedio **$1,229** más
  caros que los cuartos privados (IC 95%: $1,188–$1,269; p < 0.001; d de Cohen = 0.65).
  La mediana es $1,828 vs $849.
- **Regresión:** `precio = $514 + $442 × capacidad`; r = 0.535 (IC 95%: 0.526–0.543),
  R² = 0.286, p < 0.001. La relación es positiva y moderada, no causal.
- **Segmentos (k = 3, silueta ≈ 0.20):**
  - **Departamento completo estándar:** 15,140 anuncios (53.4%), mediana $1,569,
    capacidad media 3.4.
  - **Oferta económica compacta:** 11,700 anuncios (41.3%), mediana $1,210,
    capacidad media 2.5; mezcla de cuartos privados y departamentos pequeños.
  - **Casas grandes para grupos:** 1,520 anuncios (5.4%), mediana $4,423,
    capacidad media 10.6.
- **Recomendación:** si el presupuesto es limitado, competir en oferta económica
  compacta con ubicación y reseñas; con un departamento de 1–3 recámaras, entrar al
  segmento estándar con precio cercano a la mediana y diferenciación por servicio; con
  una propiedad de 4+ recámaras, apuntar a grupos y cobrar por la propiedad completa.

## 7. Entregables

- **Presentación:** `entregables/presentacion_airbnb_cdmx.pptx` (12 diapositivas 16:9 con notas del expositor) y `entregables/presentacion_airbnb_cdmx.pdf`.
- **Informe:** `entregables/informe_airbnb_cdmx.pdf` (26 páginas A4); explica cada pestaña, el origen de cada valor, los resultados y las conclusiones.
- **Gráficas y capturas:** `entregables/assets/graficas/` y `entregables/assets/capturas/`.
- **Reproducción:** `python scripts/generar_presentacion.py` y `python scripts/generar_informe.py` regeneran ambos documentos desde el mismo pipeline de la app.

## 8. Decisiones metodológicas

- **El precio faltante no se imputa:** es la variable objetivo; imputar 6.9% fabricaría
  el resultado que se quiere explicar. Se eliminan esas filas para los modelos.
- **Mediana para camas, recámaras y calificación:** hay pocos faltantes y la mediana es
  robusta a los valores extremos; usar la media distorsionaría el perfil típico.
- **Cero con significado para reseñas por mes:** un faltante indica que el anuncio no
  tiene reseñas recientes, no que el valor sea desconocido.
- **Winsorización P1–P99 del precio:** reduce la influencia de las colas extremas sin
  borrar anuncios legítimos. Tukey detecta más atípicos (7.4%), pero no todos son
  errores: muchos son alojamientos grandes o de lujo. La mediana no se altera.
- **z-score solo para K-means:** las distancias euclidianas requieren variables en la
  misma escala; la inferencia y la regresión se hacen en unidades originales.
- **El precio no entra en la matriz de K-means:** los segmentos se construyen con
  características de oferta y actividad; después se comparan sus precios. Esto evita
  una segmentación circular.
- **k = 3 por silueta:** es el máximo (≈0.195–0.197), aunque las diferencias con otros
  valores son pequeñas. Se elige por parsimonia e interpretabilidad, y se advierte que
  la separación es moderada.

## 9. Limitaciones

- Corte transversal: no hay serie de tiempo ni estacionalidad.
- Precio anunciado, no precio efectivamente pagado.
- Variables omitidas: amenidades, ubicación fina, calidad, competencia local.
- Varios anuncios pueden pertenecer al mismo anfitrión; la independencia entre
  observaciones no está garantizada.
- Airbnb no representa todo el mercado de hospedaje.
- Los segmentos son descriptivos y se traslapan; no son categorías naturales exactas.
- Los resultados son asociativos, no causales.

## 10. Despliegue en Streamlit Community Cloud

1. Repositorio público: <https://github.com/Tukan08/airbnb-cdmx-inc2505>.
2. App publicada: <https://proyectofina.streamlit.app/> (branch `main`, archivo
   `app.py`, Python 3.12).
3. Streamlit Community Cloud redespliega automáticamente cada push a `main`. Si hiciera
   falta, entrar a <https://share.streamlit.io>, abrir la app y usar **Reboot app**.
4. Enlace directo de despliegue para una copia:
   <https://share.streamlit.io/deploy?repository=Tukan08/airbnb-cdmx-inc2505&branch=main&mainModule=app.py>
5. Después de cada cambio, abrir la pestaña 7 y comprobar que aparecen las 30,468 filas y
   el botón de descarga.

## 11. Guion de exposición (6–7 minutos)

1. **Situación y pregunta (0:00–0:45).** Abrir la pestaña 1. Explicar que un anfitrión
   nuevo debe decidir tipo, zona y precio; el dataset permite responderlo con 30,468
   anuncios. Mencionar la fuente y el protocolo ético: sin nombres, coordenadas
   redondeadas, resultados agregados.
2. **Exploración (0:45–2:00).** Pestaña 2. Mostrar que la mediana es $1,500 pero la media
   es $2,039: cola derecha. Aplicar un filtro (por ejemplo, Cuauhtémoc y cuarto privado)
   y mostrar cómo cambian los KPIs. Explicar Tukey: 2,103 atípicos en la cola alta.
   Comparar por alcaldía: Miguel Hidalgo $1,880 vs Tláhuac $644.
3. **Limpieza (2:00–3:00).** Pestaña 3. Señalar faltantes, imputación por mediana, cero
   con significado y winsorización P1–P99. Mostrar la tabla de impacto: la correlación
   pasa de 0.10 a 0.53; la media baja y la mediana se mantiene. Mencionar que el precio
   faltante se elimina porque es la variable objetivo.
4. **Inferencia (3:00–4:15).** Pestaña 4. Leer la hipótesis, la diferencia de $1,229,
   el IC 95% ($1,188–$1,269), p < 0.001 y d = 0.65. Luego la regresión: +$442 por
   huésped, r = 0.535, R² = 28.6%. Abrir supuestos: heterocedasticidad, colas no
   normales, dependencia entre anuncios y correlación ≠ causalidad.
5. **Segmentos (4:15–5:30).** Pestaña 5. Mostrar la silueta y explicar por qué k = 3.
   Describir los tres segmentos y una acción distinta para cada uno. Aclarar que la
   silueta ≈ 0.20 indica traslape y que los segmentos son una herramienta descriptiva.
6. **Cierre (5:30–6:30).** Pestaña 6: resumir la recomendación por presupuesto y usar la
   calculadora con una capacidad de 2–4 huéspedes en Cuauhtémoc. Pestaña 7: mostrar la
   tabla completa, buscar “Cuauhtémoc” y señalar la descarga anonimizada. Terminar con las
   limitaciones y el siguiente paso (calendario, amenidades, serie de tiempo).

### Preguntas probables y respuestas breves

- **¿Por qué no imputaste el precio?** Porque es la variable objetivo; imputar 6.9%
  introduciría el resultado que se quiere explicar. Sí se imputan predictores.
- **¿Por qué elegiste k = 3 si la silueta es baja?** Es el máximo de la curva; las
  diferencias con otros k son pequeñas. Se elige por interpretabilidad y se reporta la
  debilidad de la separación en lugar de ocultarla.
- **¿Por qué no usaste el precio en K-means?** Para que los segmentos describan la
  oferta y luego comparar precios, evitando agrupar simplemente por precio.
- **¿La capacidad causa el precio?** No. La regresión es asociativa; faltan amenidades,
  temporada y ubicación fina.
- **¿Por qué P1–P99 y no eliminar todos los outliers de Tukey?** Porque muchos valores
  altos son anuncios legítimos de lujo; winsorizar las colas extremas reduce su
  influencia sin borrar información. La mediana se mantiene.
- **¿Qué riesgo ético tiene?** El dataset original incluye nombres y coordenadas; se
  eliminaron identificadores y se redondearon coordenadas. No se perfilan personas y
  los resultados son agregados.
- **¿Dónde se ven todos los datos?** En la pestaña 7, con búsqueda, paginación y descarga
  del CSV anonimizado de 17 columnas.
- **¿Se pueden identificar anfitriones?** No. No hay nombres, IDs, licencias, URL ni
  texto libre, y las coordenadas están redondeadas a 3 decimales.

## Créditos

Datos: Inside Airbnb, Ciudad de México, corte 2026-09-23. Proyecto académico para
INC-2505 Análisis y exploración de datos. Uso educativo con atribución a la fuente.
