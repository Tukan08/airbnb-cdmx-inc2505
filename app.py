from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from scipy import stats

import analysis as an

st.set_page_config(
    page_title="Airbnb CDMX · Proyecto final INC-2505",
    layout="wide",
    initial_sidebar_state="expanded",
)

px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = [
    "#e05257",
    "#4f7cac",
    "#f2a65a",
    "#5b8c5a",
    "#8c6bb1",
    "#d9a441",
    "#6c8ebf",
    "#b85c5c",
]

st.markdown(
    """
    <style>
    .block-container {max-width: 1180px; padding-top: 1.2rem; padding-bottom: 2.5rem;}
    h1, h2, h3 {letter-spacing: -0.02em;}
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #ececec;
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 2px 10px rgba(0,0,0,0.03);
    }
    [data-testid="stMetricLabel"] {color: #555;}
    .hero {
        background: linear-gradient(120deg, #fff5f5 0%, #ffffff 55%, #f7f9fc 100%);
        border: 1px solid #f0e3e3;
        border-radius: 18px;
        padding: 26px 30px;
        margin-bottom: 18px;
    }
    .hero h1 {margin: 0 0 8px 0; font-size: 2.25rem; color: #202020;}
    .hero p {margin: 0; color: #555; font-size: 1.02rem; max-width: 980px;}
    .eyebrow {
        color: #d94b51;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        font-size: 0.72rem;
        margin-bottom: 8px;
    }
    .callout {
        background: #fff7f0;
        border-left: 4px solid #f28b45;
        border-radius: 10px;
        padding: 14px 18px;
        margin: 10px 0;
    }
    .callout-blue {
        background: #f2f7ff;
        border-left: 4px solid #4f7cac;
        border-radius: 10px;
        padding: 14px 18px;
        margin: 10px 0;
    }
    .segment-card {
        border: 1px solid #ececec;
        border-radius: 14px;
        padding: 16px 18px;
        background: #ffffff;
        height: 100%;
        margin-bottom: 12px;
    }
    .segment-card h4 {margin: 2px 0 6px 0; font-size: 1.05rem;}
    .segment-card p {color: #444; font-size: 0.92rem; margin: 4px 0;}
    .tag {
        display: inline-block;
        background: #fff0f0;
        color: #c93a3f;
        border-radius: 999px;
        padding: 3px 10px;
        font-size: 0.72rem;
        font-weight: 600;
        margin-bottom: 4px;
    }
    .small-note {color: #666; font-size: 0.85rem;}
    footer {visibility: hidden;}
    </style>
    """,
    unsafe_allow_html=True,
)


def dinero(valor):
    return f"${valor:,.0f}"


def porcentaje(valor, decimales=1):
    return f"{valor:.{decimales}%}"


def valor_p(p):
    return "< 0.001" if p < 0.001 else f"{p:.4f}"


def formatear_dinero(df, columnas):
    df = df.copy()
    for columna in columnas:
        df[columna] = df[columna].map(
            lambda valor: f"${valor:,.0f}" if pd.notna(valor) else "—"
        )
    return df


def formatear_decimales(df, columnas, decimales=2):
    df = df.copy()
    for columna in columnas:
        df[columna] = df[columna].map(
            lambda valor: f"{valor:,.{decimales}f}" if pd.notna(valor) else "—"
        )
    return df


def formatear_porcentaje(df, columnas, decimales=1):
    df = df.copy()
    for columna in columnas:
        df[columna] = df[columna].map(
            lambda valor: f"{valor:.{decimales}%}" if pd.notna(valor) else "—"
        )
    return df


@st.cache_data(show_spinner="Cargando datos y aplicando el protocolo de limpieza...")
def cargar_pipeline():
    crudo = an.cargar_datos()
    limpio = an.limpiar_datos(crudo)
    return crudo, limpio


@st.cache_data(show_spinner="Calculando prueba t...")
def resultado_t():
    return an.prueba_t(
        limpio["modelo"],
        "tipo_cuarto",
        an.GRUPO_COMPLETO,
        an.GRUPO_PRIVADO,
    )


@st.cache_data(show_spinner="Ajustando regresión lineal...")
def resultado_regresion():
    return an.regresion_lineal(limpio["modelo"])


@st.cache_data(show_spinner="Evaluando la silueta para k=2 a 8...")
def resultado_siluetas():
    return an.escanear_siluetas(limpio["modelo"])


@st.cache_data(show_spinner="Ajustando K-means y perfilando segmentos...")
def resultado_segmentos(k):
    return an.ajustar_segmentos(limpio["modelo"], k)


crudo, limpio = cargar_pipeline()
modelo = limpio["modelo"]

with st.sidebar:
    st.markdown("### Filtros de exploración")
    st.caption(
        "Aplican a la pestaña 2. La inferencia y la segmentación usan todos los datos "
        "limpios para conservar potencia estadística."
    )
    opciones_alcaldia = sorted(crudo["alcaldia"].unique())
    alcaldias = st.multiselect(
        "Alcaldía", opciones_alcaldia, default=opciones_alcaldia
    )
    if not alcaldias:
        alcaldias = opciones_alcaldia
        st.caption("Sin selección: se usan todas las alcaldías.")
    opciones_tipo = sorted(crudo["tipo_cuarto"].unique())
    tipos = st.multiselect("Tipo de cuarto", opciones_tipo, default=opciones_tipo)
    if not tipos:
        tipos = opciones_tipo
        st.caption("Sin selección: se usan todos los tipos.")
    rango_precio = st.selectbox(
        "Rango de precio por noche",
        ["Todos", "Hasta $1,500", "$1,500 – $3,000", "Más de $3,000"],
        index=0,
    )
    st.divider()
    st.markdown("**Fuente de datos**")
    st.caption(
        "Inside Airbnb · Ciudad de México · corte 2026-09-23. Datos públicos; "
        "coordenadas redondeadas y sin identificadores de anfitriones."
    )
    st.markdown("[insideairbnb.com/get-the-data](https://insideairbnb.com/get-the-data/)")
    st.divider()
    st.caption("Proyecto final · INC-2505 Análisis y exploración de datos")

st.markdown(
    """
    <div class="hero">
        <div class="eyebrow">Proyecto final · INC-2505 · Análisis y exploración de datos</div>
        <h1>Airbnb en CDMX: ¿dónde y qué conviene ofrecer?</h1>
        <p>Un análisis de 30,468 anuncios para decidir tipo de alojamiento, zona y precio
        con evidencia: estadística descriptiva, limpieza, inferencia, segmentación y un
        tablero interactivo.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
    [
        "1 · Situación y datos",
        "2 · Exploración",
        "3 · Limpieza",
        "4 · Inferencia",
        "5 · Segmentos",
        "6 · Recomendaciones",
        "7 · Datos completos",
    ]
)

with tab1:
    st.subheader("La decisión que guía el proyecto")
    columna_izquierda, columna_derecha = st.columns([1.4, 1])
    with columna_izquierda:
        st.markdown(
            """
Un anfitrión que evalúa entrar al mercado de rentas de corta estancia en la Ciudad
de México debe decidir **qué tipo de alojamiento ofrecer, en qué alcaldía ubicarlo y
a qué precio por noche**. La oferta es heterogénea: la capacidad, el tipo de espacio,
la zona y la actividad del anuncio se combinan de formas distintas.

**Pregunta de decisión:** ¿qué combinación de tipo de alojamiento, capacidad y
alcaldía ofrece una posición competitiva en el mercado de Airbnb de la CDMX, y qué
segmentos de oferta permiten fijar una estrategia de precio diferenciada?
"""
        )
    with columna_derecha:
        st.markdown(
            """
<div class="callout">
<strong>Por qué este dataset responde la pregunta</strong><br>
Contiene el precio anunciado, el tipo de espacio, la capacidad, la ubicación y la
actividad de cada anuncio. Permite comparar subgrupos, estimar relaciones y construir
segmentos accionables sin salir de la unidad de análisis que toma la decisión: el anuncio.
</div>
""",
            unsafe_allow_html=True,
        )

    metrica1, metrica2, metrica3, metrica4 = st.columns(4)
    metrica1.metric("Anuncios en el corte", f"{len(crudo):,}")
    metrica2.metric("Con precio registrado", f"{len(modelo):,}")
    metrica3.metric("Alcaldías", f"{crudo['alcaldia'].nunique()}")
    metrica4.metric("Mediana del precio", dinero(modelo[an.PRECIO_LIMPIO].median()))
    st.caption(
        "Precio en pesos mexicanos por noche, tal como se anuncia en la plataforma. "
        "La mediana usa el precio winsorizado P1–P99."
    )

    st.subheader("Dataset y diccionario de datos")
    columna_fuente, columna_diccionario = st.columns([1, 1.55])
    with columna_fuente:
        st.markdown(
            """
**Fuente:** Inside Airbnb, corte del 23 de septiembre de 2026 para la Ciudad de México.

**Unidad de análisis:** anuncio activo en Airbnb.

**Cobertura:** 16 alcaldías y 4 tipos de cuarto.

**Variables:** 17 de las 90 originales, tras aplicar minimización de datos.

**Uso:** académico, con atribución a la fuente.
"""
        )
        st.markdown("[Metodología de Inside Airbnb](https://insideairbnb.com/get-the-data/)")
    with columna_diccionario:
        diccionario = pd.DataFrame(
            [
                ("alcaldia", "Categórica", "Alcaldía del anuncio", "Comparación territorial"),
                ("latitud / longitud", "Numérica", "Coordenadas redondeadas a 3 decimales", "Mapa contextual"),
                ("tipo_cuarto", "Categórica", "Espacio ofrecido: completo, privado, compartido u hotel", "Comparación principal"),
                ("tipo_propiedad", "Categórica", "Tipo de propiedad reportado por Airbnb", "Perfil del anuncio"),
                ("capacidad", "Numérica", "Huéspedes máximos", "Regresión y segmentación"),
                ("recamaras / camas", "Numérica", "Recámaras y camas declaradas", "Segmentación"),
                ("precio", "Texto", "Precio por noche en MXN con formato $ y comas", "Variable objetivo; se limpia"),
                ("noches_minimas / maximas", "Numérica", "Restricciones de estancia", "Segmentación"),
                ("disponibilidad_365", "Numérica", "Días disponibles al año", "Actividad del anuncio"),
                ("num_resenas", "Numérica", "Reseñas acumuladas", "Experiencia"),
                ("calificacion", "Numérica", "Calificación promedio de 0 a 5", "Calidad percibida"),
                ("resenas_por_mes", "Numérica", "Reseñas por mes", "Actividad reciente"),
                ("anuncios_por_anfitrion", "Numérica", "Anuncios del mismo anfitrión", "Profesionalización"),
                ("superanfitrion", "Categórica", "Estatus Superhost de Airbnb", "Comparación de subgrupos"),
            ],
            columns=["Variable", "Tipo", "Descripción", "Uso"],
        )
        st.dataframe(diccionario, hide_index=True, height=430)

    with st.expander("Protocolo de manejo ético y privacidad", expanded=False):
        st.markdown(
            """
- **Minimización:** se excluyeron `host_id`, `host_name`, `host_profile_id` y
  `license`; el archivo del proyecto no contiene identificadores de personas.
- **Coordenadas:** se redondearon a 3 decimales (≈110 m) para reducir el riesgo de
  reidentificación; no se muestran direcciones exactas.
- **Agregación:** los resultados se presentan por alcaldía, tipo de cuarto o segmento.
  Los anuncios individuales solo aparecen como ejemplos sin identificadores.
- **Riesgo:** los datos provienen de un raspado público de Airbnb; pueden estar
  desactualizados, duplicados o incompletos. No representan todas las formas de
  hospedaje ni los precios efectivamente transaccionados.
- **Límites:** no se intenta reidentificar anfitriones ni inferir información personal;
  el uso es académico y se cita la fuente.
"""
        )

    st.subheader("Cobertura y contexto")
    mapa_base = modelo.sample(min(4000, len(modelo)), random_state=an.SEMILLA)
    figura_mapa = px.scatter(
        mapa_base,
        x="longitud",
        y="latitud",
        color=an.PRECIO_LIMPIO,
        size="capacidad",
        size_max=12,
        color_continuous_scale="OrRd",
        range_color=(305, 6000),
        hover_name="alcaldia",
        hover_data={
            "tipo_cuarto": True,
            "capacidad": True,
            an.PRECIO_LIMPIO: ":.0f",
            "latitud": False,
            "longitud": False,
        },
        labels={
            "longitud": "Longitud",
            "latitud": "Latitud",
            an.PRECIO_LIMPIO: "Precio (MXN)",
            "tipo_cuarto": "Tipo de cuarto",
            "capacidad": "Capacidad",
        },
        title="Distribución geográfica de los anuncios",
        height=540,
    )
    figura_mapa.update_xaxes(range=[-99.37, -98.95])
    figura_mapa.update_yaxes(range=[19.15, 19.58], scaleanchor="x", scaleratio=1)
    figura_mapa.update_layout(
        margin=dict(t=50),
        coloraxis_colorbar=dict(title="MXN"),
    )
    st.plotly_chart(figura_mapa)
    st.caption(
        "Cada punto es un anuncio con coordenadas redondeadas a 3 decimales. El tamaño "
        "representa la capacidad y el color el precio (limitado a $6,000 para legibilidad); "
        "no se muestran anfitriones ni direcciones exactas."
    )

    st.subheader("Vista previa de los datos anonimizados")
    columnas_vista = [
        "alcaldia",
        "tipo_cuarto",
        "tipo_propiedad",
        "capacidad",
        "recamaras",
        "camas",
        "precio",
        "calificacion",
        "superanfitrion",
    ]
    st.dataframe(
        limpio["df"][columnas_vista].sample(8, random_state=an.SEMILLA),
        hide_index=True,
    )
    st.caption(
        "Se muestran ocho anuncios de ejemplo; las variables de anfitrión y licencia no "
        "forman parte del conjunto de datos del proyecto. La tabla completa, con búsqueda "
        "y descarga, está en la pestaña 7."
    )

with tab2:
    st.subheader("Estadística descriptiva y exploración")
    st.caption("Los filtros de la barra lateral se aplican a esta pestaña.")
    base = limpio["df"].dropna(subset=[an.PRECIO_LIMPIO])
    base = base[
        base["alcaldia"].isin(alcaldias) & base["tipo_cuarto"].isin(tipos)
    ].copy()
    if rango_precio == "Hasta $1,500":
        base = base[base[an.PRECIO_LIMPIO] <= 1500]
    elif rango_precio == "$1,500 – $3,000":
        base = base[base[an.PRECIO_LIMPIO].between(1500, 3000)]
    elif rango_precio == "Más de $3,000":
        base = base[base[an.PRECIO_LIMPIO] > 3000]

    if base.empty:
        st.warning(
            "No hay anuncios con esa combinación de filtros. Ajusta la alcaldía, el tipo "
            "de cuarto o el rango de precio."
        )
    else:
        resumen = an.resumen_descriptivo(base[an.PRECIO_LIMPIO])
        tukey = an.regla_tukey(base[an.PRECIO_LIMPIO])
        metrica1, metrica2, metrica3, metrica4, metrica5 = st.columns(5)
        metrica1.metric("Anuncios filtrados", f"{resumen['n']:,}")
        metrica2.metric("Media", dinero(resumen["media"]))
        metrica3.metric("Mediana", dinero(resumen["mediana"]))
        metrica4.metric("Desviación estándar", dinero(resumen["desviacion"]))
        metrica5.metric("Rango", dinero(resumen["rango"]))
        st.caption(
            "La media supera a la mediana cuando hay precios altos que estiran la cola "
            "derecha. Para fijar un precio de referencia, la mediana es más robusta."
        )

        columna_hist, columna_caja = st.columns(2)
        limite_visual = float(base[an.PRECIO_LIMPIO].quantile(0.99))
        with columna_hist:
            figura_hist = px.histogram(
                base,
                x=an.PRECIO_LIMPIO,
                nbins=55,
                labels={an.PRECIO_LIMPIO: "Precio por noche (MXN)"},
                title="Distribución del precio",
            )
            figura_hist.add_vline(
                x=resumen["media"],
                line_dash="dash",
                line_color="#4f7cac",
                annotation_text="Media",
                annotation_position="top right",
            )
            figura_hist.add_vline(
                x=resumen["mediana"],
                line_dash="dot",
                line_color="#e05257",
                annotation_text="Mediana",
                annotation_position="top left",
            )
            figura_hist.update_xaxes(range=[0, limite_visual])
            figura_hist.update_layout(
                yaxis_title="Anuncios", showlegend=False, margin=dict(t=50)
            )
            st.plotly_chart(figura_hist)
        with columna_caja:
            figura_caja = px.box(
                base,
                y=an.PRECIO_LIMPIO,
                points="outliers",
                labels={an.PRECIO_LIMPIO: "Precio por noche (MXN)"},
                title="Diagrama de caja y valores atípicos",
            )
            figura_caja.update_yaxes(range=[0, limite_visual])
            figura_caja.update_layout(
                xaxis_title="", showlegend=False, margin=dict(t=50)
            )
            st.plotly_chart(figura_caja)
        st.caption(
            f"El eje se limita al percentil 99 (${limite_visual:,.0f}) para apreciar la "
            "masa de datos; los valores superiores se conservan en la tabla de atípicos."
        )

        st.markdown("#### Regla de Tukey (IQR)")
        columna_tukey1, columna_tukey2, columna_tukey3, columna_tukey4 = st.columns(4)
        columna_tukey1.metric("Q1", dinero(tukey["q1"]))
        columna_tukey2.metric("Q3", dinero(tukey["q3"]))
        columna_tukey3.metric("IQR", dinero(tukey["iqr"]))
        columna_tukey4.metric(
            "Atípicos", f"{tukey['n_atipicos']:,} ({porcentaje(tukey['porcentaje'])})"
        )
        if tukey["limite_inferior"] < 0:
            nota_limites = (
                "El límite inferior calculado es negativo, así que en la práctica no hay "
                "precios anormalmente bajos; los atípicos se concentran en la cola alta, "
                "propios de alojamientos grandes o de lujo."
            )
        else:
            nota_limites = (
                "Hay anuncios por debajo del límite inferior y por encima del superior; "
                "ambos extremos se documentan sin eliminarlos del análisis."
            )
        st.markdown(
            f"""
<div class="callout">
<strong>Lectura de la regla.</strong> Los límites de Tukey son
{dinero(tukey['limite_inferior'])} y {dinero(tukey['limite_superior'])}. Un anuncio
fuera de ese rango es atípico para esta muestra. {nota_limites}
</div>
""",
            unsafe_allow_html=True,
        )

        atipicos = base[
            (base[an.PRECIO_LIMPIO] < tukey["limite_inferior"])
            | (base[an.PRECIO_LIMPIO] > tukey["limite_superior"])
        ].sort_values(an.PRECIO_CRUDO, ascending=False)
        if not atipicos.empty:
            tabla_atipicos = atipicos.head(8)[
                ["alcaldia", "tipo_cuarto", "tipo_propiedad", "capacidad", an.PRECIO_CRUDO]
            ].rename(
                columns={
                    "alcaldia": "Alcaldía",
                    "tipo_cuarto": "Tipo de cuarto",
                    "tipo_propiedad": "Tipo de propiedad",
                    "capacidad": "Capacidad",
                    an.PRECIO_CRUDO: "Precio original",
                }
            )
            tabla_atipicos = formatear_dinero(tabla_atipicos, ["Precio original"])
            st.markdown("**Ejemplos de anuncios atípicos (sin identificadores)**")
            st.dataframe(tabla_atipicos, hide_index=True)
            st.caption(
                "La detección usa la regla de Tukey; la tabla muestra el precio original "
                "antes de la winsorización para que se aprecie la magnitud de la anomalía."
            )

        st.markdown("#### Comparación entre subgrupos")
        grupo_visible = st.selectbox(
            "Comparar la distribución por",
            ["Alcaldía", "Tipo de cuarto", "Superanfitrión"],
        )
        mapa_grupo = {
            "Alcaldía": "alcaldia",
            "Tipo de cuarto": "tipo_cuarto",
            "Superanfitrión": "superanfitrion",
        }
        columna_grupo = mapa_grupo[grupo_visible]
        tabla_grupo = an.comparar_grupos(base, columna_grupo)
        orden = tabla_grupo[columna_grupo].tolist()
        figura_grupo = px.box(
            base,
            x=an.PRECIO_LIMPIO,
            y=columna_grupo,
            orientation="h",
            color=columna_grupo,
            points="outliers",
            category_orders={columna_grupo: orden},
            labels={
                an.PRECIO_LIMPIO: "Precio por noche (MXN)",
                columna_grupo: grupo_visible,
            },
            height=max(380, 34 * len(tabla_grupo)),
            title=f"Precio por noche según {grupo_visible.lower()}",
        )
        figura_grupo.update_xaxes(range=[0, limite_visual])
        figura_grupo.update_layout(showlegend=False, margin=dict(t=50))
        st.plotly_chart(figura_grupo)

        tabla_grupo_visible = tabla_grupo.rename(
            columns={
                columna_grupo: grupo_visible,
                "n": "Anuncios",
                "media": "Media",
                "mediana": "Mediana",
                "desviacion": "Desv. estándar",
                "q1": "Q1",
                "q3": "Q3",
            }
        )
        tabla_grupo_visible = formatear_dinero(
            tabla_grupo_visible, ["Media", "Mediana", "Desv. estándar", "Q1", "Q3"]
        )
        st.dataframe(tabla_grupo_visible, hide_index=True)

        if len(tabla_grupo) >= 2:
            mayor = tabla_grupo.iloc[0]
            menor = tabla_grupo.iloc[-1]
            razon = (
                mayor["mediana"] / menor["mediana"]
                if menor["mediana"] > 0
                else float("nan")
            )
            st.markdown(
                f"""
<div class="callout-blue">
<strong>Conclusión accionable.</strong> La mediana más alta está en
<strong>{mayor[columna_grupo]}</strong> ({dinero(mayor['mediana'])}) y la más baja en
<strong>{menor[columna_grupo]}</strong> ({dinero(menor['mediana'])}): la primera es
{razon:.1f} veces la segunda. La comparación por {grupo_visible.lower()} muestra
diferencias claras de precio; un anfitrión nuevo debe elegir primero el subgrupo donde
puede competir y después fijar el precio, no al revés.
</div>
""",
                unsafe_allow_html=True,
            )

with tab3:
    st.subheader("Preparación y limpieza de datos")
    st.markdown(
        """
La limpieza se diseñó para resolver problemas reales del archivo, no para maquillar los
resultados. Se aplican tres técnicas: **imputación por mediana**, **capping por
winsorización** y **estandarización z-score**. También se documenta qué se elimina y por qué.
"""
    )
    columna_faltantes, columna_tecnicas = st.columns([1, 1.4])
    with columna_faltantes:
        st.markdown("**Faltantes detectados**")
        tabla_faltantes = an.tabla_faltantes(crudo)
        tabla_faltantes_visible = formatear_porcentaje(
            tabla_faltantes, ["Porcentaje"]
        )
        st.dataframe(
            tabla_faltantes_visible, hide_index=True
        )
        st.caption(
            "Además, las columnas originales `bathrooms` y `license` se excluyeron porque "
            "estaban 100% vacías. El precio faltante no se imputa: es la variable objetivo."
        )
    with columna_tecnicas:
        st.markdown(
            """
<div class="callout">
<strong>Decisiones de limpieza y su justificación</strong>
<ul>
<li><strong>Mediana en camas, recámaras y calificación:</strong> hay pocos faltantes y la
mediana resiste los valores extremos; imputar con la media distorsionaría el perfil típico.</li>
<li><strong>Cero con significado en reseñas por mes:</strong> un faltante aquí significa
que el anuncio no tiene reseñas recientes, no que el valor sea desconocido.</li>
<li><strong>Winsorización del precio en P1–P99:</strong> se recortan las colas más extremas
sin borrar anuncios legítimos. La regla de Tukey detecta 2,103 atípicos (7.4%), pero no
todos son errores: muchos son alojamientos grandes o de lujo.</li>
<li><strong>Eliminación de precio faltante:</strong> imputar 6.9% de la variable objetivo
fabricaría el resultado que se quiere explicar.</li>
<li><strong>Estandarización z-score:</strong> solo para K-means, porque las distancias
euclidianas exigen que las variables estén en la misma escala.</li>
</ul>
</div>
""",
            unsafe_allow_html=True,
        )

    metrica1, metrica2, metrica3, metrica4 = st.columns(4)
    metrica1.metric("Precio sin dato", f"{limpio['n_precio_faltante']:,}")
    metrica2.metric("Precio en colas recortadas", f"{limpio['n_capped']:,}")
    metrica3.metric(
        "Límite inferior P1", dinero(limpio["limites_precio"][0])
    )
    metrica4.metric(
        "Límite superior P99", dinero(limpio["limites_precio"][1])
    )

    st.markdown("#### Antes y después de la limpieza")
    tabla_antes_despues = an.tabla_antes_despues(crudo, limpio)
    tabla_precio = tabla_antes_despues[
        tabla_antes_despues["Variable"] == "Precio por noche"
    ].rename(
        columns={
            "Variable": "Variable",
            "Faltantes": "Faltantes",
            "Tratamiento": "Tratamiento",
            "Media antes": "Media antes",
            "Media después": "Media después",
            "Mediana antes": "Mediana antes",
            "Mediana después": "Mediana después",
            "Desv. antes": "Desv. antes",
            "Desv. después": "Desv. después",
        }
    )
    tabla_precio = formatear_dinero(
        tabla_precio,
        [
            "Media antes",
            "Media después",
            "Mediana antes",
            "Mediana después",
            "Desv. antes",
            "Desv. después",
        ],
    )
    st.dataframe(tabla_precio, hide_index=True)

    columnas_imputadas = [
        "Variable",
        "Faltantes",
        "Tratamiento",
        "Media antes",
        "Media después",
        "Mediana antes",
        "Mediana después",
        "Desv. antes",
        "Desv. después",
    ]
    tabla_otras = tabla_antes_despues[
        tabla_antes_despues["Variable"] != "Precio por noche"
    ][columnas_imputadas]
    tabla_otras = formatear_decimales(
        tabla_otras,
        [
            "Media antes",
            "Media después",
            "Mediana antes",
            "Mediana después",
            "Desv. antes",
            "Desv. después",
        ],
        decimales=2,
    )
    st.markdown("**Variables imputadas o con tratamiento especial**")
    st.dataframe(tabla_otras, hide_index=True)

    columna_antes, columna_despues = st.columns(2)
    with columna_antes:
        antes_visual = limpio["df"][
            limpio["df"][an.PRECIO_CRUDO].between(0, 10000)
        ]
        figura_antes = px.histogram(
            antes_visual,
            x=an.PRECIO_CRUDO,
            nbins=70,
            range_x=[0, 10000],
            labels={an.PRECIO_CRUDO: "Precio por noche (MXN)"},
            title="Antes: precio crudo",
        )
        figura_antes.update_layout(
            yaxis_title="Anuncios", showlegend=False, margin=dict(t=50)
        )
        st.plotly_chart(figura_antes)
    with columna_despues:
        figura_despues = px.histogram(
            limpio["df"],
            x=an.PRECIO_LIMPIO,
            nbins=70,
            range_x=[0, 10000],
            labels={an.PRECIO_LIMPIO: "Precio por noche (MXN)"},
            title="Después: precio winsorizado",
        )
        figura_despues.update_layout(
            yaxis_title="Anuncios", showlegend=False, margin=dict(t=50)
        )
        st.plotly_chart(figura_despues)
    st.caption(
        "El eje horizontal se limita a $10,000 en ambas gráficas para comparar la forma "
        "de las distribuciones; los valores extremos se reflejan en la tabla anterior."
    )

    st.markdown("#### Cómo cambia el resultado")
    impacto = an.tabla_impacto_limpieza(limpio)
    impacto_visible = impacto.copy()
    impacto_visible["Datos crudos"] = [
        dinero(valor)
        if ("Media" in indicador or "Diferencia" in indicador)
        else f"{valor:.3f}"
        for indicador, valor in zip(impacto["Indicador"], impacto["Datos crudos"])
    ]
    impacto_visible["Datos limpios"] = [
        dinero(valor)
        if ("Media" in indicador or "Diferencia" in indicador)
        else f"{valor:.3f}"
        for indicador, valor in zip(impacto["Indicador"], impacto["Datos limpios"])
    ]
    st.dataframe(impacto_visible, hide_index=True)
    st.markdown(
        """
<div class="callout">
<strong>La limpieza no es cosmética.</strong> La media del precio baja de forma notable
al recortar las colas extremas, mientras la mediana se mantiene estable. Además, la
correlación entre capacidad y precio pasa de ser casi inexistente con datos crudos a
moderada con datos limpios: los valores atípicos estaban ocultando la relación real.
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown("#### Estandarización z-score")
    columna_z1, columna_z2 = st.columns([1, 1.3])
    capacidad = modelo["capacidad"]
    media_capacidad = float(capacidad.mean())
    desviacion_capacidad = float(capacidad.std())
    z_capacidad = (capacidad - media_capacidad) / desviacion_capacidad
    with columna_z1:
        st.markdown(
            r"""
La fórmula aplicada es

$$z = \frac{x - \mu}{\sigma}$$

Cada variable de segmentación se centra en media cero y se escala a desviación estándar
uno. Sin esto, una variable con valores de cientos (reseñas) dominaría sobre otra con
valores de 1 a 10 (recámaras).
"""
        )
        media_z = float(z_capacidad.mean())
        st.metric(
            "Media de z",
            "≈ 0.000" if abs(media_z) < 1e-9 else f"{media_z:.3f}",
        )
        st.metric("Desviación de z", f"{float(z_capacidad.std()):.3f}")
    with columna_z2:
        ejemplo_z = modelo[["capacidad", "tipo_cuarto"]].head(6).copy()
        ejemplo_z["z_capacidad"] = (
            ejemplo_z["capacidad"] - media_capacidad
        ) / desviacion_capacidad
        ejemplo_z = ejemplo_z.rename(
            columns={
                "capacidad": "Capacidad original",
                "tipo_cuarto": "Tipo de cuarto",
                "z_capacidad": "Capacidad estandarizada",
            }
        )
        ejemplo_z["Capacidad estandarizada"] = ejemplo_z[
            "Capacidad estandarizada"
        ].map(lambda valor: f"{valor:+.2f}")
        st.dataframe(ejemplo_z, hide_index=True)
        st.caption(
            "Ejemplo ilustrativo con la variable capacidad. En K-means se estandarizan "
            "todas las variables de la matriz de segmentación."
        )

with tab4:
    st.subheader("Análisis inferencial")
    st.markdown(
        """
Se contrastan dos preguntas con evidencia estadística: si el precio medio difiere entre
alojamientos completos y cuartos privados, y cuánto se asocia la capacidad con el precio.
Los resultados son asociativos, no causales.
"""
    )

    t = resultado_t()
    st.markdown("#### Prueba t de Student para dos grupos")
    st.markdown(
        r"""
**Hipótesis nula ($H_0$):** el precio medio por noche de los alojamientos completos es
igual al de los cuartos privados.

**Hipótesis alternativa ($H_1$):** los precios medios son distintos.

Se usa la prueba t de Welch, que no supone varianzas iguales, con un intervalo de
confianza del 95% para la diferencia de medias.
"""
    )
    metrica1, metrica2, metrica3, metrica4, metrica5 = st.columns(5)
    metrica1.metric("Diferencia de medias", dinero(t["diferencia"]))
    metrica2.metric("IC 95% inferior", dinero(t["intervalo"][0]))
    metrica3.metric("IC 95% superior", dinero(t["intervalo"][1]))
    metrica4.metric("Valor p", valor_p(t["p"]))
    metrica5.metric("d de Cohen", f"{t['d_cohen']:.2f}")

    columna_t_izq, columna_t_der = st.columns([1, 1.25])
    with columna_t_izq:
        st.markdown(
            f"""
**Alojamiento completo:** {t['n1']:,} anuncios, media {dinero(t['media1'])},
mediana {dinero(t['mediana1'])}.

**Cuarto privado:** {t['n2']:,} anuncios, media {dinero(t['media2'])},
mediana {dinero(t['mediana2'])}.

**Estadístico t:** {t['t']:.2f} con {t['gl']:,.0f} grados de libertad aproximados.
"""
        )
        st.markdown(
            f"""
<div class="callout-blue">
<strong>Interpretación.</strong> El intervalo del 95% para la diferencia es
{dinero(t['intervalo'][0])} a {dinero(t['intervalo'][1])} y no incluye cero; el valor p
es {valor_p(t['p'])}. Se rechaza la igualdad de medias: los alojamientos completos se
anuncian, en promedio, {dinero(t['diferencia'])} más caros por noche que los cuartos
privados. El tamaño del efecto es moderado (d = {t['d_cohen']:.2f}).
</div>
""",
            unsafe_allow_html=True,
        )
        with st.expander("Robustez: prueba t sobre el logaritmo del precio"):
            st.markdown(
                f"""
Como el precio tiene cola derecha, se repite la comparación en escala logarítmica. La
razón de medias geométricas es {t['razon']:.2f} (IC 95%:
{t['razon_intervalo'][0]:.2f} a {t['razon_intervalo'][1]:.2f}) y el valor p es
{valor_p(t['p_log'])}. La dirección y la conclusión se mantienen.
"""
            )
    with columna_t_der:
        grupos_t = modelo[
            modelo["tipo_cuarto"].isin([an.GRUPO_COMPLETO, an.GRUPO_PRIVADO])
        ]
        figura_t = px.box(
            grupos_t,
            x="tipo_cuarto",
            y=an.PRECIO_LIMPIO,
            color="tipo_cuarto",
            points=False,
            labels={
                "tipo_cuarto": "Tipo de cuarto",
                an.PRECIO_LIMPIO: "Precio por noche (MXN)",
            },
            title="Precio por tipo de cuarto",
        )
        figura_t.update_yaxes(range=[0, 8000])
        figura_t.update_layout(showlegend=False, margin=dict(t=50))
        st.plotly_chart(figura_t)
        st.caption(
            "El eje se limita a $8,000 para comparar las cajas; la prueba usa todos los "
            "datos limpios."
        )

    st.divider()
    reg = resultado_regresion()
    st.markdown("#### Regresión lineal simple y correlación de Pearson")
    st.markdown(
        """
**Modelo:** precio por noche en función de la capacidad del alojamiento.

**Hipótesis nula ($H_0$):** la pendiente de la regresión es cero (no hay relación lineal).
"""
    )
    metrica1, metrica2, metrica3, metrica4 = st.columns(4)
    metrica1.metric("Correlación r", f"{reg['r']:.3f}")
    metrica2.metric("R²", f"{reg['r2']:.3f}")
    metrica3.metric("Pendiente", dinero(reg["pendiente"]))
    metrica4.metric("Valor p", valor_p(reg["p"]))

    columna_reg_izq, columna_reg_der = st.columns([1.25, 1])
    with columna_reg_izq:
        muestra_reg = reg["datos"].sample(
            min(5000, len(reg["datos"])), random_state=an.SEMILLA
        )
        figura_reg = px.scatter(
            muestra_reg,
            x="capacidad",
            y=an.PRECIO_LIMPIO,
            opacity=0.28,
            labels={
                "capacidad": "Capacidad (huéspedes)",
                an.PRECIO_LIMPIO: "Precio por noche (MXN)",
            },
            title="Capacidad vs precio por noche",
        )
        x_linea = np.linspace(
            reg["datos"]["capacidad"].min(), reg["datos"]["capacidad"].max(), 100
        )
        y_linea = reg["intercepto"] + reg["pendiente"] * x_linea
        figura_reg.add_trace(
            go.Scatter(
                x=x_linea,
                y=y_linea,
                mode="lines",
                name="Recta ajustada",
                line=dict(color="#e05257", width=3),
            )
        )
        figura_reg.update_yaxes(range=[0, 10000])
        figura_reg.update_layout(margin=dict(t=50))
        st.plotly_chart(figura_reg)
        st.caption(
            "Muestra de 5,000 anuncios para legibilidad; el modelo se estima con los "
            "28,360 registros con precio."
        )
    with columna_reg_der:
        st.markdown(
            f"""
**Ecuación estimada:** precio = {dinero(reg['intercepto'])} +
{dinero(reg['pendiente'])} × capacidad.

**Interpretación:** cada huésped adicional se asocia con
{dinero(reg['pendiente'])} más por noche. La correlación de Pearson es
{reg['r']:.3f} (IC 95%: {reg['r_intervalo'][0]:.3f} a {reg['r_intervalo'][1]:.3f}),
una relación positiva moderada. La capacidad explica aproximadamente
{reg['r2']:.1%} de la variación del precio, de modo que hay otros factores relevantes.
"""
        )
        st.markdown(
            f"""
<div class="callout">
<strong>Correlación no implica causalidad.</strong> Aumentar la capacidad declarada no
garantiza subir el precio: también influyen amenidades, ubicación fina, temporada,
reseñas y tipo de propiedad, que no están en este modelo simple.
</div>
""",
            unsafe_allow_html=True,
        )

    with st.expander("Verificación de supuestos y limitaciones"):
        columna_sup1, columna_sup2 = st.columns(2)
        with columna_sup1:
            figura_residuos = px.scatter(
                reg["datos"].sample(
                    min(5000, len(reg["datos"])), random_state=an.SEMILLA
                ),
                x="ajuste",
                y="residuo",
                opacity=0.25,
                labels={
                    "ajuste": "Precio ajustado (MXN)",
                    "residuo": "Residuo (MXN)",
                },
                title="Residuos vs valores ajustados",
            )
            figura_residuos.add_hline(y=0, line_dash="dash", line_color="#e05257")
            figura_residuos.update_layout(margin=dict(t=50))
            st.plotly_chart(figura_residuos)
        with columna_sup2:
            cuantiles = stats.probplot(reg["datos"]["residuo"], dist="norm")
            figura_qq = go.Figure()
            figura_qq.add_trace(
                go.Scatter(
                    x=cuantiles[0][0],
                    y=cuantiles[0][1],
                    mode="markers",
                    marker=dict(color="#4f7cac", size=4, opacity=0.45),
                    name="Residuos",
                )
            )
            maximo_teorico = float(np.max(cuantiles[0][0]))
            minimo_teorico = float(np.min(cuantiles[0][0]))
            figura_qq.add_trace(
                go.Scatter(
                    x=[minimo_teorico, maximo_teorico],
                    y=[
                        cuantiles[1][1] + cuantiles[1][0] * minimo_teorico,
                        cuantiles[1][1] + cuantiles[1][0] * maximo_teorico,
                    ],
                    mode="lines",
                    line=dict(color="#e05257", width=2),
                    name="Normal teórica",
                )
            )
            figura_qq.update_layout(
                title="QQ plot de residuos",
                xaxis_title="Cuantiles teóricos",
                yaxis_title="Cuantiles observados",
                margin=dict(t=50),
            )
            st.plotly_chart(figura_qq)
        st.markdown(
            f"""
- **Linealidad:** la nube tiene tendencia positiva, pero la recta no captura toda la
  curvatura; el modelo describe el promedio, no cada anuncio.
- **Homocedasticidad:** los residuos se abren con valores ajustados altos
  (correlación de |residuo| con ajuste = {reg['heterocedasticidad']:.2f}), señal de
  heterocedasticidad. Los intervalos de predicción deben tomarse como orientativos.
- **Normalidad:** el QQ plot se desvía en las colas; con n = {reg['n']:,} la inferencia
  sobre la pendiente es aproximada, pero las predicciones puntuales son gruesas.
- **Independencia:** no hay variable temporal, pero varios anuncios pueden pertenecer al
  mismo anfitrión, lo que rompe la independencia y puede subestimar la incertidumbre.
- **Especificación:** faltan amenidades, temporada, reseñas y ubicación fina; además el
  precio es el anunciado, no el efectivamente cobrado.
"""
        )

with tab5:
    st.subheader("Segmentación con K-means")
    st.markdown(
        """
Se agrupan los anuncios por sus características de oferta y actividad, **sin incluir el
precio** en la matriz de agrupamiento. Así los segmentos describen perfiles de oferta y
luego se comparan sus precios, evitando una segmentación circular. Las variables se
estandarizan con z-score y el número de grupos se elige con el coeficiente de silueta.
"""
    )
    siluetas = resultado_siluetas()
    mejor_k = int(siluetas.loc[siluetas["silueta"].idxmax(), "k"])
    columna_silueta, columna_seleccion = st.columns([1.5, 1])
    with columna_silueta:
        figura_silueta = px.bar(
            siluetas,
            x="k",
            y="silueta",
            text=siluetas["silueta"].map(lambda valor: f"{valor:.3f}"),
            labels={"k": "Número de segmentos (k)", "silueta": "Coeficiente de silueta"},
            title="Selección de k por coeficiente de silueta",
        )
        figura_silueta.update_traces(
            marker_color=[
                "#e05257" if k == mejor_k else "#c9ced6" for k in siluetas["k"]
            ],
            textposition="outside",
        )
        figura_silueta.update_yaxes(range=[0, siluetas["silueta"].max() * 1.25])
        figura_silueta.update_layout(margin=dict(t=50))
        st.plotly_chart(figura_silueta)
    with columna_seleccion:
        k_elegido = st.selectbox(
            "Explorar número de segmentos",
            options=siluetas["k"].tolist(),
            index=siluetas["k"].tolist().index(mejor_k),
        )
        st.markdown(
            f"""
La silueta máxima se alcanza en **k = {mejor_k}** con
**{siluetas.loc[siluetas['k'] == mejor_k, 'silueta'].iloc[0]:.3f}**. Las diferencias con
otros valores son pequeñas: la estructura es moderada y los segmentos se traslapan.
Se elige k = {mejor_k} por parsimonia e interpretabilidad, no porque existan fronteras
naturales perfectas.
"""
        )
        st.markdown(
            """
**Variables usadas:** capacidad, recámaras, camas, noches mínimas, disponibilidad,
reseñas acumuladas, reseñas por mes, anuncios por anfitrión y tipo completo.
"""
        )

    segmentos = resultado_segmentos(k_elegido)
    perfil = segmentos["perfil"].copy()
    metrica1, metrica2, metrica3 = st.columns(3)
    metrica1.metric("Segmentos", f"{segmentos['k']}")
    metrica2.metric("Silueta del modelo", f"{segmentos['silueta']:.3f}")
    metrica3.metric(
        "Varianza explicada por 2 componentes",
        f"{sum(segmentos['varianza']):.1%}",
    )

    st.markdown("#### Perfil de cada segmento")
    tabla_perfil = perfil[
        [
            "segmento",
            "segmento_nombre",
            "n",
            "participacion",
            "precio_mediana",
            "capacidad_media",
            "recamaras_media",
            "noches_min_mediana",
            "disponibilidad_media",
            "pct_completo",
            "alcaldia_principal",
        ]
    ].copy()
    tabla_perfil["segmento"] = tabla_perfil["segmento"].map(
        lambda valor: f"Segmento {int(valor) + 1}"
    )
    tabla_perfil = tabla_perfil.rename(
        columns={
            "segmento": "Segmento",
            "segmento_nombre": "Nombre",
            "n": "Anuncios",
            "participacion": "Participación",
            "precio_mediana": "Mediana del precio",
            "capacidad_media": "Capacidad media",
            "recamaras_media": "Recámaras medias",
            "noches_min_mediana": "Noches mínimas (mediana)",
            "disponibilidad_media": "Disponibilidad media",
            "pct_completo": "% completo",
            "alcaldia_principal": "Alcaldía principal",
        }
    )
    tabla_perfil = formatear_dinero(tabla_perfil, ["Mediana del precio"])
    tabla_perfil = formatear_decimales(
        tabla_perfil,
        ["Capacidad media", "Recámaras medias", "Disponibilidad media"],
        decimales=1,
    )
    tabla_perfil = formatear_porcentaje(tabla_perfil, ["Participación", "% completo"])
    st.dataframe(tabla_perfil, hide_index=True)

    st.markdown("#### Lectura de los segmentos y acción propuesta")
    for inicio in range(0, len(perfil), 2):
        columnas = st.columns(2)
        for posicion, (_, fila) in enumerate(
            perfil.iloc[inicio : inicio + 2].iterrows()
        ):
            with columnas[posicion]:
                st.markdown(
                    f"""
<div class="segment-card">
<span class="tag">Segmento {int(fila['segmento']) + 1} · {porcentaje(fila['participacion'])} del mercado</span>
<h4>{fila['segmento_nombre']}</h4>
<p><strong>{int(fila['n']):,} anuncios</strong> · Mediana {dinero(fila['precio_mediana'])}
· Capacidad media {fila['capacidad_media']:.1f} · Principal alcaldía:
<strong>{fila['alcaldia_principal']}</strong></p>
<p><strong>Acción:</strong> {fila['accion']}</p>
</div>
""",
                    unsafe_allow_html=True,
                )

    st.markdown("#### Mapa de segmentos en dos componentes principales")
    proyeccion = segmentos["proyeccion"]
    muestra_proyeccion = proyeccion.sample(
        min(5000, len(proyeccion)), random_state=an.SEMILLA
    )
    figura_pca = px.scatter(
        muestra_proyeccion,
        x="pc1",
        y="pc2",
        color="segmento_nombre",
        opacity=0.42,
        hover_data={
            "alcaldia": True,
            "tipo_cuarto": True,
            an.PRECIO_LIMPIO: ":.0f",
            "capacidad": True,
            "pc1": False,
            "pc2": False,
        },
        labels={
            "pc1": f"Componente 1 ({segmentos['varianza'][0]:.1%})",
            "pc2": f"Componente 2 ({segmentos['varianza'][1]:.1%})",
            "segmento_nombre": "Segmento",
            "alcaldia": "Alcaldía",
            "tipo_cuarto": "Tipo de cuarto",
            an.PRECIO_LIMPIO: "Precio (MXN)",
            "capacidad": "Capacidad",
        },
        title="Proyección PCA de los segmentos",
    )
    figura_pca.update_layout(legend_title="", margin=dict(t=50))
    st.plotly_chart(figura_pca)
    st.caption(
        "La proyección reduce nueve variables a dos dimensiones; las distancias son una "
        "aproximación. El traslape visual es consistente con una silueta moderada."
    )
    st.info(
        "Lectura honesta: la silueta cercana a 0.20 indica separación débil o moderada. "
        "Los segmentos son útiles para describir perfiles y orientar decisiones, pero no "
        "deben tratarse como categorías naturales exactas."
    )

with tab6:
    st.subheader("Narrativa, recomendación y próximos pasos")
    mejores = resultado_segmentos(mejor_k)
    perfil_mejor = mejores["perfil"].set_index("nombre_base")
    mediana_global = float(modelo[an.PRECIO_LIMPIO].median())

    def mediana_segmento(nombre, valor_por_defecto=mediana_global):
        if nombre in perfil_mejor.index:
            return float(perfil_mejor.loc[nombre, "precio_mediana"])
        return valor_por_defecto

    economia = mediana_segmento("Oferta económica compacta")
    estandar = mediana_segmento("Departamento completo estándar")
    grupos = mediana_segmento("Casas grandes para grupos")

    st.markdown(
        """
<div class="callout-blue">
<strong>Historia en una frase.</strong> En Airbnb CDMX el precio típico es de
$1,500 por noche, pero el promedio es más alto porque existe una cola de anuncios de
lujo. El tipo de espacio y la capacidad separan el mercado en tres grandes formas de
competir: oferta económica compacta, departamento completo estándar y casa grande para
grupos. La decisión del anfitrión debe partir de qué segmento puede atender bien, no de
copiar el precio de cualquier anuncio.
</div>
""",
        unsafe_allow_html=True,
    )

    st.markdown("#### Tres hallazgos que sostienen la recomendación")
    hallazgo1, hallazgo2, hallazgo3 = st.columns(3)
    hallazgo1.metric(
        "Diferencia completa vs privado",
        dinero(t["diferencia"]),
        help="Diferencia de medias con IC 95% y prueba t de Welch.",
    )
    hallazgo1.caption(
        f"IC 95%: {dinero(t['intervalo'][0])} a {dinero(t['intervalo'][1])}; p = "
        f"{valor_p(t['p'])}. Los alojamientos completos se anuncian más caros."
    )
    hallazgo2.metric(
        "Asociación capacidad-precio",
        f"r = {reg['r']:.2f}",
        help="Correlación de Pearson entre capacidad y precio limpio.",
    )
    hallazgo2.caption(
        f"Cada huésped adicional se asocia con {dinero(reg['pendiente'])} más por noche; "
        f"R² = {reg['r2']:.1%}."
    )
    hallazgo3.metric(
        "Segmentos identificados",
        f"{mejor_k}",
        help="K-means con k elegido por coeficiente de silueta.",
    )
    hallazgo3.caption(
        f"Silueta = {mejores['silueta']:.3f}. El segmento más grande es "
        f"{mejores['perfil'].iloc[mejores['perfil']['n'].argmax()]['segmento_nombre']}."
    )

    st.markdown("#### Recomendación para un anfitrión nuevo")
    recomendacion1, recomendacion2, recomendacion3 = st.columns(3)
    with recomendacion1:
        st.markdown(
            f"""
<div class="segment-card">
<span class="tag">Presupuesto limitado</span>
<h4>Oferta económica compacta</h4>
<p>Mediana de referencia: <strong>{dinero(economia)}</strong> por noche.</p>
<p>Un cuarto privado o departamento pequeño en Cuauhtémoc, Benito Juárez o Miguel
Hidalgo compite por viajeros individuales y estancias de trabajo. La ventaja debe estar
en ubicación, check-in ágil y reseñas, no en bajar más el precio.</p>
</div>
""",
            unsafe_allow_html=True,
        )
    with recomendacion2:
        st.markdown(
            f"""
<div class="segment-card">
<span class="tag">Departamento de 1 a 3 recámaras</span>
<h4>Departamento completo estándar</h4>
<p>Mediana de referencia: <strong>{dinero(estandar)}</strong> por noche.</p>
<p>Es el segmento más grande del mercado. Para competir, diferenciarse por limpieza,
amenidades, flexibilidad de estancia y calidad de las reseñas; fijar el precio cerca de
la mediana y ajustar por temporada.</p>
</div>
""",
            unsafe_allow_html=True,
        )
    with recomendacion3:
        st.markdown(
            f"""
<div class="segment-card">
<span class="tag">Propiedad de 4 o más recámaras</span>
<h4>Casa grande para grupos</h4>
<p>Mediana de referencia: <strong>{dinero(grupos)}</strong> por noche.</p>
<p>El precio se cobra por la propiedad completa, no por persona. Enfocar la oferta a
familias y grupos, destacar capacidad y camas, y priorizar fines de semana y viajes
planeados con anticipación.</p>
</div>
""",
            unsafe_allow_html=True,
        )

    st.markdown("#### Calculadora de precio de referencia")
    columna_calc1, columna_calc2, columna_calc3 = st.columns(3)
    with columna_calc1:
        tipo_calculadora = st.selectbox(
            "Tipo de alojamiento",
            [
                an.GRUPO_COMPLETO,
                an.GRUPO_PRIVADO,
                "Cuarto compartido",
                "Cuarto de hotel",
            ],
        )
    with columna_calc2:
        capacidad_calculadora = st.slider(
            "Capacidad (huéspedes)", min_value=1, max_value=16, value=2
        )
    with columna_calc3:
        opciones_alcaldia_calculadora = sorted(modelo["alcaldia"].unique())
        indice_alcaldia = (
            opciones_alcaldia_calculadora.index("Cuauhtémoc")
            if "Cuauhtémoc" in opciones_alcaldia_calculadora
            else 0
        )
        alcaldia_calculadora = st.selectbox(
            "Alcaldía", opciones_alcaldia_calculadora, index=indice_alcaldia
        )

    prediccion = an.predecir_precio(reg, capacidad_calculadora)
    referencia = modelo[
        modelo["tipo_cuarto"].eq(tipo_calculadora)
        & modelo["alcaldia"].eq(alcaldia_calculadora)
    ][an.PRECIO_LIMPIO]
    mediana_referencia = (
        float(referencia.median()) if len(referencia) >= 10 else float("nan")
    )
    metrica1, metrica2, metrica3 = st.columns(3)
    metrica1.metric("Predicción del modelo", dinero(prediccion["precio"]))
    metrica2.metric(
        "Rango orientativo (RMSE)",
        f"{dinero(prediccion['rango'][0])} a {dinero(prediccion['rango'][1])}",
    )
    metrica3.metric(
        "Mediana observada en el cruce",
        dinero(mediana_referencia) if pd.notna(mediana_referencia) else "Sin datos",
    )
    st.caption(
        "La predicción usa solo capacidad; el intervalo refleja el error cuadrático medio "
        "del modelo y es amplio. La mediana observada del cruce tipo de cuarto × alcaldía "
        "es una referencia más directa cuando hay al menos 10 anuncios."
    )

    with st.expander("Limitaciones y próximos pasos"):
        st.markdown(
            """
- **Corte transversal:** es una fotografía del 23 de septiembre de 2026, no una serie de
  tiempo. No permite afirmar tendencias ni estacionalidad.
- **Precio anunciado:** no es el precio efectivamente pagado; pueden existir descuentos,
  tarifas dinámicas y cargos adicionales.
- **Asociación, no causalidad:** capacidad y tipo de espacio correlacionan con el precio,
  pero no prueban que aumentarlos lo incremente. Faltan amenidades, ubicación fina,
  calidad y competencia local.
- **Dependencia entre anuncios:** varios anuncios pueden pertenecer al mismo anfitrión;
  la inferencia trata cada anuncio como independiente y puede subestimar la incertidumbre.
- **Cobertura:** Airbnb no es todo el mercado de hospedaje; los datos de Inside Airbnb
  dependen del raspado público y pueden estar incompletos.
- **Siguiente paso:** incorporar calendario y ocupación, amenidades, serie de varios
  cortes y un diseño cuasi-experimental para estimar efectos causales.
"""
        )

    st.divider()
    st.caption(
        "Fuente: Inside Airbnb, Ciudad de México, corte 2026-09-23 "
        "(insideairbnb.com/get-the-data). Datos anonimizados para uso académico. "
        "Proyecto final INC-2505 · Análisis y exploración de datos."
    )

with tab7:
    st.subheader("Datos completos y privacidad")
    st.markdown(
        """
Esta sección reúne la **tabla completa que alimenta el dashboard**: 30,468 anuncios y
17 variables. Puedes buscar, elegir columnas, recorrer todas las filas por páginas y
descargar el archivo anonimizado. La tabla es la misma que usa el análisis; no se
incluyen nombres, identificadores de anfitrión, licencias ni direcciones exactas.
"""
    )

    dato1, dato2, dato3, dato4 = st.columns(4)
    dato1.metric("Filas", f"{len(crudo):,}")
    dato2.metric("Columnas", f"{crudo.shape[1]}")
    dato3.metric("Identificadores personales", "0")
    dato4.metric("Precisión de coordenadas", "3 decimales")

    st.markdown(
        """
<div class="callout-blue">
<strong>Qué se censuró y por qué.</strong> El archivo original de Inside Airbnb contiene
nombre e identificador del anfitrión, URL del anuncio, texto libre y licencia. Para el
proyecto se eliminaron esas columnas y se conservaron solo variables necesarias para el
análisis. Las coordenadas se redondearon a 3 decimales (≈110 m) para reducir el riesgo de
reidentificación. La columna <code>anuncios_por_anfitrion</code> es un conteo, no un
identificador. El uso es académico y agregado; no se intenta identificar personas.
</div>
""",
        unsafe_allow_html=True,
    )

    with st.expander("Columnas excluidas del dataset del proyecto", expanded=False):
        excluidas = pd.DataFrame(
            [
                ("host_id", "Identificador del anfitrión", "Eliminada"),
                ("host_name", "Nombre del anfitrión", "Eliminada"),
                ("host_profile_id", "Identificador del perfil", "Eliminada"),
                ("license", "Número de licencia", "Eliminada"),
                ("listing_url", "URL pública del anuncio", "Eliminada"),
                ("name / description", "Texto libre del anuncio", "Eliminada"),
                ("latitude / longitude exactas", "Ubicación precisa", "Redondeadas a 3 decimales"),
                ("neighbourhood", "Barrio original", "Se conserva la alcaldía agregada"),
            ],
            columns=["Columna original", "Contenido", "Tratamiento"],
        )
        st.dataframe(excluidas, hide_index=True)

    st.markdown("#### Explorar la tabla")
    control1, control2 = st.columns([2.1, 1])
    with control1:
        columnas_visibles = st.multiselect(
            "Columnas visibles",
            list(crudo.columns),
            default=list(crudo.columns),
            key="columnas_datos",
        )
    with control2:
        filas_por_pagina = st.selectbox(
            "Filas por página",
            [100, 250, 500, 1000],
            index=1,
            key="filas_datos",
        )

    filtro1, filtro2 = st.columns([2, 1])
    with filtro1:
        busqueda = st.text_input(
            "Buscar por alcaldía, tipo de propiedad, tipo de cuarto o superanfitrión",
            placeholder="Ej. Cuauhtémoc, Casa, Cuarto privado",
            key="busqueda_datos",
        )
    with filtro2:
        solo_con_precio = st.checkbox(
            "Solo con precio registrado",
            value=False,
            key="precio_datos",
        )

    base_datos = crudo
    if solo_con_precio:
        base_datos = base_datos[base_datos["precio"].notna()]
    termino = busqueda.strip()
    if termino:
        columnas_texto = ["alcaldia", "tipo_propiedad", "tipo_cuarto", "superanfitrion"]
        mascara = (
            base_datos[columnas_texto]
            .astype(str)
            .apply(
                lambda columna: columna.str.contains(
                    termino, case=False, na=False, regex=False
                )
            )
            .any(axis=1)
        )
        base_datos = base_datos[mascara]

    total_filas = len(base_datos)
    total_paginas = max(1, (total_filas + filas_por_pagina - 1) // filas_por_pagina)
    pagina = st.number_input(
        "Página",
        min_value=1,
        value=1,
        step=1,
        key="pagina_datos",
        help=f"Hay {total_paginas} páginas con el filtro actual.",
    )
    pagina = min(int(pagina), total_paginas)
    inicio = (pagina - 1) * filas_por_pagina
    fin = min(inicio + filas_por_pagina, total_filas)
    vista = base_datos.iloc[inicio:fin][columnas_visibles]

    if len(columnas_visibles) == 0:
        st.info("Selecciona al menos una columna para ver la tabla.")
    elif total_filas == 0:
        st.warning("No hay anuncios que coincidan con los filtros.")
    else:
        st.caption(
            f"Mostrando {inicio + 1:,}–{fin:,} de {total_filas:,} anuncios. "
            f"Página {pagina:,} de {total_paginas:,}."
        )
        st.dataframe(vista, hide_index=True, height=520, width="stretch")

    st.download_button(
        "Descargar CSV anonimizado completo",
        data=crudo.to_csv(index=False).encode("utf-8-sig"),
        file_name="airbnb_cdmx_datos_anonimizados.csv",
        mime="text/csv",
        help="Incluye las 30,468 filas y 17 columnas, sin nombres ni identificadores personales.",
    )
    st.caption(
        "La descarga contiene el archivo completo, no solo la página visible. "
        "Para regenerarlo desde la fuente original: python scripts/prepare_data.py."
    )
