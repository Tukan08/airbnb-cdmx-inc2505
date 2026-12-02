from pathlib import Path
import base64
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BASE_DIR))

import analysis as an

ENTREGABLES = BASE_DIR / "entregables"
ASSETS = ENTREGABLES / "assets"
GRAFICAS = ASSETS / "graficas"
CAPTURAS = ASSETS / "capturas"

PALETA = {
    "rojo": "#D94B51",
    "rojo_suave": "#F6D9DA",
    "azul": "#4F7CAC",
    "azul_suave": "#DCE7F3",
    "naranja": "#F2A65A",
    "verde": "#5B8C5A",
    "morado": "#8C6BB1",
    "texto": "#202020",
    "gris": "#5F6266",
    "linea": "#E8E8EC",
    "fondo": "#FFFFFF",
    "fondo_suave": "#F7F7F8",
    "crema": "#FFF6F1",
    "azul_fondo": "#F2F7FF",
}

COLORES_SEGMENTO = ["#E05257", "#4F7CAC", "#F2A65A"]


def mxn(valor, decimales=0):
    return f"${valor:,.{decimales}f}"


def entero(valor):
    return f"{valor:,.0f}"


def porcentaje(valor, decimales=1):
    return f"{valor * 100:.{decimales}f}%"


def decimal(valor, decimales=2):
    return f"{valor:,.{decimales}f}"


def valor_p(p):
    return "< 0.001" if p < 0.001 else f"{p:.4f}"


def cargar_resultados():
    crudo = an.cargar_datos()
    limpio = an.limpiar_datos(crudo)
    modelo = limpio["modelo"]
    t = an.prueba_t(modelo, "tipo_cuarto", an.GRUPO_COMPLETO, an.GRUPO_PRIVADO)
    reg = an.regresion_lineal(modelo)
    siluetas = an.escanear_siluetas(modelo)
    segmentos = an.ajustar_segmentos(modelo, 3)
    impacto = an.tabla_impacto_limpieza(limpio)
    faltantes = an.tabla_faltantes(crudo)
    antes_despues = an.tabla_antes_despues(crudo, limpio)
    tukey = an.regla_tukey(modelo[an.PRECIO_LIMPIO])
    alcaldias = (
        modelo.groupby("alcaldia")[an.PRECIO_LIMPIO]
        .agg(n="size", mediana="median", media="mean")
        .sort_values("mediana", ascending=False)
    )
    tipos = (
        modelo.groupby("tipo_cuarto")[an.PRECIO_LIMPIO]
        .agg(n="size", mediana="median", media="mean")
        .sort_values("mediana", ascending=False)
    )
    return {
        "crudo": crudo,
        "limpio": limpio,
        "modelo": modelo,
        "t": t,
        "reg": reg,
        "siluetas": siluetas,
        "segmentos": segmentos,
        "impacto": impacto,
        "faltantes": faltantes,
        "antes_despues": antes_despues,
        "tukey": tukey,
        "alcaldias": alcaldias,
        "tipos": tipos,
    }


def _estilo():
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "font.size": 10,
            "axes.titlesize": 12,
            "axes.titleweight": "bold",
            "axes.labelsize": 10,
            "axes.edgecolor": PALETA["linea"],
            "axes.linewidth": 0.8,
            "axes.grid": True,
            "grid.color": "#EDEDF0",
            "grid.linewidth": 0.7,
            "text.color": PALETA["texto"],
            "axes.labelcolor": PALETA["gris"],
            "xtick.color": PALETA["gris"],
            "ytick.color": PALETA["gris"],
            "legend.frameon": False,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
        }
    )


def _guardar(fig, nombre):
    GRAFICAS.mkdir(parents=True, exist_ok=True)
    ruta = GRAFICAS / nombre
    fig.savefig(ruta, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return ruta


def generar_graficas(r):
    _estilo()
    modelo = r["modelo"]
    clean = modelo[an.PRECIO_LIMPIO]
    raw = modelo[an.PRECIO_CRUDO]
    t = r["t"]
    reg = r["reg"]
    perfil = r["segmentos"]["perfil"].copy()
    siluetas = r["siluetas"]
    impacto = r["impacto"]

    fig, ax = plt.subplots(figsize=(7.2, 4.1))
    ax.hist(clean, bins=70, range=(0, 8000), color=PALETA["rojo"], edgecolor="white", linewidth=0.3)
    ax.axvline(clean.median(), color=PALETA["texto"], linestyle="--", linewidth=1.5, label=f"Mediana {mxn(clean.median())}")
    ax.axvline(clean.mean(), color=PALETA["azul"], linestyle=":", linewidth=1.8, label=f"Media {mxn(clean.mean())}")
    ax.set_title("Precio por noche: cola derecha y valor típico")
    ax.set_xlabel("Precio limpio por noche (MXN; se muestran hasta $8,000)")
    ax.set_ylabel("Anuncios")
    ax.set_xlim(0, 8000)
    ax.legend(loc="upper right")
    _guardar(fig, "precio_hist.png")

    fig, ejes = plt.subplots(1, 2, figsize=(10, 3.7), sharey=False)
    ejes[0].hist(raw, bins=70, range=(0, 10000), color=PALETA["azul"], edgecolor="white", linewidth=0.25)
    ejes[0].axvline(raw.median(), color=PALETA["texto"], linestyle="--", linewidth=1.2)
    ejes[0].axvline(raw.mean(), color=PALETA["rojo"], linestyle=":", linewidth=1.4)
    ejes[0].set_title("Antes: media $2,340 y cola extrema")
    ejes[0].set_xlabel("Precio crudo (MXN; se muestran hasta $10,000)")
    ejes[0].set_ylabel("Anuncios")
    ejes[1].hist(clean, bins=70, range=(0, 10000), color=PALETA["rojo"], edgecolor="white", linewidth=0.25)
    ejes[1].axvline(clean.median(), color=PALETA["texto"], linestyle="--", linewidth=1.2)
    ejes[1].axvline(clean.mean(), color=PALETA["azul"], linestyle=":", linewidth=1.4)
    ejes[1].set_title("Después: media $2,039 y cola acotada")
    ejes[1].set_xlabel("Precio limpio (MXN; se muestran hasta $10,000)")
    fig.suptitle("La limpieza reduce la influencia de los valores extremos", fontweight="bold", y=1.02)
    fig.tight_layout()
    _guardar(fig, "precio_antes_despues.png")

    grupos = [an.GRUPO_COMPLETO, an.GRUPO_PRIVADO]
    datos = [modelo.loc[modelo["tipo_cuarto"].eq(g), an.PRECIO_LIMPIO].to_numpy() for g in grupos]
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    caja = ax.boxplot(
        datos,
        tick_labels=[f"Completo\n n = {t['n1']:,}", f"Privado\n n = {t['n2']:,}"],
        patch_artist=True,
        showfliers=False,
        widths=0.45,
        medianprops={"color": PALETA["texto"], "linewidth": 2},
        whiskerprops={"color": PALETA["gris"]},
        capprops={"color": PALETA["gris"]},
    )
    for parche, color in zip(caja["boxes"], [PALETA["rojo"], PALETA["azul"]]):
        parche.set_facecolor(color)
        parche.set_alpha(0.75)
        parche.set_edgecolor(color)
    medias = [np.mean(d) for d in datos]
    ax.scatter([1, 2], medias, marker="D", s=42, color="white", edgecolor=PALETA["texto"], zorder=5, label="Media")
    ax.set_ylim(0, 6000)
    ax.set_ylabel("Precio limpio por noche (MXN)")
    ax.set_title("Completo vs privado: la caja completa se desplaza hacia arriba")
    ax.legend(loc="upper right")
    _guardar(fig, "boxplot_grupos.png")

    muestra = modelo.sample(min(len(modelo), 12000), random_state=an.SEMILLA)
    fig, ax = plt.subplots(figsize=(7.2, 4.5))
    ax.scatter(
        muestra["capacidad"],
        muestra[an.PRECIO_LIMPIO],
        s=7,
        alpha=0.18,
        color=PALETA["azul"],
        edgecolors="none",
    )
    x = np.linspace(1, 16, 100)
    y = reg["intercepto"] + reg["pendiente"] * x
    ax.plot(x, y, color=PALETA["rojo"], linewidth=2.4, label="Ajuste lineal")
    ax.set_xlim(1, 16)
    ax.set_ylim(0, 8000)
    ax.set_xlabel("Capacidad (huéspedes)")
    ax.set_ylabel("Precio limpio por noche (MXN)")
    ax.set_title("Capacidad y precio: relación positiva y moderada")
    ax.legend(loc="upper left")
    ax.text(
        8.2,
        6800,
        f"precio = {mxn(reg['intercepto'])} + {mxn(reg['pendiente'])} × capacidad\n"
        f"r = {reg['r']:.3f}   R² = {reg['r2']:.3f}",
        fontsize=9.5,
        bbox={"boxstyle": "round,pad=0.5", "facecolor": "white", "edgecolor": PALETA["linea"]},
    )
    _guardar(fig, "dispersion_capacidad.png")

    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    colores = [PALETA["rojo"] if k == 3 else "#C9CDD3" for k in siluetas["k"]]
    barras = ax.bar(siluetas["k"], siluetas["silueta"], color=colores, width=0.72)
    for barra, valor in zip(barras, siluetas["silueta"]):
        ax.text(barra.get_x() + barra.get_width() / 2, valor + 0.003, f"{valor:.3f}", ha="center", fontsize=9)
    ax.set_ylim(0, 0.23)
    ax.set_xticks(siluetas["k"])
    ax.set_xlabel("Número de segmentos (k)")
    ax.set_ylabel("Coeficiente de silueta")
    ax.set_title("Elección de k: máximo en k = 3")
    _guardar(fig, "silueta.png")

    fig, ax = plt.subplots(figsize=(7.2, 4.8))
    for color, (_, fila) in zip(COLORES_SEGMENTO, perfil.iterrows()):
        ax.scatter(
            fila["capacidad_media"],
            fila["precio_mediana"],
            s=max(60, fila["n"] / 35),
            color=color,
            alpha=0.8,
            edgecolor="white",
            linewidth=2,
        )
    etiquetas = {
        "Departamento completo estándar": (
            "Departamento completo estándar\nn = 15,140 · mediana $1,569",
            (4.7, 2780),
            "left",
            "bottom",
        ),
        "Oferta económica compacta": (
            "Oferta económica compacta\nn = 11,700 · mediana $1,210",
            (0.7, 620),
            "left",
            "top",
        ),
        "Casas grandes para grupos": (
            "Casas grandes para grupos\nn = 1,520 · mediana $4,423",
            (8.1, 5350),
            "right",
            "top",
        ),
    }
    colores_punto = {
        "Departamento completo estándar": COLORES_SEGMENTO[0],
        "Oferta económica compacta": COLORES_SEGMENTO[1],
        "Casas grandes para grupos": COLORES_SEGMENTO[2],
    }
    for nombre, (texto, posicion, alineacion, vertical) in etiquetas.items():
        fila = perfil[perfil["segmento_nombre"].eq(nombre)]
        if len(fila):
            ax.annotate(
                texto,
                (fila["capacidad_media"].iloc[0], fila["precio_mediana"].iloc[0]),
                xytext=posicion,
                textcoords="data",
                ha=alineacion,
                va=vertical,
                fontsize=8.2,
                color=PALETA["gris"],
                bbox={"boxstyle": "round,pad=0.35", "facecolor": "white", "edgecolor": PALETA["linea"], "alpha": 0.97},
                arrowprops={"arrowstyle": "-", "color": colores_punto[nombre], "lw": 1.1, "shrinkA": 2, "shrinkB": 4},
            )
    ax.set_xlim(0.5, 12.5)
    ax.set_ylim(0, 5600)
    ax.set_xlabel("Capacidad media (huéspedes)")
    ax.set_ylabel("Precio mediano (MXN)")
    ax.set_title("Tres formas de competir en el mercado", pad=12)
    _guardar(fig, "segmentos_burbuja.png")

    alcaldias = r["alcaldias"].sort_values("mediana", ascending=True)
    fig, ax = plt.subplots(figsize=(7.2, 5.1))
    colores = [
        PALETA["rojo"] if v >= alcaldias["mediana"].nlargest(3).min() else "#C9CDD3"
        for v in alcaldias["mediana"]
    ]
    barras = ax.barh(alcaldias.index, alcaldias["mediana"], color=colores, height=0.72)
    for barra, valor in zip(barras, alcaldias["mediana"]):
        ax.text(valor + 25, barra.get_y() + barra.get_height() / 2, mxn(valor), va="center", fontsize=8)
    ax.set_xlim(0, 2250)
    ax.set_xlabel("Precio mediano por noche (MXN)")
    ax.set_title("Mediana por alcaldía: Miguel Hidalgo y Cuauhtémoc lideran")
    ax.grid(axis="y", visible=False)
    _guardar(fig, "alcaldias.png")

    fig, ax = plt.subplots(figsize=(7.2, 3.7))
    indicadores = ["Correlación r", "R²"]
    crudos = [impacto.iloc[2]["Datos crudos"], impacto.iloc[3]["Datos crudos"]]
    limpios = [impacto.iloc[2]["Datos limpios"], impacto.iloc[3]["Datos limpios"]]
    x = np.arange(len(indicadores))
    ancho = 0.32
    barras1 = ax.bar(x - ancho / 2, crudos, ancho, color="#C9CDD3", label="Datos crudos")
    barras2 = ax.bar(x + ancho / 2, limpios, ancho, color=PALETA["rojo"], label="Datos limpios")
    for barras in (barras1, barras2):
        for barra in barras:
            ax.text(barra.get_x() + barra.get_width() / 2, barra.get_height() + 0.02, f"{barra.get_height():.2f}", ha="center", fontsize=9)
    ax.set_xticks(x)
    ax.set_xticklabels(indicadores)
    ax.set_ylim(0, 0.95)
    ax.set_ylabel("Valor")
    ax.set_title("La limpieza revela una relación que los atípicos ocultaban")
    ax.legend(loc="upper left")
    _guardar(fig, "impacto_limpieza.png")

    return {
        "precio_hist": GRAFICAS / "precio_hist.png",
        "precio_antes_despues": GRAFICAS / "precio_antes_despues.png",
        "boxplot_grupos": GRAFICAS / "boxplot_grupos.png",
        "dispersion_capacidad": GRAFICAS / "dispersion_capacidad.png",
        "silueta": GRAFICAS / "silueta.png",
        "segmentos_burbuja": GRAFICAS / "segmentos_burbuja.png",
        "alcaldias": GRAFICAS / "alcaldias.png",
        "impacto_limpieza": GRAFICAS / "impacto_limpieza.png",
    }


def data_uri(ruta):
    contenido = Path(ruta).read_bytes()
    return "data:image/png;base64," + base64.b64encode(contenido).decode("ascii")


def html_tabla(encabezados, filas, clase="tabla"):
    cabecera = "".join(f"<th>{col}</th>" for col in encabezados)
    cuerpo = ""
    for fila in filas:
        cuerpo += "<tr>" + "".join(f"<td>{celda}</td>" for celda in fila) + "</tr>"
    return f'<table class="{clase}"><thead><tr>{cabecera}</tr></thead><tbody>{cuerpo}</tbody></table>'
