#!/usr/bin/env python3
from pathlib import Path

import pandas as pd

FUENTE = "https://data.insideairbnb.com/mexico/df/mexico-city/2026-09-23/data/listings.csv.gz"
CORTE = "2026-09-23"
SALIDA = Path(__file__).resolve().parents[1] / "data" / "listings_cdmx.csv"

COLUMNAS = [
    "neighbourhood_cleansed",
    "latitude",
    "longitude",
    "room_type",
    "property_type",
    "accommodates",
    "bedrooms",
    "beds",
    "price",
    "minimum_nights",
    "maximum_nights",
    "availability_365",
    "number_of_reviews",
    "review_scores_rating",
    "reviews_per_month",
    "calculated_host_listings_count",
    "host_is_superhost",
]

RENOMBRE = {
    "neighbourhood_cleansed": "alcaldia",
    "latitude": "latitud",
    "longitude": "longitud",
    "room_type": "tipo_cuarto",
    "property_type": "tipo_propiedad",
    "accommodates": "capacidad",
    "bedrooms": "recamaras",
    "beds": "camas",
    "price": "precio",
    "minimum_nights": "noches_minimas",
    "maximum_nights": "noches_maximas",
    "availability_365": "disponibilidad_365",
    "number_of_reviews": "num_resenas",
    "review_scores_rating": "calificacion",
    "reviews_per_month": "resenas_por_mes",
    "calculated_host_listings_count": "anuncios_por_anfitrion",
    "host_is_superhost": "superanfitrion",
}

TIPOS_CUARTO = {
    "Entire home/apt": "Casa/departamento completo",
    "Private room": "Cuarto privado",
    "Shared room": "Cuarto compartido",
    "Hotel room": "Cuarto de hotel",
}


def main() -> None:
    datos = pd.read_csv(FUENTE, compression="gzip", usecols=COLUMNAS)
    datos = datos.rename(columns=RENOMBRE)
    datos["latitud"] = datos["latitud"].round(3)
    datos["longitud"] = datos["longitud"].round(3)
    datos["tipo_cuarto"] = datos["tipo_cuarto"].map(TIPOS_CUARTO).fillna(datos["tipo_cuarto"])
    datos.to_csv(SALIDA, index=False)
    print(f"Corte {CORTE}: {datos.shape[0]:,} filas, {datos.shape[1]} columnas")
    print(f"Guardado en {SALIDA}")


if __name__ == "__main__":
    main()
