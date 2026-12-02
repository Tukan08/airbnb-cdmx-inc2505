from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "listings_cdmx.csv"
SEMILLA = 42
PRECIO_CRUDO = "precio_num"
PRECIO_LIMPIO = "precio_limpio"
GRUPO_COMPLETO = "Casa/departamento completo"
GRUPO_PRIVADO = "Cuarto privado"

VARIABLES_SEGMENTACION = [
    "capacidad",
    "recamaras",
    "camas",
    "noches_minimas",
    "disponibilidad_365",
    "num_resenas",
    "resenas_por_mes",
    "anuncios_por_anfitrion",
    "es_completo",
]

ETIQUETAS_SEGMENTACION = {
    "capacidad": "Capacidad (huéspedes)",
    "recamaras": "Recámaras",
    "camas": "Camas",
    "noches_minimas": "Noches mínimas (log)",
    "disponibilidad_365": "Disponibilidad anual",
    "num_resenas": "Reseñas acumuladas (log)",
    "resenas_por_mes": "Reseñas por mes (log)",
    "anuncios_por_anfitrion": "Anuncios del anfitrión (log)",
    "es_completo": "Es alojamiento completo",
}

ACCIONES_SEGMENTO = {
    "Cuartos privados económicos": (
        "Competir por ubicación y precio: habitación privada en Cuauhtémoc, Benito Juárez "
        "o Miguel Hidalgo, con precio de entrada cercano a la mediana del segmento. "
        "Enfocar la propuesta en viajeros individuales, estudiantes y estancias de trabajo."
    ),
    "Oferta económica compacta": (
        "Atender al viajero sensible al precio con un espacio pequeño y bien ubicado: "
        "cuarto privado o departamento compacto, tarifa cercana a la mediana del segmento "
        "y proceso de check-in ágil. La rotación y las reseñas sostienen la ocupación."
    ),
    "Casas grandes para grupos": (
        "Posicionar la propiedad para familias y grupos: destacar capacidad, recámaras y "
        "camas, cobrar por noche completa y priorizar fines de semana y viajes grupales. "
        "Evitar competir con departamentos pequeños en precio por persona."
    ),
    "Operación profesional multipropiedad": (
        "Estandarizar operación y tarifas dinámicas: este perfil concentra varios anuncios "
        "por anfitrión. Competir con procesos profesionales, atención homogénea y reseñas, "
        "no solo con descuentos."
    ),
    "Estancias de larga duración": (
        "Apuntar a estancias prolongadas: ofrecer descuentos por semana o mes, servicios "
        "básicos incluidos y reglas claras. La ocupación continua puede compensar una "
        "tarifa por noche menor."
    ),
    "Renta completa premium": (
        "Diferenciar por experiencia: precio por encima de la mediana del mercado. "
        "Invertir en amenidades, fotografía, diseño y servicio para sostener la prima "
        "sin entrar en guerra de precios."
    ),
    "Departamento completo estándar": (
        "Competir con una propuesta completa y bien ubicada: departamento de 1–3 recámaras "
        "en zonas consolidadas, precio cercano a la mediana del segmento y ventaja en "
        "reseñas, limpieza y flexibilidad de estancia."
    ),
}


def cargar_datos(ruta=DATA_PATH):
    datos = pd.read_csv(ruta)
    datos["superanfitrion"] = datos["superanfitrion"].map({"t": "Sí", "f": "No"}).fillna("No")
    return datos


def parsear_precio(serie):
    limpio = serie.astype(str).str.replace(r"[\$,]", "", regex=True).str.strip()
    return pd.to_numeric(limpio, errors="coerce")


def limpiar_datos(crudo):
    df = crudo.copy()
    df[PRECIO_CRUDO] = parsear_precio(df["precio"])
    validos = df[PRECIO_CRUDO].dropna()
    p01 = float(validos.quantile(0.01))
    p99 = float(validos.quantile(0.99))
    df[PRECIO_LIMPIO] = df[PRECIO_CRUDO].clip(lower=p01, upper=p99)

    imputaciones = {}
    for columna in ["recamaras", "camas", "calificacion"]:
        faltantes = int(df[columna].isna().sum())
        mediana = float(df[columna].median())
        df[columna] = df[columna].fillna(mediana)
        imputaciones[columna] = {"tecnica": "Mediana", "n": faltantes, "valor": mediana}

    faltantes_rpm = int(df["resenas_por_mes"].isna().sum())
    df["resenas_por_mes"] = df["resenas_por_mes"].fillna(0)
    imputaciones["resenas_por_mes"] = {
        "tecnica": "Cero (sin reseñas)",
        "n": faltantes_rpm,
        "valor": 0.0,
    }

    faltantes_nm = int(df["noches_minimas"].isna().sum())
    mediana_nm = float(df["noches_minimas"].median())
    df["noches_minimas"] = df["noches_minimas"].fillna(mediana_nm)
    imputaciones["noches_minimas"] = {
        "tecnica": "Mediana",
        "n": faltantes_nm,
        "valor": mediana_nm,
    }

    modelo = df.dropna(subset=[PRECIO_LIMPIO]).copy()
    modelo["es_completo"] = modelo["tipo_cuarto"].eq(GRUPO_COMPLETO)

    n_capped = int(
        (df[PRECIO_CRUDO] < p01).sum() + (df[PRECIO_CRUDO] > p99).sum()
    )

    return {
        "df": df,
        "modelo": modelo,
        "imputaciones": imputaciones,
        "limites_precio": (p01, p99),
        "n_precio_faltante": int(df[PRECIO_CRUDO].isna().sum()),
        "n_capped": n_capped,
    }


def tabla_faltantes(crudo):
    faltantes = crudo.isna().sum()
    tabla = pd.DataFrame(
        {"Variable": faltantes.index, "Faltantes": faltantes.to_numpy()}
    )
    tabla["Porcentaje"] = tabla["Faltantes"] / len(crudo)
    return (
        tabla[tabla["Faltantes"] > 0]
        .sort_values("Faltantes", ascending=False)
        .reset_index(drop=True)
    )


def resumen_descriptivo(serie):
    s = pd.Series(serie).dropna()
    return {
        "n": int(s.size),
        "media": float(s.mean()),
        "mediana": float(s.median()),
        "desviacion": float(s.std()),
        "minimo": float(s.min()),
        "maximo": float(s.max()),
        "rango": float(s.max() - s.min()),
        "q1": float(s.quantile(0.25)),
        "q3": float(s.quantile(0.75)),
    }


def regla_tukey(serie):
    s = pd.Series(serie).dropna()
    q1 = float(s.quantile(0.25))
    q3 = float(s.quantile(0.75))
    iqr = q3 - q1
    limite_inferior = q1 - 1.5 * iqr
    limite_superior = q3 + 1.5 * iqr
    atipicos = s[(s < limite_inferior) | (s > limite_superior)]
    return {
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "limite_inferior": limite_inferior,
        "limite_superior": limite_superior,
        "n_atipicos": int(atipicos.size),
        "porcentaje": float(atipicos.size / s.size),
    }


def comparar_grupos(df, grupo, valor=PRECIO_LIMPIO, min_n=30):
    base = df.dropna(subset=[valor, grupo])
    resumen = (
        base.groupby(grupo)[valor]
        .agg(
            n="size",
            media="mean",
            mediana="median",
            desviacion="std",
            q1=lambda s: s.quantile(0.25),
            q3=lambda s: s.quantile(0.75),
        )
        .reset_index()
    )
    resumen = resumen[resumen["n"] >= min_n]
    return resumen.sort_values("mediana", ascending=False).reset_index(drop=True)


def prueba_t(df, grupo_col, grupo_a, grupo_b, valor=PRECIO_LIMPIO):
    sub = df[df[grupo_col].isin([grupo_a, grupo_b])].dropna(subset=[valor])
    a = sub.loc[sub[grupo_col] == grupo_a, valor].to_numpy()
    b = sub.loc[sub[grupo_col] == grupo_b, valor].to_numpy()
    if a.size < 2 or b.size < 2:
        raise ValueError("Cada grupo necesita al menos dos observaciones.")

    t, p = stats.ttest_ind(a, b, equal_var=False)
    n1, n2 = a.size, b.size
    m1, m2 = a.mean(), b.mean()
    s1, s2 = a.std(ddof=1), b.std(ddof=1)
    diferencia = m1 - m2
    error = np.sqrt(s1**2 / n1 + s2**2 / n2)
    gl = (s1**2 / n1 + s2**2 / n2) ** 2 / (
        (s1**2 / n1) ** 2 / (n1 - 1) + (s2**2 / n2) ** 2 / (n2 - 1)
    )
    t_critico = stats.t.ppf(0.975, gl)
    intervalo = (diferencia - t_critico * error, diferencia + t_critico * error)
    s_pool = np.sqrt(((n1 - 1) * s1**2 + (n2 - 1) * s2**2) / (n1 + n2 - 2))
    d_cohen = diferencia / s_pool

    a_pos = a[a > 0]
    b_pos = b[b > 0]
    log_a = np.log(a_pos)
    log_b = np.log(b_pos)
    _, p_log = stats.ttest_ind(log_a, log_b, equal_var=False)
    n1l, n2l = log_a.size, log_b.size
    m1l, m2l = log_a.mean(), log_b.mean()
    s1l, s2l = log_a.std(ddof=1), log_b.std(ddof=1)
    dif_log = m1l - m2l
    error_log = np.sqrt(s1l**2 / n1l + s2l**2 / n2l)
    gl_log = (s1l**2 / n1l + s2l**2 / n2l) ** 2 / (
        (s1l**2 / n1l) ** 2 / (n1l - 1) + (s2l**2 / n2l) ** 2 / (n2l - 1)
    )
    t_critico_log = stats.t.ppf(0.975, gl_log)
    razon = float(np.exp(dif_log))
    razon_intervalo = (
        float(np.exp(dif_log - t_critico_log * error_log)),
        float(np.exp(dif_log + t_critico_log * error_log)),
    )

    return {
        "n1": int(n1),
        "n2": int(n2),
        "media1": float(m1),
        "media2": float(m2),
        "mediana1": float(np.median(a)),
        "mediana2": float(np.median(b)),
        "desviacion1": float(s1),
        "desviacion2": float(s2),
        "diferencia": float(diferencia),
        "error": float(error),
        "gl": float(gl),
        "t": float(t),
        "p": float(p),
        "intervalo": (float(intervalo[0]), float(intervalo[1])),
        "d_cohen": float(d_cohen),
        "p_log": float(p_log),
        "razon": razon,
        "razon_intervalo": razon_intervalo,
    }


def regresion_lineal(df, x="capacidad", y=PRECIO_LIMPIO):
    sub = df[[x, y]].dropna()
    resultado = stats.linregress(sub[x], sub[y])
    ajuste = resultado.intercept + resultado.slope * sub[x]
    residuos = sub[y] - ajuste
    n = int(len(sub))
    r = float(resultado.rvalue)
    z = np.arctanh(r)
    error_r = 1 / np.sqrt(n - 3)
    r_intervalo = (
        float(np.tanh(z - 1.96 * error_r)),
        float(np.tanh(z + 1.96 * error_r)),
    )
    rho_abs = float(stats.spearmanr(np.abs(residuos), ajuste).statistic)
    log_resultado = stats.linregress(sub[x], np.log1p(sub[y]))

    datos = pd.DataFrame(
        {
            x: sub[x].to_numpy(),
            y: sub[y].to_numpy(),
            "ajuste": ajuste.to_numpy(),
            "residuo": residuos.to_numpy(),
        }
    )

    return {
        "n": n,
        "pendiente": float(resultado.slope),
        "intercepto": float(resultado.intercept),
        "r": r,
        "r2": r * r,
        "p": float(resultado.pvalue),
        "ee_pendiente": float(resultado.stderr),
        "r_intervalo": r_intervalo,
        "rmse": float(np.sqrt(np.mean(residuos**2))),
        "heterocedasticidad": rho_abs,
        "r_log": float(log_resultado.rvalue),
        "r2_log": float(log_resultado.rvalue**2),
        "p_log": float(log_resultado.pvalue),
        "datos": datos,
    }


def matriz_segmentacion(df):
    columnas = [
        "capacidad",
        "recamaras",
        "camas",
        "noches_minimas",
        "disponibilidad_365",
        "num_resenas",
        "resenas_por_mes",
        "anuncios_por_anfitrion",
    ]
    X = df[columnas].copy()
    X["noches_minimas"] = X["noches_minimas"].clip(0, 365)
    for columna in [
        "noches_minimas",
        "num_resenas",
        "resenas_por_mes",
        "anuncios_por_anfitrion",
    ]:
        X[columna] = np.log1p(X[columna].clip(lower=0))
    X["es_completo"] = df["tipo_cuarto"].eq(GRUPO_COMPLETO).astype(int)
    return X.fillna(X.median(numeric_only=True))


def escanear_siluetas(df, k_min=2, k_max=8, muestra=8000):
    X = matriz_segmentacion(df)
    if len(X) > muestra:
        X = X.sample(muestra, random_state=SEMILLA)
    X_escalado = StandardScaler().fit_transform(X)
    filas = []
    for k in range(k_min, k_max + 1):
        modelo = KMeans(n_clusters=k, n_init=10, random_state=SEMILLA).fit(X_escalado)
        silueta = silhouette_score(X_escalado, modelo.labels_)
        filas.append({"k": k, "silueta": float(silueta)})
    return pd.DataFrame(filas)


def _nombre_base(fila, mediana_global):
    if fila["pct_privado"] >= 0.65:
        return "Cuartos privados económicos"
    if fila["capacidad_media"] >= 6.5 and fila["pct_completo"] >= 0.5:
        return "Casas grandes para grupos"
    if fila["anuncios_media"] >= 25 and fila["pct_completo"] >= 0.5:
        return "Operación profesional multipropiedad"
    if fila["noches_min_mediana"] >= 7:
        return "Estancias de larga duración"
    if fila["precio_mediana"] >= mediana_global * 1.3:
        return "Renta completa premium"
    if (
        fila["precio_mediana"] <= mediana_global * 0.85
        and fila["capacidad_media"] < 4.5
    ):
        return "Oferta económica compacta"
    return "Departamento completo estándar"


def ajustar_segmentos(df, k):
    X = matriz_segmentacion(df)
    escalador = StandardScaler()
    X_escalado = escalador.fit_transform(X)
    modelo = KMeans(n_clusters=k, n_init=10, random_state=SEMILLA).fit(X_escalado)

    datos = df.copy()
    datos["segmento"] = modelo.labels_

    perfil = (
        datos.groupby("segmento")
        .agg(
            n=(PRECIO_LIMPIO, "size"),
            precio_mediana=(PRECIO_LIMPIO, "median"),
            precio_media=(PRECIO_LIMPIO, "mean"),
            capacidad_media=("capacidad", "mean"),
            recamaras_media=("recamaras", "mean"),
            camas_media=("camas", "mean"),
            noches_min_mediana=("noches_minimas", "median"),
            disponibilidad_media=("disponibilidad_365", "mean"),
            resenas_media=("num_resenas", "mean"),
            resenas_mes_media=("resenas_por_mes", "mean"),
            anuncios_media=("anuncios_por_anfitrion", "mean"),
            pct_completo=("tipo_cuarto", lambda s: s.eq(GRUPO_COMPLETO).mean()),
            pct_privado=("tipo_cuarto", lambda s: s.eq(GRUPO_PRIVADO).mean()),
        )
        .reset_index()
    )
    perfil["participacion"] = perfil["n"] / len(datos)

    principales = (
        datos.groupby(["segmento", "alcaldia"])
        .size()
        .reset_index(name="conteo")
        .sort_values(["segmento", "conteo"], ascending=[True, False])
        .groupby("segmento")
        .head(1)[["segmento", "alcaldia"]]
        .rename(columns={"alcaldia": "alcaldia_principal"})
    )
    perfil = perfil.merge(principales, on="segmento", how="left")

    mediana_global = float(datos[PRECIO_LIMPIO].median())
    perfil["nombre_base"] = perfil.apply(
        lambda fila: _nombre_base(fila, mediana_global), axis=1
    )
    conteo_nombres = perfil["nombre_base"].value_counts()
    nombres = []
    for _, fila in perfil.iterrows():
        nombre = fila["nombre_base"]
        if conteo_nombres[nombre] > 1:
            nombre = f"{nombre} · segmento {int(fila['segmento']) + 1}"
        nombres.append(nombre)
    perfil["segmento_nombre"] = nombres
    perfil["accion"] = perfil["nombre_base"].map(ACCIONES_SEGMENTO)

    pca = PCA(n_components=2, random_state=SEMILLA)
    coordenadas = pca.fit_transform(X_escalado)
    proyeccion = pd.DataFrame(
        {
            "pc1": coordenadas[:, 0],
            "pc2": coordenadas[:, 1],
            "segmento": datos["segmento"].to_numpy(),
            "alcaldia": datos["alcaldia"].to_numpy(),
            "tipo_cuarto": datos["tipo_cuarto"].to_numpy(),
            PRECIO_LIMPIO: datos[PRECIO_LIMPIO].to_numpy(),
            "capacidad": datos["capacidad"].to_numpy(),
        }
    )
    mapa_nombres = dict(zip(perfil["segmento"], perfil["segmento_nombre"]))
    proyeccion["segmento_nombre"] = proyeccion["segmento"].map(mapa_nombres)

    silueta = silhouette_score(
        X_escalado,
        modelo.labels_,
        sample_size=min(8000, len(X_escalado)),
        random_state=SEMILLA,
    )

    return {
        "datos": datos,
        "perfil": perfil,
        "proyeccion": proyeccion,
        "varianza": pca.explained_variance_ratio_.tolist(),
        "silueta": float(silueta),
        "k": int(k),
    }


def tabla_antes_despues(crudo, limpio):
    df = limpio["df"]
    filas = []

    antes = df[PRECIO_CRUDO].dropna()
    despues = df[PRECIO_LIMPIO].dropna()
    filas.append(
        {
            "Variable": "Precio por noche",
            "Faltantes": int(df[PRECIO_CRUDO].isna().sum()),
            "Tratamiento": "Eliminación de faltantes + winsorización P1–P99",
            "Media antes": antes.mean(),
            "Media después": despues.mean(),
            "Mediana antes": antes.median(),
            "Mediana después": despues.median(),
            "Desv. antes": antes.std(),
            "Desv. después": despues.std(),
        }
    )

    tratamientos = {
        "camas": "Mediana",
        "recamaras": "Mediana",
        "calificacion": "Mediana",
        "resenas_por_mes": "Cero (sin reseñas)",
        "noches_minimas": "Mediana",
    }
    for columna, tratamiento in tratamientos.items():
        antes = crudo[columna]
        despues = df[columna]
        filas.append(
            {
                "Variable": columna.replace("_", " ").capitalize(),
                "Faltantes": int(antes.isna().sum()),
                "Tratamiento": tratamiento,
                "Media antes": antes.mean(),
                "Media después": despues.mean(),
                "Mediana antes": antes.median(),
                "Mediana después": despues.median(),
                "Desv. antes": antes.std(),
                "Desv. después": despues.std(),
            }
        )
    return pd.DataFrame(filas)


def tabla_impacto_limpieza(limpio):
    df = limpio["df"]
    modelo = limpio["modelo"]
    t_crudo = prueba_t(df, "tipo_cuarto", GRUPO_COMPLETO, GRUPO_PRIVADO, PRECIO_CRUDO)
    t_limpio = prueba_t(modelo, "tipo_cuarto", GRUPO_COMPLETO, GRUPO_PRIVADO)
    reg_crudo = regresion_lineal(df, y=PRECIO_CRUDO)
    reg_limpio = regresion_lineal(modelo)
    return pd.DataFrame(
        [
            {
                "Indicador": "Media del precio (MXN)",
                "Datos crudos": df[PRECIO_CRUDO].mean(),
                "Datos limpios": modelo[PRECIO_LIMPIO].mean(),
            },
            {
                "Indicador": "Diferencia de medias: completo − privado (MXN)",
                "Datos crudos": t_crudo["diferencia"],
                "Datos limpios": t_limpio["diferencia"],
            },
            {
                "Indicador": "Correlación de Pearson: capacidad vs precio",
                "Datos crudos": reg_crudo["r"],
                "Datos limpios": reg_limpio["r"],
            },
            {
                "Indicador": "Coeficiente de determinación R²",
                "Datos crudos": reg_crudo["r2"],
                "Datos limpios": reg_limpio["r2"],
            },
        ]
    )


def predecir_precio(regresion, capacidad):
    estimado = regresion["intercepto"] + regresion["pendiente"] * capacidad
    return {
        "precio": float(estimado),
        "rango": (
            float(max(0, estimado - regresion["rmse"])),
            float(estimado + regresion["rmse"]),
        ),
    }
