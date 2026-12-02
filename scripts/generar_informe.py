from pathlib import Path
import sys

from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR / "scripts"))

import entregables_utils as eu

URL = "https://proyectofina.streamlit.app/"
REPO = "https://github.com/Tukan08/airbnb-cdmx-inc2505"
PDF = eu.ENTREGABLES / "informe_airbnb_cdmx.pdf"
HTML = eu.ENTREGABLES / "_informe.html"

CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { margin: 0; font-family: 'Liberation Sans', 'DejaVu Sans', sans-serif; color: #202020; font-size: 10.2pt; line-height: 1.5; }
h1, h2, h3, h4 { color: #202020; letter-spacing: -0.015em; page-break-after: avoid; }
h1 { font-size: 22pt; line-height: 1.1; margin: 0 0 8px; }
h2 { font-size: 15pt; margin: 22px 0 8px; border-bottom: 1px solid #E8E8EC; padding-bottom: 5px; }
h3 { font-size: 12pt; margin: 16px 0 6px; color: #D94B51; }
p { margin: 0 0 9px; }
ul, ol { margin: 0 0 10px 18px; padding: 0; }
li { margin: 0 0 4px; }
.kicker { color: #D94B51; font-size: 8.4pt; font-weight: 700; letter-spacing: .09em; text-transform: uppercase; margin: 0 0 4px; }
.lead { font-size: 12pt; color: #34373B; line-height: 1.45; }
.muted { color: #5F6266; }
.small { font-size: 8.6pt; }
.red { color: #D94B51; }
.blue { color: #4F7CAC; }
.section { page-break-before: always; }
.cover { min-height: 247mm; padding: 20mm 18mm 10mm; position: relative; }
.cover .band { position: absolute; left: 0; top: 0; width: 12mm; height: 100%; background: #D94B51; }
.cover .box { margin-left: 20mm; }
.cover h1 { font-size: 31pt; margin: 20px 0 8px; }
.cover h2 { font-size: 25pt; border: 0; margin: 0 0 20px; color: #D94B51; }
.cover .meta { margin-top: 32mm; font-size: 9.2pt; color: #5F6266; }
.cover .meta strong { color: #202020; }
.cover .kpis { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-top: 20mm; }
.cover .kpi { background: #F7F7F8; border: 1px solid #E8E8EC; border-radius: 10px; padding: 10px 12px; }
.cover .kpi .v { font-size: 20pt; font-weight: 700; line-height: 1; }
.cover .kpi .l { font-size: 7.8pt; color: #5F6266; margin-top: 5px; }
.toc { display: grid; grid-template-columns: 1fr 1fr; gap: 10px 26px; font-size: 10pt; }
.toc div { border-bottom: 1px dotted #D5D5DA; padding: 4px 0; }
.toc span { float: right; color: #5F6266; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.grid3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px; }
.grid4 { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
.card { border: 1px solid #E8E8EC; border-radius: 10px; padding: 12px 14px; background: #fff; break-inside: avoid; }
.soft { background: #F7F7F8; }
.bluebox { background: #F2F7FF; border: 1px solid #4F7CAC; border-radius: 10px; padding: 12px 14px; }
.orangebox { background: #FFF6F1; border: 1px solid #F2A65A; border-radius: 10px; padding: 12px 14px; }
.metric { border: 1px solid #E8E8EC; border-radius: 10px; padding: 10px 12px; background: #fff; }
.metric .v { font-size: 19pt; font-weight: 700; line-height: 1; }
.metric .l { font-size: 8pt; color: #5F6266; margin-top: 5px; }
.metric .n { font-size: 7.6pt; color: #5F6266; margin-top: 3px; }
figure { margin: 10px 0 14px; page-break-inside: avoid; }
figure img { width: 100%; display: block; border: 1px solid #E8E8EC; border-radius: 6px; }
figcaption { font-size: 8.2pt; color: #5F6266; margin-top: 4px; }
.screenshot { width: 100%; border: 1px solid #E8E8EC; border-radius: 8px; }
table { width: 100%; border-collapse: collapse; margin: 8px 0 12px; font-size: 8.7pt; page-break-inside: auto; }
thead { display: table-header-group; }
tr { page-break-inside: avoid; }
th { background: #D94B51; color: #fff; text-align: left; padding: 6px 7px; font-weight: 700; vertical-align: bottom; }
td { padding: 5px 7px; border-bottom: 1px solid #E8E8EC; vertical-align: top; }
tbody tr:nth-child(even) td { background: #F7F7F8; }
.num { text-align: right; white-space: nowrap; }
.center { text-align: center; }
.caption { font-size: 8.2pt; color: #5F6266; }
.pagebreak { page-break-before: always; }
.keep { break-inside: avoid; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.3pt; background: #F2F2F4; padding: 1px 3px; border-radius: 3px; }
pre { background: #F7F7F8; border: 1px solid #E8E8EC; border-radius: 8px; padding: 10px 12px; font-family: 'DejaVu Sans Mono', monospace; font-size: 8.4pt; line-height: 1.45; white-space: pre-wrap; page-break-inside: avoid; }
"""


def filas_faltantes(r):
    nombres = {
        "resenas_por_mes": "Reseñas por mes",
        "calificacion": "Calificación",
        "precio": "Precio por noche",
        "camas": "Camas",
        "recamaras": "Recámaras",
        "noches_maximas": "Noches máximas",
        "noches_minimas": "Noches mínimas",
    }
    tratamientos = {
        "resenas_por_mes": "Cero con significado (sin reseñas recientes)",
        "calificacion": "Mediana del anuncio típico",
        "precio": "No se imputa: se excluye del modelo",
        "camas": "Mediana",
        "recamaras": "Mediana",
        "noches_maximas": "Se conserva; no entra en los modelos",
        "noches_minimas": "Mediana",
    }
    filas = []
    for _, fila in r["faltantes"].iterrows():
        variable = fila["Variable"]
        filas.append(
            [
                nombres.get(variable, variable),
                f"{int(fila['Faltantes']):,}",
                eu.porcentaje(fila["Porcentaje"]),
                tratamientos.get(variable, "Se conserva"),
            ]
        )
    return filas


def filas_alcaldias(r, cuantas=6):
    alcaldias = r["alcaldias"].sort_values("mediana", ascending=False)
    seleccion = list(alcaldias.head(cuantas).iterrows()) + list(alcaldias.tail(cuantas).iterrows())
    filas = []
    for nombre, fila in seleccion:
        filas.append([nombre, f"{int(fila['n']):,}", eu.mxn(fila["mediana"]), eu.mxn(fila["media"])])
    return filas


def filas_segmentos(r):
    filas = []
    for _, fila in r["segmentos"]["perfil"].sort_values("n", ascending=False).iterrows():
        filas.append(
            [
                fila["segmento_nombre"],
                f"{int(fila['n']):,}",
                eu.porcentaje(fila["participacion"]),
                eu.mxn(fila["precio_mediana"]),
                eu.mxn(fila["precio_media"]),
                f"{fila['capacidad_media']:.1f}",
                eu.porcentaje(fila["pct_completo"]),
                fila["alcaldia_principal"],
            ]
        )
    return filas


def filas_recomendaciones(r):
    acciones = {
        "Oferta económica compacta": "Cuarto privado o departamento pequeño en zona consolidada; competir por ubicación, check-in ágil y reseñas.",
        "Departamento completo estándar": "Departamento de 1–3 recámaras; precio cercano a la mediana y diferenciación por limpieza, amenidades y servicio.",
        "Casas grandes para grupos": "Casa de 4+ recámaras; destacar capacidad y cobrar por la propiedad completa, no por persona.",
    }
    riesgos = {
        "Oferta económica compacta": "Guerra de precios y deterioro de la calidad.",
        "Departamento completo estándar": "Quedar en el medio sin diferenciación.",
        "Casas grandes para grupos": "Competir por persona y regalar margen.",
    }
    filas = []
    for _, fila in r["segmentos"]["perfil"].sort_values("precio_mediana").iterrows():
        nombre = fila["segmento_nombre"]
        filas.append(
            [
                nombre,
                eu.mxn(fila["precio_mediana"]),
                acciones[nombre],
                riesgos[nombre],
            ]
        )
    return filas


def tabla(encabezados, filas, clase=""):
    return eu.html_tabla(encabezados, filas, clase)


def figura(nombre, caption, r):
    return f"""<figure><img src="{eu.data_uri(r['graficas'][nombre])}" alt="{caption}"><figcaption>{caption}</figcaption></figure>"""


def captura(nombre, caption):
    return f"""<figure><img class="screenshot" src="{eu.data_uri(eu.CAPTURAS / nombre)}" alt="{caption}"><figcaption>{caption}</figcaption></figure>"""


def construir_html(r):
    crudo = r["crudo"]
    modelo = r["modelo"]
    t = r["t"]
    reg = r["reg"]
    perfiles = r["segmentos"]["perfil"].sort_values("n", ascending=False)
    silueta = r["segmentos"]["silueta"]
    tukey = r["tukey"]
    clean = modelo[eu.an.PRECIO_LIMPIO]

    variables = [
        ("alcaldia", "Categórica", "Alcaldía del anuncio", "Comparación territorial"),
        ("latitud / longitud", "Numérica", "Coordenadas redondeadas a 3 decimales", "Mapa contextual"),
        ("tipo_cuarto", "Categórica", "Completo, privado, compartido o hotel", "Comparación principal"),
        ("tipo_propiedad", "Categórica", "Tipo de propiedad reportado por Airbnb", "Perfil del anuncio"),
        ("capacidad", "Numérica", "Huéspedes máximos", "Regresión y segmentación"),
        ("recamaras / camas", "Numérica", "Recámaras y camas declaradas", "Segmentación"),
        ("precio", "Texto", "Precio por noche en MXN con formato", "Variable objetivo"),
        ("noches_minimas / maximas", "Numérica", "Restricciones de estancia", "Segmentación"),
        ("disponibilidad_365", "Numérica", "Días disponibles al año", "Actividad"),
        ("num_resenas", "Numérica", "Reseñas acumuladas", "Experiencia"),
        ("calificacion", "Numérica", "Calificación promedio de 0 a 5", "Calidad percibida"),
        ("resenas_por_mes", "Numérica", "Reseñas por mes", "Actividad reciente"),
        ("anuncios_por_anfitrion", "Numérica", "Anuncios del mismo anfitrión", "Profesionalización"),
        ("superanfitrion", "Categórica", "Estatus Superhost de Airbnb", "Comparación de subgrupos"),
    ]
    filas_variables = [[f"<code>{a}</code>", b, c, d] for a, b, c, d in variables]
    filas_variables.insert(0, ["<code>precio_num / precio_limpio</code>", "Derivadas", "Precio parseado y precio winsorizado P1–P99", "Cálculo interno; no forman parte del CSV original"])

    filas_impacto = []
    for _, fila in r["impacto"].iterrows():
        indicador = fila["Indicador"]
        if "MXN" in indicador:
            crudo_txt = eu.mxn(fila["Datos crudos"])
            limpio_txt = eu.mxn(fila["Datos limpios"])
        elif "Diferencia" in indicador:
            crudo_txt = eu.mxn(fila["Datos crudos"])
            limpio_txt = eu.mxn(fila["Datos limpios"])
        else:
            crudo_txt = f"{fila['Datos crudos']:.3f}"
            limpio_txt = f"{fila['Datos limpios']:.3f}"
        filas_impacto.append([indicador, crudo_txt, limpio_txt])

    filas_grupos = [
        ["Completo", f"{t['n1']:,}", eu.mxn(t["media1"]), eu.mxn(t["mediana1"]), eu.mxn(t["desviacion1"])],
        ["Privado", f"{t['n2']:,}", eu.mxn(t["media2"]), eu.mxn(t["mediana2"]), eu.mxn(t["desviacion2"])],
    ]

    filas_valores = [
        ["Anuncios en el corte", "30,468", "Conteo de filas del CSV", "Pestaña 1 y 7"],
        ["Anuncios con precio", "28,360", "Filas con precio parseado no nulo", "Pestañas 1, 2 y 7"],
        ["Mediana del precio", "$1,500", "Percentil 50 del precio limpio", "Pestañas 1, 2 y 6"],
        ["Media del precio limpio", "$2,039", "Promedio del precio winsorizado", "Pestaña 2"],
        ["Desviación estándar", "$1,981", "Desviación muestral del precio limpio", "Pestaña 2"],
        ["Atípicos Tukey", "2,103 (7.4%)", "Valores fuera de Q1 − 1.5·IQR y Q3 + 1.5·IQR", "Pestaña 2"],
        ["Diferencia completo − privado", "$1,229", "Diferencia de medias con t de Welch", "Pestaña 4"],
        ["Intervalo de confianza 95%", "$1,188 a $1,269", "Diferencia ± t crítico × error estándar", "Pestaña 4"],
        ["Estadístico t", "59.02", "Diferencia / error estándar de Welch", "Pestaña 4"],
        ["Tamaño del efecto", "d = 0.65", "Diferencia / desviación combinada", "Pestaña 4"],
        ["Pendiente de regresión", "$442 por huésped", "Mínimos cuadrados ordinarios", "Pestañas 4 y 6"],
        ["Correlación", "r = 0.535", "Coeficiente de Pearson", "Pestañas 4 y 6"],
        ["Varianza explicada", "R² = 28.6%", "Cuadrado de la correlación", "Pestañas 4 y 6"],
        ["Silueta de K-means", "0.197", "Coeficiente de silueta para k = 3", "Pestaña 5"],
        ["Segmentos", "3", "Máximo de la curva de silueta k = 2…8", "Pestañas 5 y 6"],
        ["Tamaño de segmento", "15,140 / 11,700 / 1,520", "Conteo de anuncios por clúster", "Pestañas 5 y 6"],
    ]

    filas_perfil = []
    for _, fila in perfiles.iterrows():
        filas_perfil.append(
            [
                fila["segmento_nombre"],
                f"{int(fila['n']):,}",
                eu.porcentaje(fila["participacion"]),
                eu.mxn(fila["precio_mediana"]),
                f"{fila['capacidad_media']:.1f}",
                eu.porcentaje(fila["pct_completo"]),
                fila["alcaldia_principal"],
            ]
        )

    contenido = f"""
    <div class="cover">
      <div class="band"></div>
      <div class="box">
        <p class="kicker">Proyecto final · INC-2505 · Análisis y exploración de datos</p>
        <h1>Airbnb en CDMX: precio, oferta y oportunidad</h1>
        <h2>Informe del dashboard y de los resultados</h2>
        <p class="lead">Cómo se construyó, qué muestra cada pestaña y cómo se obtiene cada valor: datos reales, limpieza documentada, inferencia, segmentación y una recomendación accionable.</p>
        <div class="kpis">
          <div class="kpi"><div class="v">30,468</div><div class="l">anuncios analizados</div></div>
          <div class="kpi"><div class="v">17</div><div class="l">variables del dataset</div></div>
          <div class="kpi"><div class="v">$1,500</div><div class="l">mediana por noche</div></div>
          <div class="kpi"><div class="v">3</div><div class="l">segmentos de oferta</div></div>
        </div>
        <div class="meta">
          <p><strong>Dashboard:</strong> <span class="blue">{URL}</span></p>
          <p><strong>Repositorio:</strong> <span class="blue">{REPO}</span></p>
          <p><strong>Fuente:</strong> Inside Airbnb, Ciudad de México, corte 2026-09-23.</p>
          <p><strong>Fecha del informe:</strong> diciembre de 2026.</p>
        </div>
      </div>
    </div>

    <div class="section">
      <p class="kicker">Contenido</p>
      <h1>Qué encontrarás en este informe</h1>
      <div class="toc">
        <div>1. Situación y pregunta de decisión <span>3</span></div>
        <div>2. Datos, cobertura y privacidad <span>4</span></div>
        <div>3. Metodología y cálculos <span>6</span></div>
        <div>4. Resultados principales <span>13</span></div>
        <div>5. El dashboard, pestaña por pestaña <span>15</span></div>
        <div>6. Cómo se obtiene cada valor <span>22</span></div>
        <div>7. Interpretación y conclusiones <span>23</span></div>
        <div>8. Recomendaciones por perfil <span>24</span></div>
        <div>9. Límites, ética y privacidad <span>25</span></div>
        <div>10. Reproducción, archivos y referencias <span>26</span></div>
      </div>
      <div class="orangebox" style="margin-top:18px;">
        <p class="kicker" style="color:#F2A65A;">Resumen ejecutivo</p>
        <p>El precio típico de un anuncio en la CDMX es <strong>$1,500 por noche</strong>, pero la media es <strong>$2,039</strong>: la diferencia proviene de una cola de anuncios de lujo. Los alojamientos completos se anuncian <strong>$1,229 más caros</strong> que los cuartos privados (IC 95%: $1,188–$1,269; p &lt; 0.001; d = 0.65). La capacidad se asocia de forma positiva y moderada con el precio: <strong>+$442 por huésped</strong>, r = 0.535, R² = 28.6%. K-means con k = 3 separa tres perfiles: <strong>departamento completo estándar</strong> (53.4%), <strong>oferta económica compacta</strong> (41.3%) y <strong>casas grandes para grupos</strong> (5.4%).</p>
      </div>
      <div class="grid3" style="margin-top:14px;">
        <div class="metric"><div class="v">$1,828</div><div class="l">mediana completo</div><div class="n">vs $849 privado</div></div>
        <div class="metric"><div class="v">0.10 → 0.53</div><div class="l">correlación capacidad-precio</div><div class="n">antes y después de limpiar</div></div>
        <div class="metric"><div class="v">7.4%</div><div class="l">atípicos con regla de Tukey</div><div class="n">casi todos en la cola alta</div></div>
      </div>
      <p class="caption">Este informe se apoya en el mismo pipeline que alimenta la app. Las cifras se pueden reproducir con <code>analysis.py</code> y se muestran en vivo en el dashboard.</p>
    </div>

    <div class="section">
      <p class="kicker">1 · Situación</p>
      <h1>Una decisión de negocio con datos reales</h1>
      <p class="lead">Un anfitrión que evalúa entrar al mercado de rentas de corta estancia en la Ciudad de México debe decidir <strong>qué tipo de alojamiento ofrecer, en qué alcaldía ubicarlo y a qué precio por noche</strong>. La oferta es heterogénea: capacidad, tipo de espacio, zona y actividad del anuncio se combinan de formas distintas.</p>
      <div class="orangebox keep">
        <p class="kicker" style="color:#F2A65A;">Pregunta de decisión</p>
        <p style="font-size:12pt; font-weight:700; margin:0;">¿Qué combinación de tipo de alojamiento, capacidad y alcaldía ofrece una posición competitiva en el mercado de Airbnb de la CDMX, y qué segmentos de oferta permiten fijar una estrategia de precio diferenciada?</p>
      </div>
      <h2>Por qué este dataset responde la pregunta</h2>
      <p>Contiene el precio anunciado, el tipo de espacio, la capacidad, la ubicación y la actividad de cada anuncio. Permite comparar subgrupos, estimar relaciones y construir segmentos accionables sin salir de la unidad de análisis que toma la decisión: <strong>el anuncio</strong>.</p>
      <div class="grid3">
        <div class="card"><p class="kicker">01 · Tipo</p><p><strong>Casa o departamento completo, cuarto privado, compartido u hotel.</strong></p><p class="small muted">El tipo de espacio cambia la propuesta de valor y el precio.</p></div>
        <div class="card"><p class="kicker blue">02 · Zona</p><p><strong>16 alcaldías con niveles de precio y composición muy distintos.</strong></p><p class="small muted">La ubicación es una decisión central del anfitrión.</p></div>
        <div class="card"><p class="kicker">03 · Precio</p><p><strong>Precio anunciado por noche en pesos mexicanos.</strong></p><p class="small muted">No es el precio efectivamente pagado; es la referencia pública.</p></div>
      </div>
      <h2>Alcance y unidad de análisis</h2>
      <p>La unidad es el anuncio activo en Airbnb. El corte es transversal: una fotografía del 23 de septiembre de 2026. No se busca predecir el futuro ni estimar causalidad; se busca describir el mercado, comparar grupos y segmentar la oferta para apoyar una decisión.</p>
      <p class="small muted">Audiencia: un anfitrión nuevo o un equipo que evalúa entrar al mercado. El lenguaje del dashboard está orientado a decisión, no a reporte técnico.</p>
    </div>

    <div class="section">
      <p class="kicker">2 · Datos</p>
      <h1>Datos, cobertura y privacidad</h1>
      <p>El archivo <code>data/listings_cdmx.csv</code> contiene <strong>30,468 anuncios y 17 variables</strong>, seleccionadas de las 90 originales de Inside Airbnb. El corte incluye 16 alcaldías y cuatro tipos de cuarto.</p>
      <div class="grid4">
        <div class="metric"><div class="v">30,468</div><div class="l">anuncios en el corte</div></div>
        <div class="metric"><div class="v">28,360</div><div class="l">con precio registrado</div><div class="n">2,108 sin precio</div></div>
        <div class="metric"><div class="v">16</div><div class="l">alcaldías</div></div>
        <div class="metric"><div class="v">17</div><div class="l">variables analíticas</div></div>
      </div>
      <h2>Diccionario de variables</h2>
      {tabla(["Variable", "Tipo", "Descripción", "Uso"], filas_variables)}
      <p class="caption">El CSV no contiene <code>precio_num</code> ni <code>precio_limpio</code>; son columnas derivadas que el pipeline calcula al vuelo. La pestaña 7 muestra las 17 columnas originales del archivo anonimizado.</p>

      <div class="pagebreak"></div>
      <h2>Privacidad y minimización</h2>
      <div class="bluebox keep">
        <p class="kicker blue">Qué se eliminó y qué se transformó</p>
        <ul>
          <li><strong>Identificadores:</strong> se excluyeron <code>host_id</code>, <code>host_name</code>, <code>host_profile_id</code> y <code>license</code>.</li>
          <li><strong>Texto libre:</strong> no se incluyen nombre ni descripción del anuncio, ni URL pública.</li>
          <li><strong>Ubicación:</strong> las coordenadas se redondearon a 3 decimales (≈110 m); no se muestran direcciones exactas.</li>
          <li><strong>Agregación:</strong> los resultados se presentan por alcaldía, tipo de cuarto o segmento. Los anuncios individuales aparecen solo como ejemplos sin identificadores.</li>
          <li><strong>Descarga:</strong> la pestaña 7 permite descargar el archivo completo, que contiene únicamente las 17 variables anonimizadas.</li>
        </ul>
      </div>
      <p>La columna <code>anuncios_por_anfitrion</code> es un conteo, no un identificador. El proyecto no intenta reidentificar personas ni inferir información personal. El uso es académico y se atribuye a Inside Airbnb.</p>
      <h2>Riesgos y límites de la fuente</h2>
      <ul>
        <li>Datos de un raspado público; pueden estar desactualizados, duplicados o incompletos.</li>
        <li>El precio es el anunciado, no el precio efectivamente transaccionado.</li>
        <li>Airbnb no representa todo el mercado de hospedaje de la CDMX.</li>
        <li>La información de anfitrión se reduce a variables agregadas; no se perfilan personas.</li>
      </ul>
    </div>

    <div class="section">
      <p class="kicker">3 · Metodología</p>
      <h1>Metodología y cálculos</h1>
      <p class="lead">La limpieza se diseñó para resolver problemas reales del archivo, no para maquillar los resultados. Cada decisión se documenta y se puede reproducir con el mismo código que alimenta el dashboard.</p>

      <h2>3.1 Limpieza y faltantes</h2>
      {tabla(["Variable", "Faltantes", "%", "Tratamiento"], filas_faltantes(r))}
      <p><strong>Precio:</strong> es la variable objetivo; imputar 6.9% fabricaría el resultado que se quiere explicar. Se eliminan esas filas para los modelos y se conserva la mediana del mercado. Para reducir la influencia de las colas extremas se aplica <strong>winsorización P1–P99</strong>: los valores por debajo de <strong>$305</strong> o por encima de <strong>$13,476.25</strong> se recortan a esos límites; 567 valores se ven afectados. No se eliminan anuncios completos por ser atípicos.</p>
      <p><strong>Predictores:</strong> camas, recámaras, calificación y noches mínimas se imputan con la mediana porque hay pocos faltantes y la mediana es robusta. Reseñas por mes se imputa con cero, que significa “sin reseñas recientes”, no un valor desconocido. La estandarización z-score se usa solo para K-means, porque las distancias euclidianas requieren variables en la misma escala.</p>
      {figura("precio_antes_despues", "Antes y después de la limpieza del precio. La media baja de $2,340 a $2,039; la mediana se mantiene en $1,500.", r)}
      {tabla(["Indicador", "Datos crudos", "Datos limpios"], filas_impacto)}
      <p class="small muted">La limpieza no cambia la mediana, pero sí la lectura de la relación capacidad-precio: los valores extremos ocultaban la señal.</p>

      <h2>3.2 Estadística descriptiva</h2>
      <p>Se calculan media, mediana, desviación estándar, mínimo, máximo, rango, cuartiles y la regla de Tukey. La mediana es la referencia principal porque el precio tiene cola derecha; la media responde a los valores extremos.</p>
      <div class="grid2">
        <div class="card"><p class="kicker">Media</p><p><code>x̄ = Σx / n</code></p><p class="small muted">Sensible a valores extremos.</p></div>
        <div class="card"><p class="kicker">Mediana</p><p><code>P50</code>: valor central ordenado</p><p class="small muted">Robusta a la cola de lujo.</p></div>
        <div class="card"><p class="kicker">Desviación estándar</p><p><code>s = √(Σ(x − x̄)² / (n − 1))</code></p><p class="small muted">Dispersión en MXN.</p></div>
        <div class="card"><p class="kicker">Regla de Tukey</p><p><code>Q1 − 1.5·IQR</code> y <code>Q3 + 1.5·IQR</code></p><p class="small muted">Marca valores atípicos, no errores automáticos.</p></div>
      </div>
      {figura("precio_hist", "Distribución del precio limpio. La mediana es $1,500 y la media $2,039; la cola derecha explica la diferencia.", r)}
      <p>La regla de Tukey (Q1 = $942.20, Q3 = $2,326.63, IQR = $1,384.43) marca <strong>2,103 anuncios atípicos (7.4%)</strong>, casi todos en la cola alta. Son anuncios legítimos de lujo o propiedades grandes, no necesariamente errores.</p>
      {figura("alcaldias", "Precio mediano por alcaldía. Miguel Hidalgo ($1,880), Cuajimalpa ($1,797) y Cuauhtémoc ($1,700) lideran; Tláhuac ($644) e Iztapalapa ($813) cierran.", r)}

      <h2>3.3 Inferencia</h2>
      <p>Se contrasta si el precio medio difiere entre alojamientos completos y cuartos privados con una <strong>prueba t de Welch</strong> (no supone varianzas iguales). Se reporta el intervalo de confianza del 95% para la diferencia de medias, el valor p y el tamaño del efecto de Cohen.</p>
      <pre>t = (x̄₁ − x̄₂) / √(s₁²/n₁ + s₂²/n₂)
IC 95% = (x̄₁ − x̄₂) ± t_crítico × EE
d = (x̄₁ − x̄₂) / s_combinada</pre>
      {tabla(["Grupo", "n", "Media", "Mediana", "Desv. est."], filas_grupos)}
      <p>La diferencia es <strong>$1,229</strong> (IC 95%: $1,188–$1,269; t = 59.02; gl ≈ 25,610; p &lt; 0.001; d = 0.65). Es estadísticamente significativa y relevante en magnitud. La prueba sobre el logaritmo del precio también es significativa y estima una razón de <strong>2.11</strong> (IC 95%: 2.08–2.14): el precio de un completo es aproximadamente el doble que el de un privado, en términos geométricos.</p>
      {figura("boxplot_grupos", "Distribución del precio limpio por tipo de cuarto. La caja completa se desplaza hacia arriba; las medias se marcan con rombos.", r)}

      <h2>3.4 Regresión simple</h2>
      <p>Se estima por mínimos cuadrados ordinarios la relación entre capacidad y precio limpio. El modelo es descriptivo y asociativo; no incorpora amenidades, temporada ni ubicación fina.</p>
      <pre>precio = β₀ + β₁ × capacidad + ε
β₁ = $442.15 por huésped; β₀ = $514.07
r = 0.5346 (IC 95%: 0.526–0.543); R² = 0.2858; RMSE = $1,674.28</pre>
      <p>La capacidad explica <strong>28.6%</strong> de la variación del precio. El R² no es alto: el precio depende de muchas otras variables. Los residuos muestran heterocedasticidad (ρ de Spearman entre |residuo| y ajuste = 0.40), por lo que la inferencia sobre la pendiente es aproximada; las predicciones puntuales son gruesas.</p>
      {figura("dispersion_capacidad", "Capacidad y precio limpio con recta ajustada. La relación es positiva y moderada; hay mucha dispersión vertical.", r)}

      <h2>3.5 Segmentación con K-means</h2>
      <p>Se agrupan anuncios por características de oferta y actividad, <strong>sin incluir el precio</strong> en la matriz. Así los segmentos describen perfiles de oferta y luego se comparan sus precios, evitando una segmentación circular.</p>
      <ul>
        <li>Variables: capacidad, recámaras, camas, noches mínimas, disponibilidad, reseñas acumuladas, reseñas por mes, anuncios del anfitrión y tipo completo.</li>
        <li>Transformaciones: logaritmo en variables de cola larga y estandarización z-score para que todas pesen igual en la distancia euclidiana.</li>
        <li>Selección de k: se evalúa k = 2 a 8 con el coeficiente de silueta; el máximo es k = 3 (<strong>0.197</strong>). La curva es plana y la separación es moderada, así que se elige por parsimonia e interpretabilidad.</li>
      </ul>
      {figura("silueta", "Coeficiente de silueta para k = 2…8. El máximo está en k = 3, seguido muy de cerca por k = 7 y k = 8.", r)}
      {tabla(["Segmento", "n", "Participación", "Mediana", "Media", "Capacidad media", "% completo", "Alcaldía principal"], filas_segmentos(r))}
      {figura("segmentos_burbuja", "Perfil de los tres segmentos: capacidad media vs precio mediano; el tamaño del punto representa el número de anuncios.", r)}
      <p>El segmento más grande es <strong>Departamento completo estándar</strong> (15,140; 53.4%), seguido por <strong>Oferta económica compacta</strong> (11,700; 41.3%) y <strong>Casas grandes para grupos</strong> (1,520; 5.4%). La silueta de 0.197 indica traslape: los segmentos son una herramienta descriptiva, no categorías naturales perfectas.</p>
    </div>

    <div class="section">
      <p class="kicker">4 · Resultados</p>
      <h1>Resultados principales</h1>
      <h2>4.1 El mercado: mediana $1,500 y cola de lujo</h2>
      <p>El precio limpio tiene <strong>media $2,039</strong>, <strong>mediana $1,500</strong>, desviación estándar $1,981, mínimo $305 y máximo $13,476.25. La media es $539 mayor que la mediana; la diferencia se explica por la cola de anuncios de lujo. Para fijar una referencia de precio, la mediana es más robusta que el promedio.</p>
      {tabla(["Alcaldía", "n", "Mediana", "Media"], filas_alcaldias(r))}
      <p class="caption">Se muestran las seis alcaldías con mediana más alta y las seis con mediana más baja. Las 16 están disponibles en la pestaña 2.</p>
      <p><strong>Lectura:</strong> Miguel Hidalgo, Cuajimalpa y Cuauhtémoc concentran la parte alta; Tláhuac, Milpa Alta e Iztapalapa, la baja. La comparación es descriptiva y no controla por tipo de cuarto ni capacidad.</p>

      <h2>4.2 Completo vs privado</h2>
      <p>Los alojamientos completos se anuncian en promedio <strong>$1,229 más caros</strong> que los cuartos privados (IC 95%: $1,188–$1,269; p &lt; 0.001; d = 0.65). La mediana es <strong>$1,828 vs $849</strong>, una brecha aún mayor en términos relativos. El tamaño del efecto es mediano; la diferencia es consistente, pero no implica causalidad.</p>
      <div class="grid3">
        <div class="metric"><div class="v">$1,229</div><div class="l">diferencia de medias</div></div>
        <div class="metric"><div class="v">$1,188–$1,269</div><div class="l">IC 95%</div><div class="n">no incluye cero</div></div>
        <div class="metric"><div class="v">0.65</div><div class="l">d de Cohen</div><div class="n">efecto mediano</div></div>
      </div>
      <p><strong>Interpretación:</strong> el tipo de espacio es un eje central de segmentación del mercado. Un cuarto privado compite en un rango de precio muy distinto al de un departamento completo; mezclarlos en un solo promedio oculta esa realidad.</p>

      <h2>4.3 Capacidad y precio</h2>
      <p>La regresión estima <strong>$442 adicionales por huésped</strong> (intercepto $514). La correlación es <strong>r = 0.535</strong> (IC 95%: 0.526–0.543) y <strong>R² = 28.6%</strong>. La relación es positiva y moderada: la capacidad importa, pero no determina el precio. La heterocedasticidad y la dependencia entre anuncios limitan la inferencia causal.</p>
      <p><strong>Lectura:</strong> el modelo sirve como referencia inicial en la calculadora, no como tasación. Para un precio más preciso hay que comparar con anuncios similares en tipo, alcaldía y calidad.</p>

      <h2>4.4 Segmentos de oferta</h2>
      {tabla(["Segmento", "n", "Participación", "Mediana", "Capacidad media", "% completo", "Alcaldía principal"], [[f[0], f[1], f[2], f[3], f[5], f[6], f[7]] for f in filas_segmentos(r)])}
      <p><strong>Departamento completo estándar:</strong> 15,140 anuncios (53.4%), mediana $1,569, capacidad media 3.4; 83% son completos. Es el segmento más competido; la diferenciación debe venir por servicio, limpieza y reseñas.</p>
      <p><strong>Oferta económica compacta:</strong> 11,700 anuncios (41.3%), mediana $1,210, capacidad media 2.5; mezcla de cuartos privados (55%) y departamentos pequeños. Compite por viajeros individuales y estancias de trabajo.</p>
      <p><strong>Casas grandes para grupos:</strong> 1,520 anuncios (5.4%), mediana $4,423, capacidad media 10.6; 93% completos. El precio se cobra por la propiedad, no por persona; el foco son familias y grupos.</p>

      <h2>4.5 Síntesis</h2>
      <div class="bluebox keep">
        <ol>
          <li>La mediana ($1,500) es la referencia típica; la media ($2,039) está inflada por la cola de lujo.</li>
          <li>El tipo de espacio separa el mercado: completo $1,828 vs privado $849 de mediana.</li>
          <li>La capacidad se asocia con el precio (+$442 por huésped), pero explica solo 28.6% de la variación.</li>
          <li>K-means resume la oferta en tres perfiles con estrategias distintas y traslape moderado.</li>
        </ol>
      </div>
    </div>

    <div class="section">
      <p class="kicker">5 · Dashboard</p>
      <h1>El dashboard, pestaña por pestaña</h1>
      <p class="lead">La app está publicada en <span class="blue">{URL}</span> y tiene siete pestañas. Los filtros de la barra lateral aplican a la exploración; la inferencia y la segmentación usan todos los datos limpios para conservar potencia estadística.</p>

      <h2>5.1 Situación y datos</h2>
      {captura("01_situacion.png", "Pestaña 1: situación, KPIs, diccionario, protocolo de privacidad, mapa y vista previa.")}
      <p><strong>Qué muestra:</strong> la pregunta de decisión, los KPIs del corte, el diccionario de las 17 variables, el protocolo ético, un mapa contextual y ocho anuncios de ejemplo. <strong>Qué se puede hacer:</strong> leer el contexto y verificar la fuente antes de explorar. <strong>Cómo se calcula:</strong> los KPIs son conteos directos; la mediana usa el precio winsorizado; el mapa muestrea 4,000 anuncios con coordenadas redondeadas; la vista previa muestrea 8 filas.</p>

      <div class="pagebreak"></div>
      <h2>5.2 Exploración</h2>
      {captura("02_exploracion.png", "Pestaña 2: filtros, KPIs, histograma, caja, Tukey y comparación por subgrupos.")}
      <p><strong>Qué muestra:</strong> distribución del precio, dispersión, valores atípicos y comparación por alcaldía, tipo de cuarto y superhost. <strong>Qué se puede hacer:</strong> filtrar por alcaldía, tipo de cuarto y rango de precio; el tablero recalcula KPIs, histograma y caja. <strong>Cómo se calcula:</strong> media, mediana, desviación estándar, rango y cuartiles sobre los datos filtrados; la regla de Tukey usa Q1, Q3 e IQR. Los filtros no cambian la inferencia ni los segmentos.</p>

      <div class="pagebreak"></div>
      <h2>5.3 Limpieza</h2>
      {captura("03_limpieza.png", "Pestaña 3: faltantes, decisiones de limpieza, límites P1–P99 y tabla de impacto.")}
      <p><strong>Qué muestra:</strong> el diagnóstico de faltantes, la justificación de cada tratamiento, los límites de winsorización y el impacto de la limpieza en media, diferencia de medias, correlación y R². <strong>Qué se puede hacer:</strong> comparar antes/después y entender por qué no se imputa el precio. <strong>Cómo se calcula:</strong> mediana para predictores; cero con significado para reseñas por mes; P1–P99 para el precio; z-score solo para K-means.</p>

      <div class="pagebreak"></div>
      <h2>5.4 Inferencia</h2>
      {captura("04_inferencia.png", "Pestaña 4: hipótesis, prueba t de Welch, IC 95%, tamaño del efecto, regresión y supuestos.")}
      <p><strong>Qué muestra:</strong> la comparación de precios completo vs privado, la regresión capacidad-precio, la robustez logarítmica y los diagnósticos de supuestos. <strong>Qué se puede hacer:</strong> leer los cinco indicadores de la prueba t y el modelo; abrir la verificación de supuestos. <strong>Cómo se calcula:</strong> t de Welch, IC 95%, d de Cohen, Pearson, R² y RMSE; la app advierte heterocedasticidad, colas no normales y dependencia entre anuncios.</p>

      <div class="pagebreak"></div>
      <h2>5.5 Segmentos</h2>
      {captura("05_segmentos.png", "Pestaña 5: curva de silueta, selector de k, perfiles, proyección PCA y lectura de cada segmento.")}
      <p><strong>Qué muestra:</strong> la curva de silueta, el k elegido, los perfiles de los segmentos, una proyección PCA y la acción sugerida para cada uno. <strong>Qué se puede hacer:</strong> cambiar k con el selector y ver cómo cambian los perfiles; comparar la silueta. <strong>Cómo se calcula:</strong> z-score de las variables de oferta, K-means con semilla 42, silueta sobre una muestra de 8,000 anuncios y PCA solo para visualizar.</p>

      <div class="pagebreak"></div>
      <h2>5.6 Recomendaciones</h2>
      {captura("06_recomendaciones.png", "Pestaña 6: historia, hallazgos, recomendación por perfil y calculadora de precio.")}
      <p><strong>Qué muestra:</strong> la narrativa en una frase, tres hallazgos, tres recomendaciones por perfil y una calculadora de precio. <strong>Qué se puede hacer:</strong> elegir tipo, capacidad y alcaldía para obtener una predicción y compararla con la mediana observada del cruce. <strong>Cómo se calcula:</strong> la predicción usa la regresión capacidad-precio; el rango usa el RMSE; la mediana del cruce se calcula con al menos 10 anuncios.</p>

      <div class="pagebreak"></div>
      <h2>5.7 Datos completos</h2>
      {captura("07_datos_tabla.png", "Pestaña 7: tabla completa filtrada por Cuauhtémoc, con 14,166 anuncios, paginación, selección de columnas y descarga del CSV anonimizado.")}
      <p><strong>Qué muestra:</strong> la tabla completa que alimenta el dashboard, con 30,468 filas y 17 columnas, además de las columnas excluidas y el protocolo de privacidad. <strong>Qué se puede hacer:</strong> buscar por alcaldía, tipo de propiedad, tipo de cuarto o superhost; elegir columnas; recorrer todas las filas por páginas de 100, 250, 500 o 1,000; descargar el CSV anonimizado. <strong>Cómo se calcula:</strong> la tabla es el archivo <code>data/listings_cdmx.csv</code>; no hay nombres, IDs, licencia ni URL. Las coordenadas se muestran redondeadas a 3 decimales.</p>
    </div>

    <div class="section">
      <p class="kicker">6 · Trazabilidad</p>
      <h1>Cómo se obtiene cada valor</h1>
      <p>La siguiente tabla conecta cada cifra visible en la app con su cálculo y la pestaña donde se puede verificar. Todos los cálculos se ejecutan en <code>analysis.py</code> y se cachean en la app para no repetir el trabajo en cada interacción.</p>
      {tabla(["Valor", "Resultado", "Cómo se obtiene", "Dónde se ve"], filas_valores)}
      <h2>Funciones del pipeline</h2>
      <div class="grid2">
        <div class="card"><p class="kicker">Carga y limpieza</p><p><code>cargar_datos()</code>, <code>parsear_precio()</code>, <code>limpiar_datos()</code></p><p class="small muted">Lee el CSV, convierte el precio y aplica imputación y winsorización.</p></div>
        <div class="card"><p class="kicker">Descriptiva</p><p><code>resumen_descriptivo()</code>, <code>regla_tukey()</code>, <code>comparar_grupos()</code></p><p class="small muted">Calcula estadísticas y valores atípicos.</p></div>
        <div class="card"><p class="kicker">Inferencia</p><p><code>prueba_t()</code>, <code>regresion_lineal()</code></p><p class="small muted">t de Welch, IC, d de Cohen, Pearson, R² y diagnósticos.</p></div>
        <div class="card"><p class="kicker">Segmentación</p><p><code>matriz_segmentacion()</code>, <code>escanear_siluetas()</code>, <code>ajustar_segmentos()</code></p><p class="small muted">K-means, silueta, perfiles y PCA.</p></div>
      </div>
    </div>

    <div class="section">
      <p class="kicker">7 · Conclusiones</p>
      <h1>Interpretación y conclusiones</h1>
      <p class="lead">El análisis no produce una predicción perfecta; produce una decisión mejor informada. Estas son las conclusiones que sostienen los datos.</p>
      <h2>Lo que muestran los resultados</h2>
      <ol>
        <li><strong>El valor típico es $1,500, no $2,039.</strong> La media está inflada por la cola de anuncios de lujo; para fijar una referencia, la mediana es más robusta.</li>
        <li><strong>El tipo de espacio es una decisión de precio.</strong> Los completos se anuncian $1,229 más caros en promedio y casi el doble en mediana ($1,828 vs $849).</li>
        <li><strong>La capacidad importa, pero no lo explica todo.</strong> Cada huésped se asocia con +$442 y la capacidad explica 28.6% de la variación; zona, amenidades y calidad completan la historia.</li>
        <li><strong>Hay tres formas de competir.</strong> La oferta económica compacta, el departamento completo estándar y las casas grandes para grupos requieren precios y acciones distintas.</li>
        <li><strong>La limpieza cambió la lectura.</strong> La correlación capacidad-precio pasó de 0.10 a 0.53 al reducir la influencia de los valores extremos; sin documentar ese paso, la conclusión habría sido equivocada.</li>
      </ol>
      <div class="orangebox keep">
        <p class="kicker" style="color:#F2A65A;">Conclusión de decisión</p>
        <p style="margin:0;">Un anfitrión nuevo debe elegir el segmento que puede atender bien antes de copiar un precio. Si tiene un cuarto o un departamento pequeño, compite en oferta económica con ubicación y reseñas. Si tiene un departamento de 1–3 recámaras, entra al segmento estándar con precio cercano a la mediana y diferenciación por servicio. Si tiene una casa de 4+ recámaras, apunta a grupos y cobra por la propiedad completa.</p>
      </div>
      <h2>Lo que no se puede concluir</h2>
      <p>No se puede afirmar que aumentar la capacidad cause un aumento del precio, ni que el tipo de cuarto sea la única causa de la brecha. El corte es transversal, el precio es el anunciado y faltan variables relevantes. Las conclusiones son asociativas y descriptivas.</p>
    </div>

    <div class="section">
      <p class="kicker">8 · Recomendaciones</p>
      <h1>Recomendaciones por perfil</h1>
      {tabla(["Perfil", "Mediana de referencia", "Acción", "Riesgo a vigilar"], filas_recomendaciones(r))}
      <div class="grid3">
        <div class="card"><p class="kicker blue">Presupuesto limitado</p><p><strong>Oferta económica compacta</strong></p><p class="big red" style="font-size:20pt;font-weight:700;">$1,210</p><p>Cuarto privado o departamento pequeño en zonas consolidadas. Competir por ubicación, check-in ágil y reseñas; no entrar en guerra de precios.</p><p class="small muted">Riesgo: competir solo por precio y deteriorar la calidad.</p></div>
        <div class="card"><p class="kicker">Departamento de 1 a 3 recámaras</p><p><strong>Departamento completo estándar</strong></p><p class="big red" style="font-size:20pt;font-weight:700;">$1,569</p><p>El segmento más grande. Diferenciarse por limpieza, amenidades, flexibilidad de estancia y calidad de reseñas.</p><p class="small muted">Riesgo: quedar en el medio sin diferenciación.</p></div>
        <div class="card"><p class="kicker" style="color:#F2A65A;">Propiedad de 4+ recámaras</p><p><strong>Casas grandes para grupos</strong></p><p class="big red" style="font-size:20pt;font-weight:700;">$4,423</p><p>Enfocar familias y grupos; destacar capacidad, camas y fines de semana; cobrar por la propiedad completa.</p><p class="small muted">Riesgo: competir por persona y regalar margen.</p></div>
      </div>
      <h2>Cómo usar la calculadora</h2>
      <p>La pestaña 6 combina tipo de alojamiento, capacidad y alcaldía. La predicción usa solo capacidad y el rango refleja el RMSE; la mediana observada del cruce es una referencia más directa cuando hay al menos 10 anuncios. Usar la calculadora como punto de partida, no como precio final.</p>
      <h2>Qué revisar antes de publicar</h2>
      <ul>
        <li>Comparar con anuncios similares en la misma alcaldía y tipo de cuarto.</li>
        <li>Revisar fotos, limpieza, amenidades y reglas de estancia.</li>
        <li>Ajustar por temporada y eventos; el corte no captura estacionalidad.</li>
        <li>Medir ocupación y reseñas después de lanzar; iterar el precio.</li>
      </ul>
    </div>

    <div class="section">
      <p class="kicker">9 · Límites y ética</p>
      <h1>Lo que el análisis puede y no puede afirmar</h1>
      <h2>Límites metodológicos</h2>
      <ul>
        <li><strong>Corte transversal:</strong> no hay serie de tiempo ni estacionalidad.</li>
        <li><strong>Precio anunciado:</strong> no es el precio efectivamente pagado; puede haber descuentos y cargos.</li>
        <li><strong>Variables omitidas:</strong> amenidades, ubicación fina, calidad, competencia local y ocupación.</li>
        <li><strong>Dependencia:</strong> varios anuncios pueden pertenecer al mismo anfitrión; la inferencia trata cada anuncio como independiente.</li>
        <li><strong>Segmentos:</strong> son descriptivos y se traslapan; no son categorías naturales exactas.</li>
        <li><strong>Causalidad:</strong> las relaciones son asociativas; no se estiman efectos causales.</li>
      </ul>
      <h2>Privacidad y uso responsable</h2>
      <div class="bluebox">
        <ul>
          <li>Sin nombres, IDs de anfitrión, licencias ni URL del anuncio.</li>
          <li>Coordenadas redondeadas a 3 decimales (≈110 m); no se muestran direcciones exactas.</li>
          <li>Resultados agregados; no se perfila a personas ni se intenta reidentificar.</li>
          <li>Uso académico con atribución a Inside Airbnb; no uso comercial.</li>
        </ul>
      </div>
      <h2>Próximos pasos</h2>
      <ul>
        <li>Incorporar calendario y ocupación para estimar ingresos, no solo precio.</li>
        <li>Agregar amenidades y calidad para reducir el error del modelo.</li>
        <li>Repetir el análisis con varios cortes para observar tendencias.</li>
        <li>Diseñar un experimento o un cuasi-experimento para estimar causalidad.</li>
      </ul>
    </div>

    <div class="section">
      <p class="kicker">10 · Reproducción</p>
      <h1>Reproducción, archivos y referencias</h1>
      <h2>Archivos del proyecto</h2>
      <table>
        <thead><tr><th>Archivo</th><th>Función</th></tr></thead>
        <tbody>
          <tr><td><code>app.py</code></td><td>Dashboard Streamlit de siete pestañas.</td></tr>
          <tr><td><code>analysis.py</code></td><td>Limpieza, descriptiva, t-test, regresión, silueta y K-means.</td></tr>
          <tr><td><code>data/listings_cdmx.csv</code></td><td>30,468 anuncios y 17 variables anonimizadas.</td></tr>
          <tr><td><code>scripts/prepare_data.py</code></td><td>Descarga, selección de columnas y anonimización.</td></tr>
          <tr><td><code>scripts/entregables_utils.py</code></td><td>Cálculos compartidos y gráficas de los entregables.</td></tr>
          <tr><td><code>scripts/generar_presentacion.py</code></td><td>Genera la presentación PPTX y su versión PDF.</td></tr>
          <tr><td><code>scripts/generar_informe.py</code></td><td>Genera este informe PDF.</td></tr>
          <tr><td><code>README.md</code></td><td>Documentación, rúbrica, resultados y guion.</td></tr>
        </tbody>
      </table>
      <h2>Comandos</h2>
      <pre>python3 -m pip install -r requirements.txt
streamlit run app.py
python3 analysis.py
python3 scripts/generar_presentacion.py
python3 scripts/generar_informe.py</pre>
      <h2>Referencias</h2>
      <ul>
        <li>Inside Airbnb. <em>Ciudad de México, listings.csv.gz</em>, corte 2026-09-23. <span class="blue">https://insideairbnb.com/get-the-data/</span></li>
        <li>Streamlit. <em>Streamlit Community Cloud</em>. <span class="blue">https://streamlit.io/cloud</span></li>
        <li>McKinney, W. <em>Python for Data Analysis</em>. Pandas.</li>
        <li>scikit-learn. <em>K-means clustering</em> y <em>silhouette_score</em>.</li>
        <li>SciPy. <em>ttest_ind</em> y <em>linregress</em>.</li>
        <li>Plotly. <em>Plotly for Python</em>.</li>
      </ul>
      <div class="orangebox keep">
        <p class="kicker" style="color:#F2A65A;">Entrega</p>
        <p><strong>Dashboard:</strong> <span class="blue">{URL}</span><br>
        <strong>Repositorio:</strong> <span class="blue">{REPO}</span></p>
        <p class="small">Proyecto final INC-2505 · Análisis y exploración de datos · Diciembre de 2026.</p>
      </div>
    </div>
    """
    return f"<!doctype html><html lang='es'><head><meta charset='utf-8'><title>Informe Airbnb CDMX · INC-2505</title><style>{CSS}</style></head><body>{contenido}</body></html>"


def main():
    eu.ENTREGABLES.mkdir(parents=True, exist_ok=True)
    r = eu.cargar_resultados()
    r["graficas"] = eu.generar_graficas(r)
    html = construir_html(r)
    HTML.write_text(html, encoding="utf-8")
    with sync_playwright() as p:
        navegador = p.chromium.launch(
            executable_path="/home/tukanazo/.cache/ms-playwright/chromium-1169/chrome-linux/chrome",
            headless=True,
            args=["--no-sandbox"],
        )
        pagina = navegador.new_page()
        pagina.set_content(html, wait_until="load")
        pagina.pdf(
            path=str(PDF),
            prefer_css_page_size=True,
            print_background=True,
            display_header_footer=True,
            header_template="<div></div>",
            footer_template=(
                "<div style='width:100%; font-family: Liberation Sans, Arial, sans-serif; font-size:8px;"
                " color:#6b6f76; padding:0 15mm; display:flex; justify-content:space-between;'>"
                "<span>INC-2505 · Airbnb CDMX · Informe del dashboard</span>"
                "<span><span class='pageNumber'></span> / <span class='totalPages'></span></span>"
                "</div>"
            ),
            margin={"top": "14mm", "right": "15mm", "bottom": "18mm", "left": "15mm"},
        )
        navegador.close()
    HTML.unlink(missing_ok=True)
    print(f"PDF: {PDF} ({PDF.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
