#Clara Ferré y Blanca García grupo 22
r"""

EJERCICIO 2

- URL base: https://api.football-data.org/v4. La autenticación se hace con la cabecera
  X-Auth-Token (el token llega por correo al registrarse).
- Plan gratuito: 10 llamadas por minuto, es decir, 1 llamada cada 6 segundos (por eso se usa
  time.sleep(7) entre llamadas), y 12 competiciones, entre ellas el Mundial (WC) y las 5 grandes
  ligas: PL (Premier League), PD (La Liga), BL1 (Bundesliga), SA (Serie A) y FL1 (Ligue 1).
- Endpoint usado: GET /competitions/{código}/teams?season={año}. Devuelve los equipos de la
  competición y, dentro de cada uno, su plantilla (squad) con el name, la position y la
  dateOfBirth de cada jugador.
- Mundial 2026: /competitions/WC/teams?season=2026 -> 48 selecciones y sus jugadores con una
  sola llamada.
- Ligas: una llamada por liga -> 5 llamadas en total para saber qué clubes juegan en cada una.
- Limitaciones: las plantillas son las actuales de cada equipo (no las de una fecha concreta) y
  la plantilla de alguna selección incluye también al seleccionador (position == "Coach"), que
  hay que descartar.
- Ficheros guardados: la respuesta de cada llamada se guarda en un .json (wc2026.json y
  liga_XXX.json); si ya existen, se leen y no hace falta API-key.
- Documentación oficial: https://www.football-data.org/documentation/quickstart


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
import json
import unicodedata
import pandas as pd
import requests
import matplotlib.pyplot as plt
import plotly.express as px
import streamlit as st


st.title("Bloque 4 · Mundial 2026")

URL_FOOTBALL = "https://api.football-data.org/v4" # url de la API

# almacenamos la información de la API en ficheros .json para no tener que introducir la API-key en cada ejecución
# (y para que el script funcione sin API-key si se entregan estos ficheros junto al script).
# Mundial: wc2026.json. Ligas: liga_PL.json, liga_PD.json, liga_BL1.json, liga_SA.json y liga_FL1.json
ficheros = ["wc2026.json", "liga_PL.json", "liga_PD.json", "liga_BL1.json", "liga_SA.json", "liga_FL1.json"]

# la API-key solo se pide si falta alguno de los ficheros
faltan = False
for fichero in ficheros:
    if not os.path.exists(fichero):
        faltan = True

headers = {}
if faltan:
    # en Streamlit no se puede usar getpass, así que el token se pide con un cuadro de texto oculto
    API_TOKEN = st.text_input("Introduce el token de football-data.org:", type="password")
    if API_TOKEN == "":
        st.stop()   # hasta que no se introduce el token no se sigue ejecutando
    headers = {"X-Auth-Token": API_TOKEN}

# Mundial 2026: si el fichero ya existe, simplemente se lee y se carga como json; si no, se pide a la API (una única llamada)
if os.path.exists("wc2026.json"):
    with open("wc2026.json", "r", encoding="utf-8") as f:
        datos = json.load(f)
else:
    r = requests.get(
        URL_FOOTBALL + "/competitions/WC/teams",
        headers=headers,
        params={"season": 2026},
        timeout=30
    )
    datos = r.json()

    # si el código de status es diferente de 200 --> hay un error y NO se guarda el fichero
    if r.status_code != 200:
        st.error(f"ERROR en la API {r.status_code} {datos}")
        st.stop()
    else:
        with open("wc2026.json", "w", encoding="utf-8") as f:
            json.dump(datos, f, ensure_ascii=False, indent=4)


# EJERCICIO 3

st.header("Ejercicio 3 · Distribución de la fecha de nacimiento")

# los datos ya están cargados arriba (descargados de la API o leídos de wc2026.json)
lista_equipos = datos["teams"] # lista de selecciones: cada una trae su plantilla en "squad"
st.write(f"Selecciones descargadas: {len(lista_equipos)}")

# pasamos el json (anidado) a tabla: una fila por jugador
filas = []
for equipo in lista_equipos:
    for p in equipo.get("squad") or []:
        if p.get("position") == "Coach":
            continue
        fecha = (p.get("dateOfBirth") or "")[:10]
        filas.append({
            "seleccion": equipo["name"],
            "nombre": p.get("name") or "",
            "fecha_nacimiento": fecha if fecha else None,
        }) # añadimos la selección en la que juega cada jugador, su nombre y fecha de nacimiento

tabla_jugadores = pd.DataFrame(filas)
st.write(f"Jugadores del Mundial 2026: {len(tabla_jugadores)}")
st.write(f"Sin fecha de nacimiento: {tabla_jugadores['fecha_nacimiento'].isna().sum()}")
st.dataframe(tabla_jugadores.head())

fechas_dt = pd.to_datetime(tabla_jugadores["fecha_nacimiento"], errors="coerce").dropna() # creamos la serie de pandas con las fechas y eliminando las fechas de nacimiento que son nulas --> 1
jugadores_meses = fechas_dt.dt.month.value_counts().reindex(range(1, 13), fill_value=0) # extraemos el mes de cada fecha y contamos las apariencias
# reindex obliga a que aparezcan los 12 meses del año

# esperado si el mes de nacimiento no influyera: reparto proporcional a los días de cada mes
dias = [31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
esperado = []
for d in dias:
    esperado.append(len(fechas_dt) * d / 365.25)
# calculamos cuántos jugadores se esperaría que nacieran en cada mes si los nacimientos estuvieran repartidos uniformemente a lo largo del año
# tenemos en cuenta los años bisiestos

meses = ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"]

# hacemos el gráfico de lo observado (cuando han nacido realmente) y lo esperado si fuera uniforme
fig_meses = plt.figure(figsize=(15, 7))
plt.bar(meses, jugadores_meses.values, color="#2a6f97", label="Observado")
plt.plot(meses, esperado, color="#e07a1f", marker="o", label="Esperado si fuera uniforme")
plt.title("Jugadores del Mundial 2026 por mes de nacimiento (n = " + str(len(fechas_dt)) + ")")
plt.xlabel("Mes")
plt.ylabel("Número de jugadores")
plt.legend()
st.pyplot(fig_meses)

# realizamos el análisis estadístico final de las fechas de nacimiento con una chi cuadrado
chi2 = 0
# se calcula para cada uno de los 12 meses el valor: (Observado - Esperado)² / Esperado.
# la suma de todos los meses es el estadístico chi-cuadrado, que se compara con 19.68:
# el valor crítico de la tabla para 11 grados de libertad (12 meses - 1) y un nivel de significación del 5 %

for k in range(12):
    chi2 = chi2 + (jugadores_meses.values[k] - esperado[k]) ** 2 / esperado[k]
st.write(f"Chi-cuadrado: {round(chi2, 2)} (valor crítico con 11 grados de libertad y 5%: 19.68)")
if chi2 > 19.68:
    st.write("La distribución por meses no es uniforme")
else:
    st.write("No hay evidencia de que los meses se distribuyan de forma distinta a la uniforme")
# jugadores_meses.values[k] --> jugadores observados en ese mes.
# esperado[k] --> jugadores esperados en ese mes.

# agrupamos los meses en trimestres para comparar los nacimientos observados y esperados en cada uno de ellos,
# y calculamos el porcentaje de jugadores nacidos durante el primer semestre del año
# para analizar si existe una mayor concentración de nacimientos en los primeros meses.
nombres_trim = ["T1 (ene-mar)", "T2 (abr-jun)", "T3 (jul-sep)", "T4 (oct-dic)"]
for t in range(4):
    observado_t = jugadores_meses.values[t * 3: t * 3 + 3].sum()
    esperado_t = esperado[t * 3] + esperado[t * 3 + 1] + esperado[t * 3 + 2]
    st.write(f"{nombres_trim[t]} observado: {observado_t}, esperado: {round(esperado_t, 1)}, "
             f"diferencia: {round((observado_t / esperado_t - 1) * 100, 1)} %")

primer_semestre = jugadores_meses.values[0:6].sum()
st.write(f"Nacidos en el primer semestre: {primer_semestre} de {len(fechas_dt)} "
         f"({round(primer_semestre / len(fechas_dt) * 100, 1)} %)")

r"""
PREGUNTA 3 · DISTRIBUCIÓN DE LA FECHA DE NACIMIENTO
---------------------------------------------------

Se han analizado los 1247 jugadores con fecha de nacimiento (la API devuelve 1249 entradas;
al descartar al seleccionador de Senegal, que aparece en su plantilla con position ==
"Coach", quedan 1248 jugadores, uno de ellos sin fecha). Se ha usado un gráfico de barras
por mes con una línea de lo esperado si los nacimientos fueran uniformes (reparto
proporcional a los días de cada mes), porque son 12 categorías ordenadas y así se compara
cada mes con su valor esperado a la vez.

Resultados

- Los meses con más nacimientos son junio (123), febrero (122), enero (120) y marzo (117);
  los que menos, noviembre (79), diciembre (87) y octubre (88).
- Por trimestres: T1 = 359 jugadores frente a 308,1 esperados (+16,5 %), T2 = 329 frente a
  310,7 (+5,9 %), T3 = 305 frente a 314,1 (−2,9 %) y T4 = 254 frente a 314,1 (−19,1 %).
- Nacieron en el primer semestre 688 jugadores (55,2 %), frente a los 618,8 esperados (+11,2
  %).
- Prueba χ² de bondad de ajuste: 27,74 > 19,68 (valor crítico con 11 grados de libertad y 5
  %), por lo que se rechaza que los nacimientos se repartan de forma uniforme.

Conclusiones

- Hay una sobrerrepresentación de los nacidos en los primeros meses del año y una
  infrarrepresentación de los nacidos en octubre-diciembre. Es compatible con el efecto de
  edad relativa: en las categorías de formación los jugadores se agrupan por año de
  nacimiento, así que los nacidos a principios de año son más maduros físicamente, destacan
  más y tienen más opciones de ser seleccionados y llegar a la élite.
- Matices: asociación no es causalidad (el test solo dice que la distribución no es
  uniforme, no explica por qué); la muestra son solo jugadores de élite; y cada país agrupa
  por edad en fechas distintas (unos por año natural y otros por curso escolar, como
  Inglaterra desde septiembre), lo que mezcla efectos y suaviza el patrón.
- Comprobación: hay 5 jugadores nacidos un 1 de enero, que podría ser una fecha por defecto;
  sin ellos el χ² es 26,73, así que la conclusión no cambia.
"""


# EJERCICIO 4

st.header("Ejercicio 4 · Las 5 grandes ligas en el Mundial 2026")

# leemos el excel de jugadores del Bloque 1
df_jugadores = pd.read_excel("jugadoresWC2026.xlsx")

# equipos de las 5 grandes ligas (una llamada por liga)
ligas = {"PL": "Premier League", "PD": "La Liga", "BL1": "Bundesliga", "SA": "Serie A", "FL1": "Ligue 1"}
temporada_ligas = 2025  # temporada 2025/26: la que se estaba jugando antes del Mundial

lista_clubes = {}   # liga -> lista de equipos devueltos por la API
for codigo in ligas:
    fichero = "liga_" + codigo + ".json"
    if os.path.exists(fichero): # si la liga ya está guardada, se lee del fichero
        with open(fichero, "r", encoding="utf-8") as f:
            datos_liga = json.load(f)
        lista_clubes[ligas[codigo]] = datos_liga["teams"]
    else: # si no, hacemos la peticion de los datos a la API y la guardamos
        r = requests.get(URL_FOOTBALL + "/competitions/" + codigo + "/teams", headers=headers,
                         params={"season": temporada_ligas}, timeout=30)
        datos_liga = r.json()
        if r.status_code != 200:
            st.error(f"ERROR en la API {codigo} {r.status_code} {datos_liga}")
        else:
            with open(fichero, "w", encoding="utf-8") as f:
                json.dump(datos_liga, f, ensure_ascii=False, indent=4)
            lista_clubes[ligas[codigo]] = datos_liga["teams"]
        time.sleep(7)     # 10 llamadas por minuto
    if ligas[codigo] in lista_clubes:
        st.write(f"{ligas[codigo]} -> clubes: {len(lista_clubes[ligas[codigo]])}")

# si alguna liga ha dado error (por ejemplo, por pasar el límite de llamadas), basta con volver a ejecutar:
# las ligas ya guardadas se leen de su fichero y solo se piden las que faltan
if len(lista_clubes) < 5:
    st.error("Faltan ligas por descargar, inténtalo de nuevo")
    st.stop()

# limpiamos los nombres de los clubes para poder compararlos
palabras_genericas = ["fc", "cf", "ac", "afc", "sc", "sv", "as", "ss", "ssc", "us", "cd", "ud", "rc", "rcd",
                      "club", "de", "del", "la", "c", "f", "calcio", "1"]


# Estas funciones sirven para comparar los nombres de los clubes del Excel con los de la API, que no se escriben igual
# (tildes, mayúsculas, signos y palabras como FC o CF): se pasan a minúsculas, sin tildes ni signos y sin esas palabras genéricas.
# La función normalizar_texto la hemos implementado a través de la IA. Hemos preguntado a los profesores de prácticas y nos dieron el ok para poder usarla en la entrega del bloque.
def normalizar_texto(texto: str) -> str:
    texto = unicodedata.normalize("NFKD", str(texto).lower())
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[^a-z0-9]+", " ", texto)
    return " ".join(texto.split())

def limpiar_club(texto: str) -> str:
    palabras = []
    for palabra in normalizar_texto(texto).split():
        if palabra not in palabras_genericas and not palabra.isdigit():
            palabras.append(palabra)
    return " ".join(palabras)

# club (limpio) -> liga, y número de jugadores que hay en las plantillas de cada liga
clubes_liga = {}
jugadores_liga = {}
for liga in lista_clubes:
    jugadores_liga[liga] = 0
    for equipo in lista_clubes[liga]:
        clubes_liga[limpiar_club(equipo["name"])] = liga
        jugadores_liga[liga] = jugadores_liga[liga] + len(equipo.get("squad") or [])

# Clubes del Excel cuyo nombre es muy distinto al de la API: nombre del Excel -> nombre en la API
correcciones = {
    "Atalanta Bergamo": "Atalanta BC",
    "Paris FC": "Paris FC",
} # corregimos algunos nombre que no corresponden con los nombres de la API

def buscar_liga(club): # recibe el nombre de un club y devuelve la liga a la que pertenece
    if club in correcciones: # Si el club está en el diccionario de correcciones
        return clubes_liga.get(limpiar_club(correcciones[club]), "Otras") # usa el nombre corregido si está en el diccionario correcciones
    clave = limpiar_club(club) # Limpia y normaliza el nombre
    if clave == "":
        return "Otras"
    if clave in clubes_liga:                # el mismo nombre
        return clubes_liga[clave] # Busca una coincidencia exacta en el diccionario clubes_liga
    encontrados = []
    for otro in clubes_liga:                # el club del Excel es una versión más corta del de la API
        palabras_otro = otro.split()
        dentro = True
        for palabra in clave.split():
            if palabra not in palabras_otro:
                dentro = False
        if dentro:
            encontrados.append(otro)
    if len(encontrados) == 1:               # si hay más de una opción es ambiguo: no lo asignamos
        return clubes_liga[encontrados[0]] # si encuentra una única coincidencia, devuelve la liga correspondiente
    return "Otras" # Si encuentra varias coincidencias o ninguna, devuelve "Otras"

df_jugadores["liga"] = df_jugadores["club_jugador"].apply(buscar_liga)

# comprobación: clubes de las 5 grandes ligas que no han aparecido en el Excel y
# clubes que comparten alguna palabra con un club de las 5 ligas
clubes_asignados = list(df_jugadores[df_jugadores["liga"] != "Otras"]["club_jugador"].apply(limpiar_club).unique())
st.write(f"Clubes de las 5 ligas con jugadores en el Mundial: {len(clubes_asignados)} de {len(clubes_liga)}")

dudosos = []
for club in df_jugadores[df_jugadores["liga"] == "Otras"]["club_jugador"].unique():
    for palabra in limpiar_club(club).split():
        for otro in clubes_liga:
            if palabra in otro.split() and club not in dudosos:
                dudosos.append(club)
st.write("Clubes a revisar a mano (¿son de alguna de las 5 ligas?):")
st.write(dudosos)
# si alguno es de las 5 ligas, se añade al diccionario 'correcciones' de arriba

# jugadores por liga: cuántos de los que juegan en cada liga están en el Mundial
resumen_ligas = []
for liga in ligas.values(): # recorre todas las ligas
    en_plantillas = jugadores_liga[liga]
    en_mundial = len(df_jugadores[df_jugadores["liga"] == liga]) #cuenta cuántos jugadores del Mundial juegan en esa liga
    han_jugado = len(df_jugadores[(df_jugadores["liga"] == liga) & (df_jugadores["partidos_jugados"] > 0)]) # cuántos de esos jugadores llegaron a jugar al menos un partido
    resumen_ligas.append([liga, en_plantillas, en_mundial, han_jugado, round(en_mundial / en_plantillas * 100, 1)]) # porcentaje de todos los jugadores de la liga estuvo presente en el Mundial.

tabla_ligas = pd.DataFrame(resumen_ligas, columns=["liga", "jugadores_en_la_liga", "convocados_mundial",
                                                   "han_jugado_mundial", "% de la liga en el Mundial"])
tabla_ligas = tabla_ligas.sort_values("convocados_mundial", ascending=False)# ordena las ligas de mayor a menor número de jugadores convocados.
total_mundial = len(df_jugadores) # total de jugadores
total_5_ligas = len(df_jugadores[df_jugadores["liga"] != "Otras"]) # jugadores que pertenecen a alguna de las cinco grandes ligas.
st.write(f"Jugadores del Mundial 2026: {total_mundial}")
st.write(f"Jugadores de las 5 grandes ligas: {total_5_ligas} ({round(total_5_ligas / total_mundial * 100, 1)} %)")
st.dataframe(tabla_ligas)

# ligas más representadas (incluyendo el resto de ligas)
conteo = df_jugadores["liga"].value_counts()

fig_ligas = plt.figure(figsize=(10, 6))
plt.bar(conteo.index, conteo.values, color="#2a6f97")
for k in range(len(conteo)):
    plt.text(k, conteo.values[k] + 5, str(conteo.values[k]), ha="center")
plt.title("Jugadores del Mundial 2026 según la liga en la que juegan")
plt.ylabel("Número de jugadores")
st.pyplot(fig_ligas)

# distribución de los jugadores de cada selección entre las 5 grandes ligas y el resto
categorias = ["Premier League", "La Liga", "Bundesliga", "Serie A", "Ligue 1", "Otras"]
selecciones = list(df_jugadores["seleccion_nacional"].unique())

# crea una tabla para analizar de qué ligas proceden los jugadores de cada selección nacional
tabla_sel = {}
for sel in selecciones:
    jug_sel = df_jugadores[df_jugadores["seleccion_nacional"] == sel] # filtra únicamente los jugadores de esa selección
    cuenta = []
    for cat in categorias: # cuántos jugadores de la selección juegan en cada categoría
        cuenta.append(len(jug_sel[jug_sel["liga"] == cat]))
    tabla_sel[sel] = cuenta # guarda los resultados

tabla_selecciones = pd.DataFrame(tabla_sel, index=categorias).T # dataframe: fila --> seleccion, columna --> liga
tabla_selecciones["total"] = tabla_selecciones.sum(axis=1)
tabla_selecciones["pct_5_grandes"] = ((tabla_selecciones["total"] - tabla_selecciones["Otras"])
                                      / tabla_selecciones["total"] * 100).round(1) # porcentaje en las 5 grandes ligas
tabla_selecciones = tabla_selecciones.sort_values("pct_5_grandes", ascending=False) # ordenar el resultado
st.dataframe(tabla_selecciones)

colores = ["purple", "orange", "firebrick", "teal", "olivedrab", "silver"]

# crea un gráfico de barras horizontales apiladas que muestra de qué ligas proceden los jugadores de cada selección
fig_sel = plt.figure(figsize=(12, 14))
izquierda = [0] * len(tabla_selecciones)
for k in range(len(categorias)):
    porcentaje = tabla_selecciones[categorias[k]] / tabla_selecciones["total"] * 100
    plt.barh(tabla_selecciones.index, porcentaje, left=izquierda, color=colores[k], label=categorias[k])
    izquierda = izquierda + porcentaje.values
plt.gca().invert_yaxis()
plt.title("Distribución de los jugadores de cada selección por liga (%)")
plt.xlabel("% de jugadores de la selección")
plt.legend(loc="lower right")
st.pyplot(fig_sel)

r"""
PREGUNTA 4 · LIGAS MÁS REPRESENTADAS Y DISTRIBUCIÓN POR SELECCIÓN
-----------------------------------------------------------------

Ligas más representadas

- 487 de los 1248 jugadores (39,0 %) juegan en una de las 5 grandes ligas y 761 (61,0 %) en
  otras ligas.
- Entre las 5 grandes: Premier League 163 (33,5 % de los 487), Bundesliga 101 (20,7 %), La
  Liga 80 (16,4 %), Ligue 1 77 (15,8 %) y Serie A 66 (13,6 %).
- La Premier League es también la que más jugadores del Mundial aporta en relación con su
  tamaño: el 24,7 % de los jugadores de sus plantillas está en el Mundial, frente al 17,9 %
  de la Bundesliga, el 12,8 % de la Ligue 1, el 11,1 % de La Liga y el 9,6 % de la Serie A.
  Además, es la liga que tiene jugadores de más selecciones (37 de las 48).
- Aunque la Serie A es una de las 5 grandes, es la que menos jugadores aporta, y la Ligue 1
  supera a La Liga en porcentaje de su plantilla.

Distribución por selección (gráfico de barras apiladas, en % de la plantilla de cada
selección)

- Hay dos bloques claros. 18 de las 48 selecciones tienen al menos la mitad de su plantilla
  en las 5 grandes ligas (la mediana es el 32,7 %). Encabezan la lista España (100 %),
  Alemania e Inglaterra (96,2 %), Francia (92,3 %), Suiza (88,5 %) y Países Bajos (84,6 %).
- Las selecciones de países con una gran liga dependen sobre todo de su propia liga:
  Inglaterra tiene 21 de 26 jugadores en la Premier League, Alemania 19 en la Bundesliga y
  España 17 en La Liga (Austria también concentra 13 en la Bundesliga). Otras reparten entre
  varias ligas: Francia (Ligue 1: 8, Premier: 7, Serie A: 4), Suiza, Bélgica o Argentina.
- Cada liga tiene "clientes" propios: la Ligue 1 aporta muchos jugadores a selecciones
  africanas (Senegal 8, Ghana 6, Marruecos 5, Argelia 5), la Serie A destaca en Croacia (7)
  y la Premier League en Brasil, Suecia y Escocia (8 cada una).
- En el extremo contrario, 5 selecciones no tienen ningún jugador en las 5 grandes ligas
  (Qatar, IR Irán, Curaçao, Irak y Panamá) y otras 6 solo tienen uno (Sudáfrica, Uzbekistán,
  Cabo Verde, Nueva Zelanda, Jordania y Arabia Saudí). Son selecciones de Asia, Oceanía,
  África y Centroamérica y Caribe, con jugadores que juegan sobre todo en sus ligas
  nacionales.
"""

# impacto de la ampliación a 48 selecciones: comparación con 2018 y 2022
mundiales = ["2018", "2022", "2026"]
# Número total de jugadores de cada Mundial.
jugadores_totales = [736, 831, total_mundial]
# Número de jugadores que pertenecen a las 5 grandes ligas europeas.
jugadores_5_ligas = [385, 417, total_5_ligas]

porcentajes = []
for k in range(3): # calcula los porcentajes
    porcentajes.append(jugadores_5_ligas[k] / jugadores_totales[k] * 100)
    st.write(f"{mundiales[k]} -> total: {jugadores_totales[k]}, 5 grandes ligas: {jugadores_5_ligas[k]} "
             f"({round(porcentajes[k], 1)} %)")

fig_mundiales = plt.figure(figsize=(13, 5))
plt.subplot(1, 2, 1)
# compara el número total de jugadores de cada Mundial con el número de jugadores que pertenecen a las cinco grandes ligas
plt.bar(mundiales, jugadores_totales, color="silver", label="Jugadores totales")
plt.bar(mundiales, jugadores_5_ligas, color="teal", label="Jugadores 5 grandes ligas")
plt.title("Jugadores por Mundial")
plt.legend()
plt.subplot(1, 2, 2)
# dibuja una barra para cada Mundial usando como altura su porcentaje de jugadores de las 5 grandes ligas.
plt.bar(mundiales, porcentajes, color="teal")
for k in range(3):
    plt.text(k, porcentajes[k] + 0.5, str(round(porcentajes[k], 1)) + "%", ha="center")
plt.title("% de jugadores de las 5 grandes ligas")
plt.ylim(0, 70)
st.pyplot(fig_mundiales)

# compara las selecciones que ya estuvieron en el Mundial de 2022 con las selecciones nuevas que aparecen en 2026, para ver cuántos de sus jugadores juegan en las cinco grandes ligas.
selecciones_2022 = ["Mexico", "South Korea", "Canada", "Qatar", "Switzerland", "Brazil", "Morocco", "USA",
                    "Australia", "Germany", "Ecuador", "Netherlands", "Japan", "Tunisia", "Belgium", "IR Iran",
                    "Spain", "Saudi Arabia", "Uruguay", "France", "Senegal", "Argentina", "Portugal", "England",
                    "Croatia", "Ghana"]

repetidas = df_jugadores[df_jugadores["seleccion_nacional"].isin(selecciones_2022)]
nuevas = df_jugadores[~df_jugadores["seleccion_nacional"].isin(selecciones_2022)]

for nombre, grupo in [("Selecciones que ya jugaron en 2022", repetidas), ("Selecciones nuevas en 2026", nuevas)]:
    en_5 = len(grupo[grupo["liga"] != "Otras"])
    st.write(f"{nombre} -> {len(grupo)} jugadores, {en_5} en las 5 grandes ligas ({round(en_5 / len(grupo) * 100, 1)} %)")

r"""
PREGUNTA 4 · IMPACTO DE LA AMPLIACIÓN A 48 SELECCIONES
------------------------------------------------------

    Mundial                 Jugadores               En las 5 grandes ligas  %
    2018                    736                     385                     52,3 %
    2022                    831                     417                     50,2 %
    2026                    1248                    487                     39,0 %

- Sí ha habido impacto. En valor absoluto aumentan los jugadores de las 5 grandes ligas (de
  417 a 487, +16,8 %), pero el total de jugadores crece mucho más (de 831 a 1248, +50,2 %),
  así que su peso relativo cae 11,2 puntos (del 50,2 % al 39,0 %). Entre 2018 y 2022 había
  bajado solo 2,1 puntos, por lo que la caída de 2026 no sigue la tendencia anterior.
- La caída se debe a las selecciones nuevas. Las 26 selecciones que ya jugaron en 2022
  tienen el 51,6 % de sus jugadores (349 de 676) en las 5 grandes ligas, prácticamente igual
  que en 2022 (50,2 %). Las 22 selecciones nuevas solo tienen el 24,1 % (138 de 572). Es
  decir, la ampliación no ha cambiado el reparto de las selecciones tradicionales, pero ha
  añadido muchos jugadores que juegan en otras ligas.
- Limitaciones: los datos de 2018 y 2022 son los del enunciado; los de 2026 usan el club
  actual de cada jugador y la asignación de ligas se hace comparando los nombres de los
  clubes con los de la API. La comparación de las 26 selecciones con 2022 no es exacta,
  porque 6 de las 32 selecciones de 2022 no participan en 2026.

CONCLUSIÓN GENERAL
------------------

La fecha de nacimiento no se reparte de forma uniforme entre los jugadores del Mundial: hay
más nacidos en los primeros meses del año, de acuerdo con el efecto de edad relativa. Las 5
grandes ligas siguen siendo el principal origen de los jugadores (sobre todo la Premier
League), con unas selecciones muy dependientes de ellas y otras casi nada. La ampliación a
48 selecciones aumenta el número de jugadores de estas ligas, pero reduce su peso relativo
del 50,2 % al 39,0 % porque las selecciones nuevas, en su mayoría, tienen a sus jugadores en
otras ligas.
"""

# EJERCICIO 6

# url de busqueda de Nominatim (el buscador de OpenStreetMap)
URL_NOMINATIM = "https://nominatim.openstreetmap.org/search"

# OpenStreetMap obliga a identificarse con un User-Agent, si no rechaza la consulta
CABECERAS = {"User-Agent": "Proyecto-AYV-Comillas-ICAI/1.0"}


def crear_excel_estadios():
    partidos = pd.read_excel("partidosWC26.xlsx")
    estadios = partidos[["estadio", "ciudad_partido", "pais_partido"]].drop_duplicates("estadio")
    estadios.to_excel("estadiosWC26.xlsx", index=False)


def buscar_coordenadas(texto):
    parametros = {"q": texto, "format": "json", "limit": 1}
    respuesta = requests.get(URL_NOMINATIM, params=parametros, headers=CABECERAS, timeout=30)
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


# EJERCICIO 7 - Mapa de los estadios

st.header("Ejercicio 7 · Estadios del Mundial 2026")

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
