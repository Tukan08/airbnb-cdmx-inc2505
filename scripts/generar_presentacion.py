from pathlib import Path
import sys

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt
from playwright.sync_api import sync_playwright

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR / "scripts"))

import entregables_utils as eu

URL = "https://proyectofina.streamlit.app/"
REPO = "https://github.com/Tukan08/airbnb-cdmx-inc2505"
FECHA = "Diciembre de 2026"
SALIDA = eu.ENTREGABLES
PPTX = SALIDA / "presentacion_airbnb_cdmx.pptx"
PDF = SALIDA / "presentacion_airbnb_cdmx.pdf"

COL = {k: RGBColor.from_string(v.replace("#", "")) for k, v in eu.PALETA.items()}


def rect(slide, x, y, w, h, fill, line=None, redondeado=False):
    forma = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE if redondeado else MSO_SHAPE.RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(w),
        Inches(h),
    )
    forma.fill.solid()
    forma.fill.fore_color.rgb = fill
    if line is None:
        forma.line.fill.background()
    else:
        forma.line.color.rgb = line
        forma.line.width = Pt(1)
    forma.shadow.inherit = False
    if redondeado:
        forma.adjustments[0] = 0.08
    return forma


def texto(
    slide,
    x,
    y,
    w,
    h,
    contenido,
    size=14,
    bold=False,
    color=None,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    italic=False,
    interlineado=1.0,
):
    caja = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = caja.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    parrafo = tf.paragraphs[0]
    parrafo.alignment = align
    parrafo.line_spacing = interlineado
    run = parrafo.add_run()
    run.text = contenido
    fuente = run.font
    fuente.name = "Arial"
    fuente.size = Pt(size)
    fuente.bold = bold
    fuente.italic = italic
    fuente.color.rgb = color or COL["texto"]
    return caja


def parrafos(slide, x, y, w, h, items, size=12, color=None, space=5, interlineado=1.1):
    caja = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = caja.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    for indice, item in enumerate(items):
        parrafo = tf.paragraphs[0] if indice == 0 else tf.add_paragraph()
        parrafo.text = item
        parrafo.space_after = Pt(space)
        parrafo.line_spacing = interlineado
        parrafo.font.name = "Arial"
        parrafo.font.size = Pt(size)
        parrafo.font.color.rgb = color or COL["texto"]
    return caja


def tarjeta_metrica(slide, x, y, w, h, valor, etiqueta, nota=None, color=None):
    rect(slide, x, y, w, h, COL["fondo"], line=COL["linea"], redondeado=True)
    texto(slide, x + 0.2, y + 0.14, w - 0.4, 0.55, valor, 24, True, color or COL["texto"])
    texto(slide, x + 0.2, y + 0.72, w - 0.4, 0.3, etiqueta, 9, False, COL["gris"])
    if nota:
        texto(slide, x + 0.2, y + h - 0.32, w - 0.4, 0.25, nota, 7.5, False, COL["gris"])


def agregar_imagen(slide, ruta, x, y, w, h, borde=True):
    with Image.open(ruta) as imagen:
        ancho_px, alto_px = imagen.size
    proporcion = ancho_px / alto_px
    ancho = w
    alto = ancho / proporcion
    if alto > h:
        alto = h
        ancho = alto * proporcion
    izq = x + (w - ancho) / 2
    arriba = y + (h - alto) / 2
    if borde:
        rect(slide, izq - 0.03, arriba - 0.03, ancho + 0.06, alto + 0.06, COL["fondo"], line=COL["linea"], redondeado=True)
    slide.shapes.add_picture(str(ruta), Inches(izq), Inches(arriba), Inches(ancho), Inches(alto))


def cabecera(slide, kicker, titulo):
    rect(slide, 0, 0, 13.333, 0.08, COL["rojo"])
    texto(slide, 0.65, 0.33, 12.0, 0.28, kicker.upper(), 9.5, True, COL["rojo"])
    texto(slide, 0.65, 0.62, 12.0, 0.62, titulo, 26, True, COL["texto"])
    rect(slide, 0.65, 1.38, 12.03, 0.012, COL["linea"])


def pie(slide, numero):
    rect(slide, 0.65, 7.08, 12.03, 0.01, COL["linea"])
    texto(slide, 0.65, 7.15, 8.5, 0.2, "INC-2505 · Airbnb CDMX · Proyecto final", 7.5, False, COL["gris"])
    texto(slide, 12.1, 7.15, 0.6, 0.2, f"{numero:02d}", 7.5, True, COL["gris"], PP_ALIGN.RIGHT)


def nueva_diapositiva(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    fondo = slide.background.fill
    fondo.solid()
    fondo.fore_color.rgb = COL["fondo"]
    return slide


def notas(slide, contenido):
    slide.notes_slide.notes_text_frame.text = contenido


def tabla(slide, x, y, w, h, encabezados, filas, tamanio=9, anchos=None):
    forma = slide.shapes.add_table(
        len(filas) + 1,
        len(encabezados),
        Inches(x),
        Inches(y),
        Inches(w),
        Inches(h),
    )
    tabla_obj = forma.table
    tabla_obj.first_row = True
    tabla_obj.horz_banding = False
    if anchos:
        for indice, ancho in enumerate(anchos):
            tabla_obj.columns[indice].width = Inches(ancho)
    for indice, encabezado in enumerate(encabezados):
        celda = tabla_obj.cell(0, indice)
        celda.fill.solid()
        celda.fill.fore_color.rgb = COL["rojo"]
        celda.margin_left = Inches(0.08)
        celda.margin_right = Inches(0.06)
        celda.margin_top = Inches(0.04)
        celda.margin_bottom = Inches(0.04)
        parrafo = celda.text_frame.paragraphs[0]
        parrafo.text = str(encabezado)
        parrafo.font.name = "Arial"
        parrafo.font.size = Pt(tamanio)
        parrafo.font.bold = True
        parrafo.font.color.rgb = COL["fondo"]
    for indice_fila, fila in enumerate(filas, start=1):
        for indice, valor in enumerate(fila):
            celda = tabla_obj.cell(indice_fila, indice)
            celda.fill.solid()
            celda.fill.fore_color.rgb = COL["fondo"] if indice_fila % 2 else COL["fondo_suave"]
            celda.margin_left = Inches(0.08)
            celda.margin_right = Inches(0.06)
            celda.margin_top = Inches(0.035)
            celda.margin_bottom = Inches(0.035)
            parrafo = celda.text_frame.paragraphs[0]
            parrafo.text = str(valor)
            parrafo.font.name = "Arial"
            parrafo.font.size = Pt(tamanio)
            parrafo.font.color.rgb = COL["texto"]
    return tabla_obj


def construir_pptx(r):
    crudo = r["crudo"]
    limpio = r["limpio"]
    modelo = r["modelo"]
    t = r["t"]
    reg = r["reg"]
    perfil = r["segmentos"]["perfil"]
    silueta = r["segmentos"]["silueta"]
    tukey = r["tukey"]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.core_properties.title = "Airbnb en CDMX: ¿dónde y qué conviene ofrecer?"
    prs.core_properties.subject = "Proyecto final INC-2505"
    prs.core_properties.author = "Tukan08"

    slide = nueva_diapositiva(prs)
    rect(slide, 0, 0, 0.22, 7.5, COL["rojo"])
    texto(slide, 0.75, 0.7, 7.0, 0.3, "PROYECTO FINAL · INC-2505 · ANÁLISIS Y EXPLORACIÓN DE DATOS", 9.5, True, COL["rojo"])
    texto(slide, 0.75, 1.15, 7.1, 1.7, "Airbnb en CDMX:", 36, True, COL["texto"])
    texto(slide, 0.75, 1.85, 7.1, 1.7, "¿dónde y qué conviene ofrecer?", 34, True, COL["texto"])
    texto(
        slide,
        0.75,
        2.95,
        6.7,
        1.3,
        "Una decisión de negocio analizada con 30,468 anuncios: tipo de alojamiento, zona y precio.",
        16,
        False,
        COL["gris"],
    )
    texto(slide, 0.75, 5.55, 6.5, 0.3, "Fuente: Inside Airbnb · corte 2026-09-23", 10, False, COL["gris"])
    texto(slide, 0.75, 5.9, 6.5, 0.3, "Dashboard:", 10, True, COL["texto"])
    texto(slide, 1.55, 5.9, 6.2, 0.3, URL, 10, False, COL["azul"])
    texto(slide, 0.75, 6.75, 6.5, 0.3, FECHA, 9.5, False, COL["gris"])

    panel = rect(slide, 8.45, 0, 4.88, 7.5, COL["rojo"])
    texto(slide, 9.0, 0.8, 3.8, 0.3, "EL MERCADO EN NÚMEROS", 9.5, True, COL["fondo"])
    texto(slide, 9.0, 1.35, 3.8, 0.95, "30,468", 54, True, COL["fondo"])
    texto(slide, 9.0, 2.22, 3.4, 0.3, "anuncios analizados", 11, False, COL["fondo"])
    rect(slide, 9.0, 2.75, 3.4, 0.01, COL["fondo"])
    texto(slide, 9.0, 3.0, 3.4, 0.5, "16", 28, True, COL["fondo"])
    texto(slide, 9.0, 3.42, 3.4, 0.3, "alcaldías", 10, False, COL["fondo"])
    texto(slide, 9.0, 3.95, 3.4, 0.5, "17", 28, True, COL["fondo"])
    texto(slide, 9.0, 4.37, 3.4, 0.3, "variables analíticas", 10, False, COL["fondo"])
    texto(slide, 9.0, 4.9, 3.4, 0.5, "7", 28, True, COL["fondo"])
    texto(slide, 9.0, 5.32, 3.4, 0.3, "pestañas interactivas", 10, False, COL["fondo"])
    texto(slide, 9.0, 6.5, 3.5, 0.5, "Datos anonimizados\nUso académico", 8.5, False, COL["fondo"])
    notas(
        slide,
        "Abrir con la pregunta: un anfitrión que evalúa entrar al mercado de rentas cortas en CDMX "
        "debe decidir qué ofrecer, dónde y a qué precio. El proyecto usa 30,468 anuncios del corte "
        "de Inside Airbnb del 23 de septiembre de 2026. Explicar que el dashboard está en línea y "
        "que toda la evidencia se puede reproducir con el repositorio.",
    )

    slide = nueva_diapositiva(prs)
    cabecera(slide, "01 · Situación", "Una decisión de negocio con datos reales")
    texto(slide, 0.65, 1.65, 6.4, 0.3, "EL PROBLEMA", 9, True, COL["rojo"])
    texto(
        slide,
        0.65,
        2.0,
        6.4,
        2.2,
        "Un anfitrión nuevo debe decidir qué tipo de alojamiento ofrecer, en qué alcaldía ubicarlo "
        "y a qué precio por noche. La oferta es heterogénea y el precio no depende de una sola variable.",
        15,
        False,
        COL["texto"],
    )
    rect(slide, 0.65, 4.3, 6.4, 1.65, COL["crema"], line=COL["naranja"], redondeado=True)
    texto(slide, 0.9, 4.55, 5.9, 0.3, "PREGUNTA DE DECISIÓN", 8.5, True, COL["naranja"])
    texto(
        slide,
        0.9,
        4.9,
        5.9,
        0.9,
        "¿Qué combinación de tipo, capacidad y alcaldía permite competir y fijar una estrategia de precio diferenciada?",
        14,
        True,
        COL["texto"],
    )
    texto(slide, 0.65, 6.2, 6.4, 0.55, "Unidad de análisis: el anuncio. Cada fila representa una oferta publicada.", 10.5, False, COL["gris"])

    for indice, (titulo, detalle) in enumerate(
        [
            ("01  Tipo", "Casa o departamento completo, cuarto privado, compartido u hotel."),
            ("02  Zona", "16 alcaldías con niveles de precio y composición muy distintos."),
            ("03  Precio", "Precio anunciado por noche en pesos mexicanos; no precio pagado."),
        ]
    ):
        y = 1.7 + indice * 1.55
        rect(slide, 7.55, y, 5.1, 1.25, COL["fondo"], line=COL["linea"], redondeado=True)
        rect(slide, 7.55, y, 0.12, 1.25, COL["azul"] if indice == 1 else COL["rojo"])
        texto(slide, 7.85, y + 0.18, 0.95, 0.3, titulo[:2], 18, True, COL["rojo"])
        texto(slide, 8.55, y + 0.16, 3.9, 0.3, titulo[4:], 14, True, COL["texto"])
        texto(slide, 7.85, y + 0.55, 4.55, 0.55, detalle, 9.8, False, COL["gris"])
    pie(slide, 2)
    notas(
        slide,
        "El problema se plantea como una decisión, no como un ejercicio descriptivo. La unidad de "
        "análisis es el anuncio porque es la unidad sobre la que decide el anfitrión. Aclarar que el "
        "precio es el anunciado, no el efectivamente pagado, y que el corte es transversal.",
    )

    slide = nueva_diapositiva(prs)
    cabecera(slide, "02 · Los datos", "30,468 anuncios, 17 variables y cero identificadores")
    for indice, (valor, etiqueta) in enumerate(
        [("30,468", "anuncios"), ("17", "variables"), ("16", "alcaldías"), ("28,360", "con precio")]
    ):
        tarjeta_metrica(slide, 0.65 + indice * 3.08, 1.65, 2.85, 1.15, valor, etiqueta)
    texto(slide, 0.65, 3.15, 6.3, 3.2, "", 10)
    texto(slide, 0.65, 3.15, 6.3, 0.3, "FUENTE Y COBERTURA", 9, True, COL["rojo"])
    parrafos(
        slide,
        0.65,
        3.5,
        6.1,
        2.9,
        [
            "Inside Airbnb, Ciudad de México, corte del 23 de septiembre de 2026.",
            "Variables de precio, tipo de espacio, capacidad, ubicación y actividad del anuncio.",
            "Se conservaron 17 de 90 columnas por minimización de datos.",
            "28,360 anuncios tienen precio registrado; 2,108 no lo reportan.",
        ],
        11.5,
        COL["texto"],
        8,
    )
    rect(slide, 7.15, 3.15, 5.5, 3.15, COL["azul_fondo"], line=COL["azul"], redondeado=True)
    texto(slide, 7.4, 3.4, 4.9, 0.3, "PRIVACIDAD APLICADA", 9, True, COL["azul"])
    parrafos(
        slide,
        7.4,
        3.75,
        4.95,
        2.3,
        [
            "Sin host_id, host_name, host_profile_id ni license.",
            "Sin URL del anuncio ni texto libre.",
            "Coordenadas redondeadas a 3 decimales (≈110 m).",
            "Resultados agregados; no se intenta reidentificar personas.",
        ],
        10.5,
        COL["texto"],
        6,
    )
    texto(slide, 0.65, 6.55, 12.0, 0.3, "El dataset completo está disponible en la pestaña 7, con búsqueda, paginación y descarga anonimizada.", 9, False, COL["gris"])
    pie(slide, 3)
    notas(
        slide,
        "Presentar la fuente y el tamaño. Destacar la minimización: se eliminaron identificadores y "
        "se redondearon coordenadas. La base del proyecto no contiene nombres. El precio faltante no "
        "se imputa porque es la variable objetivo. La tabla completa está en la pestaña 7.",
    )

    slide = nueva_diapositiva(prs)
    cabecera(slide, "03 · Limpieza", "De datos crudos a una base analítica defendible")
    pasos = [
        ("01  Diagnóstico", "2,108 precios faltantes (6.9%) y 4,083 reseñas/calificación faltantes."),
        ("02  Imputación", "Mediana para camas, recámaras, calificación y noches mínimas."),
        ("03  Winsorización", "Precio acotado entre P1 y P99: $305 y $13,476; 567 valores recortados."),
        ("04  Resultado", "28,360 anuncios para modelar; la media baja de $2,340 a $2,039."),
    ]
    for indice, (titulo, detalle) in enumerate(pasos):
        x = 0.65 + indice * 3.06
        rect(slide, x, 1.6, 2.85, 1.75, COL["fondo"], line=COL["linea"], redondeado=True)
        rect(slide, x, 1.6, 2.85, 0.09, COL["rojo"] if indice == 3 else COL["azul"])
        texto(slide, x + 0.18, 1.82, 2.55, 0.3, titulo, 10.5, True, COL["texto"])
        texto(slide, x + 0.18, 2.2, 2.5, 0.95, detalle, 8.7, False, COL["gris"])
    agregar_imagen(slide, r["graficas"]["impacto_limpieza"], 0.65, 3.75, 6.55, 3.0)
    texto(slide, 7.55, 3.75, 0.3, 0.3, "", 9)
    texto(slide, 7.5, 3.78, 5.1, 0.3, "LECTURA", 9, True, COL["rojo"])
    parrafos(
        slide,
        7.5,
        4.12,
        5.1,
        2.55,
        [
            "La media y la desviación estándar son sensibles a los valores extremos.",
            "La mediana se mantiene en $1,500: el valor típico no cambia.",
            "La correlación capacidad-precio pasa de 0.10 a 0.53.",
            "El R² pasa de 0.01 a 0.29: los atípicos ocultaban la relación.",
        ],
        10.5,
        COL["texto"],
        6,
    )
    pie(slide, 4)
    notas(
        slide,
        "Explicar la lógica de limpieza: no se trata de maquillar, sino de documentar decisiones. "
        "El precio faltante se elimina porque es la variable objetivo. La winsorización reduce la "
        "influencia de las colas sin borrar anuncios legítimos. La mediana no se altera. Este paso "
        "cambia por completo la lectura de la relación entre capacidad y precio.",
    )

    slide = nueva_diapositiva(prs)
    cabecera(slide, "04 · Mercado", "La mediana manda: $1,500 por noche")
    agregar_imagen(slide, r["graficas"]["precio_hist"], 0.65, 1.63, 7.3, 4.85)
    tarjeta_metrica(slide, 8.25, 1.7, 4.4, 1.1, eu.mxn(modelo[eu.an.PRECIO_LIMPIO].median()), "Mediana del precio limpio", "El valor típico de una noche")
    tarjeta_metrica(slide, 8.25, 2.95, 4.4, 1.1, eu.mxn(modelo[eu.an.PRECIO_LIMPIO].mean()), "Media del precio limpio", "Por la cola derecha, la media supera a la mediana")
    tarjeta_metrica(slide, 8.25, 4.2, 4.4, 1.1, f"{tukey['n_atipicos']:,}", "Atípicos con regla de Tukey", f"{eu.porcentaje(tukey['porcentaje'])}; la mayoría en la cola alta")
    texto(slide, 8.25, 5.55, 4.4, 0.3, "Alcaldías con mediana más alta", 9, True, COL["rojo"])
    texto(slide, 8.25, 5.9, 4.4, 0.6, "Miguel Hidalgo $1,880 · Cuajimalpa $1,797 · Cuauhtémoc $1,700", 9.5, False, COL["texto"])
    texto(slide, 0.65, 6.6, 12.0, 0.3, "La distribución tiene una cola derecha: la media es $539 mayor que la mediana. Para fijar precio, la mediana es más robusta.", 9, False, COL["gris"])
    pie(slide, 5)
    notas(
        slide,
        "Mostrar que la media ($2,039) supera a la mediana ($1,500) por la cola de anuncios de lujo. "
        "La regla de Tukey marca 2,103 anuncios atípicos (7.4%). Miguel Hidalgo, Cuajimalpa y "
        "Cuauhtémoc tienen las medianas más altas. La recomendación práctica es usar la mediana como "
        "referencia y no copiar el promedio.",
    )

    slide = nueva_diapositiva(prs)
    cabecera(slide, "05 · Inferencia", "Completo vs privado: $1,229 de diferencia")
    tarjeta_metrica(slide, 0.65, 1.7, 2.75, 1.2, eu.mxn(t["diferencia"]), "Diferencia de medias", "Completo − privado")
    tarjeta_metrica(slide, 3.55, 1.7, 2.75, 1.2, f"{eu.mxn(t['intervalo'][0])}–{eu.mxn(t['intervalo'][1])}", "IC 95%", "No incluye cero")
    tarjeta_metrica(slide, 0.65, 3.05, 2.75, 1.2, f"< 0.001", "Valor p", "Prueba t de Welch")
    tarjeta_metrica(slide, 3.55, 3.05, 2.75, 1.2, f"{t['d_cohen']:.2f}", "d de Cohen", "Efecto mediano")
    texto(slide, 0.65, 4.55, 5.65, 0.3, "LECTURA", 9, True, COL["rojo"])
    parrafos(
        slide,
        0.65,
        4.9,
        5.55,
        1.75,
        [
            "Completo: media $2,443 y mediana $1,828; n = 18,975.",
            "Privado: media $1,214 y mediana $849; n = 9,057.",
            "La diferencia es estadísticamente significativa y relevante en magnitud.",
            "Asociación, no causalidad: faltan amenidades y ubicación fina.",
        ],
        10,
        COL["texto"],
        4,
    )
    agregar_imagen(slide, r["graficas"]["boxplot_grupos"], 6.45, 1.65, 6.25, 4.95)
    pie(slide, 6)
    notas(
        slide,
        "Leer la prueba t de Welch: diferencia de $1,229, IC 95% de $1,188 a $1,269, p < 0.001 y "
        "d de Cohen 0.65. La mediana también muestra la brecha: $1,828 vs $849. No afirmar que el "
        "tipo de cuarto cause el precio; es una asociación observacional.",
    )

    slide = nueva_diapositiva(prs)
    cabecera(slide, "06 · Inferencia", "Cada huésped adicional se asocia con $442")
    agregar_imagen(slide, r["graficas"]["dispersion_capacidad"], 0.65, 1.63, 7.25, 4.9)
    tarjeta_metrica(slide, 8.2, 1.7, 4.45, 1.1, f"{eu.mxn(reg['pendiente'])}", "Pendiente", "Por huésped adicional")
    tarjeta_metrica(slide, 8.2, 2.95, 4.45, 1.1, f"r = {reg['r']:.3f}", "Correlación de Pearson", "IC 95%: 0.526–0.543")
    tarjeta_metrica(slide, 8.2, 4.2, 4.45, 1.1, f"R² = {reg['r2']:.1%}", "Varianza explicada", "Relación moderada")
    texto(slide, 8.2, 5.55, 4.4, 0.3, "MODELO", 9, True, COL["rojo"])
    texto(slide, 8.2, 5.9, 4.4, 0.7, f"precio = {eu.mxn(reg['intercepto'])} + {eu.mxn(reg['pendiente'])} × capacidad\nn = {reg['n']:,}", 10, False, COL["texto"])
    texto(slide, 0.65, 6.65, 12.0, 0.3, "La capacidad explica 28.6% de la variación del precio. El resto depende de zona, amenidades, calidad y temporada.", 9, False, COL["gris"])
    pie(slide, 7)
    notas(
        slide,
        "La regresión simple estima $514 de intercepto y $442 por huésped. r = 0.535 y R² = 0.286. "
        "La relación es positiva y moderada, no determinista. Explicar que el modelo es una guía, "
        "no una promesa: dos anuncios con la misma capacidad pueden tener precios muy distintos.",
    )

    slide = nueva_diapositiva(prs)
    cabecera(slide, "07 · Segmentos", "Tres perfiles de oferta, tres estrategias")
    agregar_imagen(slide, r["graficas"]["segmentos_burbuja"], 0.65, 1.63, 7.0, 4.9)
    filas = []
    for _, fila in perfil.sort_values("n", ascending=False).iterrows():
        filas.append(
            [
                fila["segmento_nombre"].replace(" · segmento", ""),
                f"{fila['n']:,}",
                eu.mxn(fila["precio_mediana"]),
                f"{fila['capacidad_media']:.1f}",
            ]
        )
    tabla(slide, 7.8, 1.75, 4.85, 2.25, ["Segmento", "n", "Mediana", "Cap."], filas, 8.6, [2.0, 0.7, 1.0, 0.65])
    texto(slide, 7.85, 4.2, 4.8, 0.3, f"k = 3 · silueta = {silueta:.3f}", 10, True, COL["rojo"])
    parrafos(
        slide,
        7.85,
        4.55,
        4.7,
        1.95,
        [
            "El precio no entra en la matriz de agrupamiento: los segmentos describen la oferta y luego se comparan precios.",
            "La silueta ≈ 0.20 indica separación moderada y traslape; es una herramienta descriptiva.",
            "Variables: capacidad, recámaras, camas, estancia, disponibilidad, reseñas y profesionalización.",
        ],
        9.2,
        COL["texto"],
        4,
    )
    pie(slide, 8)
    notas(
        slide,
        "Explicar K-means: se estandarizan las variables, se excluye el precio y se elige k por "
        "silueta. El máximo es k=3, aunque la separación es moderada (0.197). Los tres segmentos "
        "son: departamento completo estándar (15,140), oferta económica compacta (11,700) y casas "
        "grandes para grupos (1,520). Cada uno requiere una estrategia distinta.",
    )

    slide = nueva_diapositiva(prs)
    cabecera(slide, "08 · Dashboard", "Siete pestañas para pasar de los datos a la decisión")
    agregar_imagen(slide, eu.CAPTURAS / "01_situacion.png", 0.65, 1.65, 7.1, 4.95)
    texto(slide, 7.95, 1.7, 4.8, 0.3, "RECORRIDO", 9, True, COL["rojo"])
    parrafos(
        slide,
        7.95,
        2.05,
        4.75,
        3.9,
        [
            "1 · Situación y datos: pregunta, diccionario y privacidad.",
            "2 · Exploración: filtros, histogramas, cajas y Tukey.",
            "3 · Limpieza: faltantes, imputación y winsorización.",
            "4 · Inferencia: t-test, IC, regresión y supuestos.",
            "5 · Segmentos: silueta, selector de k y perfiles.",
            "6 · Recomendaciones: acciones y calculadora de precio.",
            "7 · Datos completos: tabla anonimizada, búsqueda y descarga.",
        ],
        9.2,
        COL["texto"],
        4,
    )
    texto(slide, 7.95, 6.0, 4.8, 0.55, "Publicado en Streamlit Cloud. Toda la app se recalcula desde el mismo pipeline reproducible.", 8.8, False, COL["gris"])
    pie(slide, 9)
    notas(
        slide,
        "Hacer un recorrido rápido por la app publicada. Señalar que los filtros de la barra lateral "
        "aplican a la pestaña 2; la inferencia y la segmentación usan todos los datos limpios para "
        "conservar potencia. La pestaña 7 muestra la tabla completa con privacidad y descarga.",
    )

    slide = nueva_diapositiva(prs)
    cabecera(slide, "09 · Recomendación", "Elija el segmento que puede atender bien")
    recomendaciones = [
        ("Presupuesto limitado", "Oferta económica compacta", "$1,210", "Cuarto privado o departamento pequeño en zonas consolidadas. Competir por ubicación, check-in ágil y reseñas.", COL["azul"]),
        ("Departamento de 1 a 3 recámaras", "Departamento completo estándar", "$1,569", "El segmento más grande. Diferenciarse por limpieza, amenidades, flexibilidad y calidad de reseñas.", COL["rojo"]),
        ("Propiedad de 4+ recámaras", "Casas grandes para grupos", "$4,423", "Cobrar por la propiedad completa. Enfocar familias y grupos; destacar capacidad, camas y fines de semana.", COL["naranja"]),
    ]
    for indice, (tag, titulo, precio, accion, color) in enumerate(recomendaciones):
        x = 0.65 + indice * 4.1
        rect(slide, x, 1.65, 3.9, 4.5, COL["fondo"], line=COL["linea"], redondeado=True)
        rect(slide, x, 1.65, 3.9, 0.1, color)
        texto(slide, x + 0.25, 1.95, 3.4, 0.3, tag, 8.5, True, color)
        texto(slide, x + 0.25, 2.35, 3.4, 0.7, titulo, 15, True, COL["texto"])
        texto(slide, x + 0.25, 3.18, 3.4, 0.3, "Mediana de referencia", 8.5, False, COL["gris"])
        texto(slide, x + 0.25, 3.45, 3.4, 0.5, precio, 24, True, COL["texto"])
        texto(slide, x + 0.25, 4.1, 3.4, 1.7, accion, 9.2, False, COL["gris"])
    texto(slide, 0.65, 6.35, 12.0, 0.5, "La calculadora de la pestaña 6 combina capacidad, tipo y alcaldía para dar una referencia; la mediana observada del cruce es más directa cuando hay datos suficientes.", 9, False, COL["gris"])
    pie(slide, 10)
    notas(
        slide,
        "Cerrar la parte analítica con acciones diferenciadas. Si el presupuesto es limitado, competir "
        "en oferta económica con ubicación y reseñas. Con un departamento de 1 a 3 recámaras, entrar "
        "al segmento estándar con precio cercano a la mediana y diferenciación por servicio. Con una "
        "casa de 4+ recámaras, apuntar a grupos y cobrar por la propiedad completa.",
    )

    slide = nueva_diapositiva(prs)
    cabecera(slide, "10 · Límites y ética", "Lo que el análisis puede y no puede afirmar")
    texto(slide, 0.65, 1.65, 5.9, 0.3, "LÍMITES", 9, True, COL["rojo"])
    parrafos(
        slide,
        0.65,
        2.0,
        5.8,
        3.9,
        [
            "Corte transversal: no hay serie de tiempo ni estacionalidad.",
            "Precio anunciado, no precio efectivamente pagado.",
            "Faltan amenidades, ubicación fina, calidad y competencia local.",
            "Varios anuncios pueden pertenecer al mismo anfitrión; la independencia no está garantizada.",
            "Los segmentos se traslapan y son descriptivos, no categorías naturales.",
        ],
        10.5,
        COL["texto"],
        8,
    )
    rect(slide, 6.8, 1.65, 5.85, 3.9, COL["azul_fondo"], line=COL["azul"], redondeado=True)
    texto(slide, 7.05, 1.9, 5.3, 0.3, "PRIVACIDAD Y ÉTICA", 9, True, COL["azul"])
    parrafos(
        slide,
        7.05,
        2.25,
        5.35,
        3.1,
        [
            "Minimización: sin nombres, identificadores, licencias ni URL del anuncio.",
            "Coordenadas redondeadas a 3 decimales (≈110 m).",
            "Resultados agregados; no se perfila a personas.",
            "Uso académico, con atribución a Inside Airbnb.",
        ],
        10.5,
        COL["texto"],
        8,
    )
    texto(slide, 0.65, 5.85, 12.0, 0.3, "PRÓXIMOS PASOS", 9, True, COL["rojo"])
    for indice, paso in enumerate(["Calendario y ocupación", "Amenidades y calidad", "Serie de varios cortes"]):
        x = 0.65 + indice * 4.1
        rect(slide, x, 6.2, 3.9, 0.55, COL["fondo_suave"], line=COL["linea"], redondeado=True)
        texto(slide, x + 0.2, 6.34, 3.5, 0.3, paso, 10, True, COL["texto"])
    pie(slide, 11)
    notas(
        slide,
        "Ser explícito con los límites. La correlación no es causalidad. El precio es el anunciado y "
        "el corte es una fotografía. La privacidad se resolvió con minimización y redondeo. Los "
        "siguientes pasos son calendario/ocupación, amenidades y una serie de varios cortes.",
    )

    slide = nueva_diapositiva(prs)
    cabecera(slide, "Cierre", "Una decisión mejor informada, no una predicción perfecta")
    parrafos(
        slide,
        0.65,
        1.7,
        6.8,
        3.9,
        [
            "01  La mediana es $1,500; la media es $2,039 por la cola de lujo.",
            "02  Los alojamientos completos se anuncian $1,229 más caros que los privados.",
            "03  La capacidad se asocia con el precio: +$442 por huésped, R² = 28.6%.",
            "04  Tres segmentos permiten acciones distintas: económico, estándar y grupos.",
        ],
        13,
        COL["texto"],
        12,
    )
    rect(slide, 7.9, 1.7, 4.75, 3.7, COL["rojo"], redondeado=True)
    texto(slide, 8.2, 1.95, 4.2, 0.3, "DECISIÓN", 9, True, COL["fondo"])
    texto(slide, 8.2, 2.35, 4.15, 1.5, "Elija el segmento que puede atender bien y fije el precio con la mediana, no con el promedio.", 17, True, COL["fondo"])
    texto(slide, 8.2, 4.1, 4.15, 1.0, "Datos + método + transparencia = una recomendación defendible.", 11, False, COL["fondo"])
    texto(slide, 0.65, 5.85, 6.8, 0.3, "Dashboard", 9, True, COL["rojo"])
    texto(slide, 0.65, 6.2, 6.8, 0.3, URL, 11, False, COL["azul"])
    texto(slide, 0.65, 6.65, 6.8, 0.3, "Gracias · ¿Preguntas?", 11, True, COL["texto"])
    pie(slide, 12)
    notas(
        slide,
        "Cerrar con cuatro ideas: mediana vs media, brecha completo/privado, asociación capacidad-"
        "precio y tres segmentos. La recomendación no es una predicción perfecta; es una decisión "
        "mejor informada. Invitar a explorar la app y agradecer.",
    )

    SALIDA.mkdir(parents=True, exist_ok=True)
    prs.save(PPTX)
    return PPTX


def html_slides(r):
    t = r["t"]
    reg = r["reg"]
    perfil = r["segmentos"]["perfil"]
    silueta = r["segmentos"]["silueta"]
    tukey = r["tukey"]
    imagenes = {k: eu.data_uri(v) for k, v in r["graficas"].items()}
    capturas = {
        "situacion": eu.data_uri(eu.CAPTURAS / "01_situacion.png"),
    }
    filas_segmentos = ""
    for _, fila in perfil.sort_values("n", ascending=False).iterrows():
        filas_segmentos += (
            f"<tr><td>{fila['segmento_nombre']}</td><td>{fila['n']:,}</td>"
            f"<td>{eu.mxn(fila['precio_mediana'])}</td><td>{fila['capacidad_media']:.1f}</td></tr>"
        )
    css = """
    @page { size: 13.333in 7.5in; margin: 0; }
    * { box-sizing: border-box; }
    body { margin: 0; font-family: 'Liberation Sans', 'DejaVu Sans', sans-serif; color: #202020; background: #fff; }
    .slide { width: 13.333in; height: 7.5in; padding: 0.62in 0.65in 0.42in; position: relative; page-break-after: always; overflow: hidden; }
    .slide:last-child { page-break-after: auto; }
    .kicker { color: #D94B51; font-size: 9.5pt; font-weight: 700; letter-spacing: .08em; text-transform: uppercase; }
    h1 { font-size: 25pt; line-height: 1.06; margin: 6px 0 12px; letter-spacing: -.02em; }
    h2 { font-size: 20pt; margin: 0 0 8px; }
    p { margin: 0 0 8px; }
    .muted { color: #5F6266; }
    .red { color: #D94B51; }
    .rule { height: 1px; background: #E8E8EC; margin: 8px 0 14px; }
    .twocol { display: grid; grid-template-columns: 1fr 1fr; gap: 0.35in; }
    .threecol { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 0.22in; }
    .card { border: 1px solid #E8E8EC; border-radius: 12px; padding: 14px 16px; background: #fff; }
    .soft { background: #F7F7F8; }
    .blue { background: #F2F7FF; border-color: #4F7CAC; }
    .crema { background: #FFF6F1; border-color: #F2A65A; }
    .metric .value { font-size: 23pt; font-weight: 700; line-height: 1; }
    .metric .label { font-size: 8.5pt; color: #5F6266; margin-top: 5px; }
    .metric .note { font-size: 7.5pt; color: #5F6266; margin-top: 4px; }
    .pill { display: inline-block; border: 1px solid #E8E8EC; border-radius: 999px; padding: 5px 10px; font-size: 8.5pt; color: #202020; margin: 0 5px 5px 0; }
    .chart { width: 100%; height: auto; display: block; border-radius: 8px; }
    .caption { font-size: 8pt; color: #5F6266; margin-top: 5px; }
    .cover { background: #fff; padding: 0; display: grid; grid-template-columns: 1fr 4.85in; height: 7.5in; }
    .cover-left { padding: 0.75in 0.7in; position: relative; }
    .cover-left:before { content: ''; position: absolute; left: 0; top: 0; width: .22in; height: 7.5in; background: #D94B51; }
    .cover-right { background: #D94B51; color: #fff; padding: .75in .55in; }
    .cover h1 { font-size: 35pt; margin: 14px 0 8px; }
    .cover h2 { font-size: 32pt; margin: 0 0 24px; }
    .cover .big { font-size: 54pt; font-weight: 700; line-height: 1; }
    .cover .stat { margin: 18px 0; }
    .cover .stat strong { display:block; font-size: 24pt; }
    .cover .stat span { font-size: 10pt; }
    .cover .url { color: #4F7CAC; }
    .foot { position: absolute; left: .65in; right: .65in; bottom: .28in; border-top: 1px solid #E8E8EC; padding-top: 6px; display: flex; justify-content: space-between; font-size: 7.5pt; color: #5F6266; }
    table { width: 100%; border-collapse: collapse; font-size: 8.8pt; }
    th { background: #D94B51; color: #fff; text-align: left; padding: 6px 7px; }
    td { padding: 5px 7px; border-bottom: 1px solid #E8E8EC; }
    tr:nth-child(even) td { background: #F7F7F8; }
    img.shot { width: 100%; border: 1px solid #E8E8EC; border-radius: 8px; }
    .num { font-weight: 700; color: #D94B51; font-size: 12pt; }
    """
    slides = f"""
    <section class="slide cover">
      <div class="cover-left">
        <div class="kicker">Proyecto final · INC-2505 · Análisis y exploración de datos</div>
        <h1>Airbnb en CDMX:</h1>
        <h2>¿dónde y qué conviene ofrecer?</h2>
        <p class="muted" style="font-size:15pt; max-width:6.6in;">Una decisión de negocio analizada con 30,468 anuncios: tipo de alojamiento, zona y precio.</p>
        <p style="margin-top:1.4in; font-size:9pt;" class="muted">Fuente: Inside Airbnb · corte 2026-09-23</p>
        <p style="font-size:10pt;"><strong>Dashboard:</strong> <span class="url">{URL}</span></p>
        <p class="muted" style="font-size:9pt;">{FECHA}</p>
      </div>
      <div class="cover-right">
        <div class="kicker" style="color:#fff;">El mercado en números</div>
        <div class="big">30,468</div>
        <p style="font-size:11pt;">anuncios analizados</p>
        <div class="stat"><strong>16</strong><span>alcaldías</span></div>
        <div class="stat"><strong>17</strong><span>variables analíticas</span></div>
        <div class="stat"><strong>7</strong><span>pestañas interactivas</span></div>
        <p style="font-size:8pt; margin-top:.8in;">Datos anonimizados · Uso académico</p>
      </div>
    </section>

    <section class="slide">
      <div class="kicker">01 · Situación</div>
      <h1>Una decisión de negocio con datos reales</h1>
      <div class="rule"></div>
      <div class="twocol">
        <div>
          <p class="kicker">El problema</p>
          <p style="font-size:15pt;">Un anfitrión nuevo debe decidir qué tipo de alojamiento ofrecer, en qué alcaldía ubicarlo y a qué precio por noche. La oferta es heterogénea y el precio no depende de una sola variable.</p>
          <div class="card crema" style="margin-top:.35in;">
            <p class="kicker" style="color:#F2A65A;">Pregunta de decisión</p>
            <p style="font-size:14pt; font-weight:700;">¿Qué combinación de tipo, capacidad y alcaldía permite competir y fijar una estrategia de precio diferenciada?</p>
          </div>
          <p class="muted" style="margin-top:.25in; font-size:10pt;">Unidad de análisis: el anuncio. Cada fila representa una oferta publicada.</p>
        </div>
        <div>
          <div class="card"><p class="num">01</p><h2>Tipo</h2><p class="muted">Casa o departamento completo, cuarto privado, compartido u hotel.</p></div>
          <div class="card" style="margin-top:.16in;"><p class="num" style="color:#4F7CAC;">02</p><h2>Zona</h2><p class="muted">16 alcaldías con niveles de precio y composición muy distintos.</p></div>
          <div class="card" style="margin-top:.16in;"><p class="num">03</p><h2>Precio</h2><p class="muted">Precio anunciado por noche en pesos mexicanos; no precio pagado.</p></div>
        </div>
      </div>
      <div class="foot"><span>INC-2505 · Airbnb CDMX · Proyecto final</span><span>02</span></div>
    </section>

    <section class="slide">
      <div class="kicker">02 · Los datos</div>
      <h1>30,468 anuncios, 17 variables y cero identificadores</h1>
      <div class="rule"></div>
      <div class="threecol" style="grid-template-columns: repeat(4, 1fr);">
        <div class="card metric"><div class="value">30,468</div><div class="label">anuncios</div></div>
        <div class="card metric"><div class="value">17</div><div class="label">variables</div></div>
        <div class="card metric"><div class="value">16</div><div class="label">alcaldías</div></div>
        <div class="card metric"><div class="value">28,360</div><div class="label">con precio</div></div>
      </div>
      <div class="twocol" style="margin-top:.2in;">
        <div>
          <p class="kicker">Fuente y cobertura</p>
          <p>Inside Airbnb, Ciudad de México, corte del 23 de septiembre de 2026.</p>
          <p>Variables de precio, tipo de espacio, capacidad, ubicación y actividad del anuncio.</p>
          <p>Se conservaron 17 de 90 columnas por minimización de datos.</p>
          <p>28,360 anuncios tienen precio registrado; 2,108 no lo reportan.</p>
          <p class="muted" style="font-size:8.8pt; margin-top:.25in;">El dataset completo está en la pestaña 7, con búsqueda, paginación y descarga anonimizada.</p>
        </div>
        <div class="card blue">
          <p class="kicker" style="color:#4F7CAC;">Privacidad aplicada</p>
          <p>Sin host_id, host_name, host_profile_id ni license.</p>
          <p>Sin URL del anuncio ni texto libre.</p>
          <p>Coordenadas redondeadas a 3 decimales (≈110 m).</p>
          <p>Resultados agregados; no se intenta reidentificar personas.</p>
        </div>
      </div>
      <div class="foot"><span>INC-2505 · Airbnb CDMX · Proyecto final</span><span>03</span></div>
    </section>

    <section class="slide">
      <div class="kicker">03 · Limpieza</div>
      <h1>De datos crudos a una base analítica defendible</h1>
      <div class="rule"></div>
      <div class="threecol" style="grid-template-columns: repeat(4, 1fr);">
        <div class="card"><p class="num">01 Diagnóstico</p><p style="font-size:8.8pt;" class="muted">2,108 precios faltantes (6.9%) y 4,083 reseñas/calificación faltantes.</p></div>
        <div class="card"><p class="num" style="color:#4F7CAC;">02 Imputación</p><p style="font-size:8.8pt;" class="muted">Mediana para camas, recámaras, calificación y noches mínimas.</p></div>
        <div class="card"><p class="num" style="color:#F2A65A;">03 Winsorización</p><p style="font-size:8.8pt;" class="muted">Precio acotado entre P1 y P99: $305 y $13,476; 567 valores recortados.</p></div>
        <div class="card"><p class="num" style="color:#5B8C5A;">04 Resultado</p><p style="font-size:8.8pt;" class="muted">28,360 anuncios para modelar; la media baja de $2,340 a $2,039.</p></div>
      </div>
      <div class="twocol" style="margin-top:.16in; grid-template-columns: 1.15fr 1fr; align-items:start;">
        <div><img class="chart" src="{imagenes['impacto_limpieza']}" alt="Impacto de la limpieza"><p class="caption">La limpieza revela la relación capacidad-precio que los atípicos ocultaban.</p></div>
        <div>
          <p class="kicker">Lectura</p>
          <p>La media y la desviación estándar son sensibles a los valores extremos.</p>
          <p>La mediana se mantiene en $1,500: el valor típico no cambia.</p>
          <p>La correlación capacidad-precio pasa de 0.10 a 0.53.</p>
          <p>El R² pasa de 0.01 a 0.29: los atípicos ocultaban la relación.</p>
        </div>
      </div>
      <div class="foot"><span>INC-2505 · Airbnb CDMX · Proyecto final</span><span>04</span></div>
    </section>

    <section class="slide">
      <div class="kicker">04 · Mercado</div>
      <h1>La mediana manda: $1,500 por noche</h1>
      <div class="rule"></div>
      <div class="twocol" style="grid-template-columns: 1.35fr 1fr; align-items:start;">
        <div><img class="chart" src="{imagenes['precio_hist']}" alt="Distribución del precio"><p class="caption">La cola derecha explica por qué la media ($2,039) supera a la mediana ($1,500).</p></div>
        <div>
          <div class="card metric"><div class="value">$1,500</div><div class="label">Mediana del precio limpio</div><div class="note">El valor típico de una noche</div></div>
          <div class="card metric" style="margin-top:.12in;"><div class="value">$2,039</div><div class="label">Media del precio limpio</div><div class="note">La cola derecha eleva el promedio</div></div>
          <div class="card metric" style="margin-top:.12in;"><div class="value">{tukey['n_atipicos']:,}</div><div class="label">Atípicos con regla de Tukey</div><div class="note">{eu.porcentaje(tukey['porcentaje'])}; la mayoría en la cola alta</div></div>
          <p class="kicker" style="margin-top:.16in;">Alcaldías líderes</p>
          <p>Miguel Hidalgo $1,880 · Cuajimalpa $1,797 · Cuauhtémoc $1,700</p>
        </div>
      </div>
      <div class="foot"><span>INC-2505 · Airbnb CDMX · Proyecto final</span><span>05</span></div>
    </section>

    <section class="slide">
      <div class="kicker">05 · Inferencia</div>
      <h1>Completo vs privado: $1,229 de diferencia</h1>
      <div class="rule"></div>
      <div class="twocol" style="grid-template-columns: 1fr 1.1fr; align-items:start;">
        <div>
          <div class="threecol" style="grid-template-columns:1fr 1fr;">
            <div class="card metric"><div class="value">$1,229</div><div class="label">Diferencia de medias</div><div class="note">Completo − privado</div></div>
            <div class="card metric"><div class="value" style="font-size:15pt;">$1,188–$1,269</div><div class="label">IC 95%</div><div class="note">No incluye cero</div></div>
            <div class="card metric"><div class="value">&lt; 0.001</div><div class="label">Valor p</div><div class="note">Prueba t de Welch</div></div>
            <div class="card metric"><div class="value">{t['d_cohen']:.2f}</div><div class="label">d de Cohen</div><div class="note">Efecto mediano</div></div>
          </div>
          <p class="kicker" style="margin-top:.18in;">Lectura</p>
          <p>Completo: media $2,443 y mediana $1,828; n = 18,975.</p>
          <p>Privado: media $1,214 y mediana $849; n = 9,057.</p>
          <p>La diferencia es estadísticamente significativa y relevante en magnitud.</p>
          <p class="muted">Asociación, no causalidad: faltan amenidades y ubicación fina.</p>
        </div>
        <div><img class="chart" src="{imagenes['boxplot_grupos']}" alt="Boxplot completo vs privado"></div>
      </div>
      <div class="foot"><span>INC-2505 · Airbnb CDMX · Proyecto final</span><span>06</span></div>
    </section>

    <section class="slide">
      <div class="kicker">06 · Inferencia</div>
      <h1>Cada huésped adicional se asocia con $442</h1>
      <div class="rule"></div>
      <div class="twocol" style="grid-template-columns:1.35fr 1fr; align-items:start;">
        <div><img class="chart" src="{imagenes['dispersion_capacidad']}" alt="Dispersión capacidad-precio"><p class="caption">La recta resume una relación positiva y moderada; no es una promesa de precio.</p></div>
        <div>
          <div class="card metric"><div class="value">$442</div><div class="label">Pendiente</div><div class="note">Por huésped adicional</div></div>
          <div class="card metric" style="margin-top:.12in;"><div class="value">r = {reg['r']:.3f}</div><div class="label">Correlación de Pearson</div><div class="note">IC 95%: 0.526–0.543</div></div>
          <div class="card metric" style="margin-top:.12in;"><div class="value">R² = {reg['r2']:.1%}</div><div class="label">Varianza explicada</div><div class="note">Relación moderada</div></div>
          <p class="kicker" style="margin-top:.16in;">Modelo</p>
          <p>precio = $514 + $442 × capacidad<br>n = {reg['n']:,}</p>
          <p class="muted" style="font-size:9pt;">La capacidad explica 28.6% de la variación. El resto depende de zona, amenidades, calidad y temporada.</p>
        </div>
      </div>
      <div class="foot"><span>INC-2505 · Airbnb CDMX · Proyecto final</span><span>07</span></div>
    </section>

    <section class="slide">
      <div class="kicker">07 · Segmentos</div>
      <h1>Tres perfiles de oferta, tres estrategias</h1>
      <div class="rule"></div>
      <div class="twocol" style="grid-template-columns:1.3fr 1fr; align-items:start;">
        <div><img class="chart" src="{imagenes['segmentos_burbuja']}" alt="Segmentos de oferta"></div>
        <div>
          <table><thead><tr><th>Segmento</th><th>n</th><th>Mediana</th><th>Cap.</th></tr></thead><tbody>{filas_segmentos}</tbody></table>
          <p class="kicker" style="margin-top:.15in;">k = 3 · silueta = {silueta:.3f}</p>
          <p>El precio no entra en la matriz de agrupamiento: los segmentos describen la oferta y luego se comparan precios.</p>
          <p>La silueta ≈ 0.20 indica separación moderada y traslape; es una herramienta descriptiva.</p>
          <p class="muted" style="font-size:9pt;">Variables: capacidad, recámaras, camas, estancia, disponibilidad, reseñas y profesionalización.</p>
        </div>
      </div>
      <div class="foot"><span>INC-2505 · Airbnb CDMX · Proyecto final</span><span>08</span></div>
    </section>

    <section class="slide">
      <div class="kicker">08 · Dashboard</div>
      <h1>Siete pestañas para pasar de los datos a la decisión</h1>
      <div class="rule"></div>
      <div class="twocol" style="grid-template-columns:1.3fr 1fr; align-items:start;">
        <div><img class="shot" src="{capturas['situacion']}" alt="Dashboard"><p class="caption">Vista de la pestaña 1: situación, diccionario y privacidad.</p></div>
        <div>
          <p class="kicker">Recorrido</p>
          <p><strong>1 · Situación y datos:</strong> pregunta, diccionario y privacidad.</p>
          <p><strong>2 · Exploración:</strong> filtros, histogramas, cajas y Tukey.</p>
          <p><strong>3 · Limpieza:</strong> faltantes, imputación y winsorización.</p>
          <p><strong>4 · Inferencia:</strong> t-test, IC, regresión y supuestos.</p>
          <p><strong>5 · Segmentos:</strong> silueta, selector de k y perfiles.</p>
          <p><strong>6 · Recomendaciones:</strong> acciones y calculadora de precio.</p>
          <p><strong>7 · Datos completos:</strong> tabla anonimizada, búsqueda y descarga.</p>
          <p class="muted" style="font-size:9pt; margin-top:.15in;">Publicado en Streamlit Cloud. Toda la app se recalcula desde el mismo pipeline reproducible.</p>
        </div>
      </div>
      <div class="foot"><span>INC-2505 · Airbnb CDMX · Proyecto final</span><span>09</span></div>
    </section>

    <section class="slide">
      <div class="kicker">09 · Recomendación</div>
      <h1>Elija el segmento que puede atender bien</h1>
      <div class="rule"></div>
      <div class="threecol">
        <div class="card"><p class="kicker" style="color:#4F7CAC;">Presupuesto limitado</p><h2>Oferta económica compacta</h2><p class="muted">Mediana de referencia</p><p style="font-size:24pt; font-weight:700;">$1,210</p><p>Cuarto privado o departamento pequeño en zonas consolidadas. Competir por ubicación, check-in ágil y reseñas.</p></div>
        <div class="card"><p class="kicker">Departamento de 1 a 3 recámaras</p><h2>Departamento completo estándar</h2><p class="muted">Mediana de referencia</p><p style="font-size:24pt; font-weight:700;">$1,569</p><p>El segmento más grande. Diferenciarse por limpieza, amenidades, flexibilidad y calidad de reseñas.</p></div>
        <div class="card"><p class="kicker" style="color:#F2A65A;">Propiedad de 4+ recámaras</p><h2>Casas grandes para grupos</h2><p class="muted">Mediana de referencia</p><p style="font-size:24pt; font-weight:700;">$4,423</p><p>Cobrar por la propiedad completa. Enfocar familias y grupos; destacar capacidad, camas y fines de semana.</p></div>
      </div>
      <p class="muted" style="font-size:9pt; margin-top:.2in;">La calculadora de la pestaña 6 combina capacidad, tipo y alcaldía para dar una referencia; la mediana observada del cruce es más directa cuando hay datos suficientes.</p>
      <div class="foot"><span>INC-2505 · Airbnb CDMX · Proyecto final</span><span>10</span></div>
    </section>

    <section class="slide">
      <div class="kicker">10 · Límites y ética</div>
      <h1>Lo que el análisis puede y no puede afirmar</h1>
      <div class="rule"></div>
      <div class="twocol">
        <div>
          <p class="kicker">Límites</p>
          <p>Corte transversal: no hay serie de tiempo ni estacionalidad.</p>
          <p>Precio anunciado, no precio efectivamente pagado.</p>
          <p>Faltan amenidades, ubicación fina, calidad y competencia local.</p>
          <p>Varios anuncios pueden pertenecer al mismo anfitrión; la independencia no está garantizada.</p>
          <p>Los segmentos se traslapan y son descriptivos, no categorías naturales.</p>
        </div>
        <div class="card blue">
          <p class="kicker" style="color:#4F7CAC;">Privacidad y ética</p>
          <p>Minimización: sin nombres, identificadores, licencias ni URL del anuncio.</p>
          <p>Coordenadas redondeadas a 3 decimales (≈110 m).</p>
          <p>Resultados agregados; no se perfila a personas.</p>
          <p>Uso académico, con atribución a Inside Airbnb.</p>
        </div>
      </div>
      <p class="kicker" style="margin-top:.15in;">Próximos pasos</p>
      <p><span class="pill">Calendario y ocupación</span><span class="pill">Amenidades y calidad</span><span class="pill">Serie de varios cortes</span></p>
      <div class="foot"><span>INC-2505 · Airbnb CDMX · Proyecto final</span><span>11</span></div>
    </section>

    <section class="slide">
      <div class="kicker">Cierre</div>
      <h1>Una decisión mejor informada, no una predicción perfecta</h1>
      <div class="rule"></div>
      <div class="twocol" style="grid-template-columns:1.3fr 1fr; align-items:start;">
        <div>
          <p style="font-size:12pt;"><span class="num">01</span> La mediana es $1,500; la media es $2,039 por la cola de lujo.</p>
          <p style="font-size:12pt;"><span class="num">02</span> Los alojamientos completos se anuncian $1,229 más caros que los privados.</p>
          <p style="font-size:12pt;"><span class="num">03</span> La capacidad se asocia con el precio: +$442 por huésped, R² = 28.6%.</p>
          <p style="font-size:12pt;"><span class="num">04</span> Tres segmentos permiten acciones distintas: económico, estándar y grupos.</p>
          <p style="margin-top:.35in;"><strong>Dashboard</strong><br><span class="url" style="color:#4F7CAC;">{URL}</span></p>
          <p style="font-size:12pt; font-weight:700; margin-top:.2in;">Gracias · ¿Preguntas?</p>
        </div>
        <div class="card" style="background:#D94B51; color:#fff; border-color:#D94B51; padding:24px;">
          <p class="kicker" style="color:#fff;">Decisión</p>
          <p style="font-size:20pt; font-weight:700; line-height:1.15;">Elija el segmento que puede atender bien y fije el precio con la mediana, no con el promedio.</p>
          <p style="font-size:10pt; margin-top:.25in;">Datos + método + transparencia = una recomendación defendible.</p>
        </div>
      </div>
      <div class="foot"><span>INC-2505 · Airbnb CDMX · Proyecto final</span><span>12</span></div>
    </section>
    """
    return f"<!doctype html><html lang='es'><head><meta charset='utf-8'><style>{css}</style></head><body>{slides}</body></html>"


def construir_pdf_slides(r):
    html = html_slides(r)
    temp = SALIDA / "_slides.html"
    temp.write_text(html, encoding="utf-8")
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
            width="13.333in",
            height="7.5in",
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
            prefer_css_page_size=True,
        )
        navegador.close()
    temp.unlink(missing_ok=True)
    return PDF


def main():
    SALIDA.mkdir(parents=True, exist_ok=True)
    r = eu.cargar_resultados()
    r["graficas"] = eu.generar_graficas(r)
    ruta_pptx = construir_pptx(r)
    ruta_pdf = construir_pdf_slides(r)
    print(f"PPTX: {ruta_pptx} ({ruta_pptx.stat().st_size:,} bytes)")
    print(f"PDF:  {ruta_pdf} ({ruta_pdf.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
