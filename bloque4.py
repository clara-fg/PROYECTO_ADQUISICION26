r"""
EJERCICIO 5

La documentación oficial de la API v0.6 (https://wiki.openstreetmap.org/wiki/API_v0.6)
presenta esta API como la API de edición de OpenStreetMap, que sirve para crear y modificar
elementos del mapa y para descargarlos a partir de su identificador o de una zona delimitada, 
pero no permite buscar un lugar por su nombre. Como en nuestro dataset solo tenemos el nombre, 
la ciudad y el país de cada estadio, esta API no nos sirve para obtener sus coordenadas.
Para ese paso hemos usado Nominatim (https://nominatim.openstreetmap.org), el
geocodificador del proyecto OpenStreetMap. Busca en los datos de OSM por nombre o
dirección y devuelve la posición geográfica de lo que encuentra.

- Consulta: GET https://nominatim.openstreetmap.org/search
- Parámetros utilizados:
    - q -> el texto que se busca.
    - format=json -> la respuesta llega en formato JSON.
    - limit=1 -> solo se devuelve el resultado más relevante.
- Respuesta: una lista de resultados. De cada uno usamos los campos "lat" y "lon".
Llegan como texto, así que los convertimos a número.
- Normas de uso (política de la OSM Foundation):
    - No hace falta registrarse ni usar una clave.
    - Hay que mandar una cabecera User-Agent que identifique la aplicación. No vale
    el valor que ponen por defecto las librerías.
    - El máximo es 1 petición por segundo. Por eso el script espera 1 segundo entre
    consultas.
    - Si no se cumplen estas normas, el acceso puede bloquearse.
"""

import os
import re
import time
import pandas as pd
import plotly.express as px
import requests
import streamlit as st

# EJERCICIO 6

# url de busqueda de Nominatim (el buscador de OpenStreetMap)
URL = "https://nominatim.openstreetmap.org/search"

# OpenStreetMap obliga a identificarse con un User-Agent, si no rechaza la consulta
CABECERAS = {"User-Agent": "Proyecto-AYV-Comillas-ICAI/1.0"}


def crear_excel_estadios():
    partidos = pd.read_excel("partidosWC26.xlsx")
    estadios = partidos[["estadio", "ciudad_partido", "pais_partido"]].drop_duplicates("estadio")
    estadios.to_excel("estadiosWC26.xlsx", index=False)


def buscar_coordenadas(texto):
    parametros = {"q": texto, "format": "json", "limit": 1}
    respuesta = requests.get(URL, params=parametros, headers=CABECERAS, timeout=30)
    datos = respuesta.json()
    time.sleep(1) # la API permite como máximo 1 consulta por segundo
    if len(datos) == 0:
        return None, None
    return float(datos[0]["lat"]), float(datos[0]["lon"])

def coordenadas_estadio(fila):
    # Hay estadios que solo los reconoce por el nombre real, el que va entre paréntesis en
    # el nombre, por lo que hay que extraerlo. Por ejemplo de Los Angeles Stadium (SoFi Stadium)
    # se extrae SoFi Stadium
    nombre = re.search(r"\((.+)\)", fila["estadio"]).group(1)
    lat, lon = buscar_coordenadas(nombre)
    return pd.Series([lat, lon])

def obtener_coordenadas_estadios():
    # Si no existe el Excel de estadios, lo creamos
    if not os.path.exists("estadiosWC26.xlsx"):
        crear_excel_estadios()
    estadios = pd.read_excel("estadiosWC26.xlsx")

    estadios[["latitud", "longitud"]] = estadios.apply(coordenadas_estadio, axis=1)

    estadios.to_excel("estadiosWC26_coordenadas.xlsx", index=False)


# Streamlit vuelve a ejecutar el script cada vez que se toca el selector. Para no repetir
# las consultas a la API cada vez, solo se consulta si todavía no existe el Excel de coordenadas.
if not os.path.exists("estadiosWC26_coordenadas.xlsx"):
    obtener_coordenadas_estadios()

# EJERCICIO 7

st.title("Estadios del Mundial 2026")

partidos = pd.read_excel("partidosWC26.xlsx")
estadios = pd.read_excel("estadiosWC26_coordenadas.xlsx")

rondas = ["Todas"] + list(partidos["ronda"].unique())
ronda = st.selectbox("Ronda", rondas)

if ronda != "Todas":
    partidos = partidos.loc[partidos["ronda"] == ronda].copy()

partidos["goles"] = partidos["marcador_local"] + partidos["marcador_visitante"]

resumen = partidos.groupby("estadio").agg(partidos_jugados=("goles", "count"), goles=("goles", "sum")).reset_index()

resumen = resumen.merge(estadios[["estadio", "ciudad_partido", "latitud", "longitud"]], on="estadio")

fig = px.scatter_geo(
    resumen,
    lat="latitud",
    lon="longitud",
    size="partidos_jugados",
    color="goles",
    hover_name="estadio",
    hover_data=["ciudad_partido", "partidos_jugados", "goles"],
    scope="north america",
    color_continuous_scale="Reds",
    title=f"Partidos y goles por estadio ({ronda})",
)
st.plotly_chart(fig)
