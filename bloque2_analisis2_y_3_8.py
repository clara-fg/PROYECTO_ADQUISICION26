import pandas as pd
import plotly.express as px
import streamlit as st


partidos = pd.read_excel("partidosWC26.xlsx")
partidos["ronda"] = partidos["ronda"].str.strip()

jugadores = pd.read_excel("jugadoresWC26.xlsx")
eventos = pd.read_excel("eventosWC26.xlsx")


"""ANÁLISIS 2: Rendimiento de jugadores clave"""

"4) Gráfico de dispersión"

selecciones_filtro = [] # selección a elegir como filtro
posiciones_filtro = [] # posición a elegir como filtro
rango_partidos_jugados = None # número de partidos a elegir como filtro


datos = jugadores[jugadores["minutos_jugados"] >= 180] # filtramos por los jugadores que han jugado más de 180 min

if selecciones_filtro:
    datos = datos[datos["seleccion_nacional"].isin(selecciones_filtro)] # si se elige una selección, se filtra a partir de ella
if posiciones_filtro:
    datos = datos[datos["posicion"].isin(posiciones_filtro)] # si se elige una posición, se filtra a partir de ella
if rango_partidos_jugados: # si se elige un número de partidos, se filtra a partir de él
    datos = datos[datos["partidos_jugados"].between(*rango_partidos_jugados)] # * desempaqueta la información para que pueda ser procesada

fig = px.scatter(
    data_frame = datos, 
    x = "valor_mercado", 
    y = "calificacion_media",
    color = "posicion",
    log_x=True,
    color_discrete_map = {"FWD": "khaki", 
                        "MID": "palevioletred",
                        "DEF": "firebrick", 
                        "GK": "teal"},
    hover_data=["seleccion_nacional", "partidos_jugados", "minutos_jugados"],
    labels = {"valor_mercado": "Valor de mercado", "calificacion_media": "Calificación media"},
    title = "Valor de mercado vs Calificación media")

fig.show()

correlacion = datos["valor_mercado"].corr(datos["calificacion_media"]) # correlación entre la calificación y el valor de mercado
print(f"Correlación entre la calificación y el valor de mercado:, {correlacion}")

# ¿Qué conclusiones pueden obtenerse? ¿Qué correlación existe entre ambas variables?
# Podemos observar que hay una correlación positiva entre ambas variables. 
# Así, podemos concluir que los jugadores con mayor valor en el mercado también suelen ser los que mejor rendimiento han mostrado.




"5) Definir métricas"

metrica = "metrica_agregada" # métrica a elegir como filtro
min_minutos = 180 

jugadores_copia1 = jugadores.copy()
jugadores_copia1["ranking"] = jugadores_copia1["valor_mercado"].rank(ascending = False, method = "min").astype(int) # rank de valor_mercado en orden descendente, por la cantidad / número (densidad)
# rankeamos los jugadores según su valor en el mercado

rendimiento = jugadores_copia1[jugadores_copia1["minutos_jugados"] > 0].copy() # calculamos el rendimiento de los jugadores que han jugado (minutos > 0)
minuto = rendimiento["minutos_jugados"]
rendimiento["goles_minuto"] = rendimiento["goles"] / minuto
rendimiento["goles_asistencias_minuto"] = (rendimiento["goles"] + rendimiento["asistencias"]) / minuto
rendimiento["asistencias_minuto"] = rendimiento["asistencias"] / minuto
rendimiento["goles_concedidos_minuto"] = rendimiento["goles_concedidos"] / minuto
rendimiento["tarjetas_amarillas_minuto"] = rendimiento["tarjetas_amarillas"] / minuto
rendimiento["tarjetas_rojas_minuto"] = rendimiento["tarjetas_rojas"] / minuto

rendimiento["metrica_agregada"] = (3 * rendimiento["goles_minuto"] 
                                        + 2 * rendimiento["asistencias_minuto"] 
                                        - rendimiento["tarjetas_amarillas_minuto"] 
                                        - 2 * rendimiento["tarjetas_rojas_minuto"]
                                        - rendimiento["goles_concedidos_minuto"]) # métrica del enunciado 

datos5 = rendimiento[rendimiento["minutos_jugados"] >= min_minutos]
if metrica == "goles_concedidos_minuto":
    datos5 = datos5[datos5["posicion"] == "GK"] # solo los porteros tienen goles concedidos

negativo = ["goles_concedidos_minuto", "tarjetas_amarillas_minuto", "tarjetas_rojas_minuto"] # métricas que restan
ascendente = metrica in negativo # ordenamos según las métricas que restan
top = datos5.sort_values([metrica, "minutos_jugados"], ascending=[ascendente, False]).head(15).copy() # top son los jugadores ordenados por la métrica elegida y minutos jugados


top["jugador"] = top.index.astype(str) # el nombre del jugador es el index
top50 = int((top["ranking"] <= 50).sum()) # ranking de los primeros 50 
top["ranking"] = top["ranking"].astype(str) + "º" # lo escribimos en ordinal

fig = px.bar(
    data_frame = top, 
    x = metrica, 
    y = "jugador",
    orientation = "h",
    text = "ranking",
    color = "calificacion_media",
    color_continuous_scale="Blues",
    title = "Jugador por métrica agregada",
    hover_data=["minutos_jugados", "goles", "asistencias", "valor_mercado"],
    category_orders = {"jugador": top["jugador"].tolist()[::-1]})

fig.update_layout(width = 900, height = 500)
fig.show()

print(f"{top50} están entre los 50 jugadores más valiosos")

# ¿Coinciden los jugadores más valiosos con los que mejor rendimiento han dado?
# Podemos observar que solo algunos de los más valiosos son los que más rinden, ya que solo 5 de los 15 mejores están en el top 50


"6) Gráfico de burbujas"

selecciones_filtro = [] # selección a elegir como filtro
posiciones_filtro = [] # posición a elegir como filtro
min_minutos = 90

jugadores_filtro = rendimiento[rendimiento["minutos_jugados"] >= min_minutos].copy() # calculamos el rendimiento de los jugadores que han jugado (minutos > 0)
if selecciones_filtro:  # si se elige una selección, se filtra a partir de ella
    jugadores_filtro = jugadores_filtro[jugadores_filtro["seleccion_nacional"].isin(selecciones_filtro)]
if posiciones_filtro:  # si se elige una posición, se filtra a partir de ella
    jugadores_filtro = jugadores_filtro[jugadores_filtro["posicion"].isin(posiciones_filtro)]
    
jugadores_filtro["ha_marcado"] = (jugadores_filtro["goles"] >= 1).map({True: "Ha marcado", False: "No ha marcado"}) # distinguimos entre los jugadores que marcan gol y los que no


fig = px.scatter(
    data_frame = jugadores_filtro,
    x = "minutos_jugados",
    y = "calificacion_media",
    size = "valor_mercado",
    color = "ha_marcado",
    hover_data = ["seleccion_nacional", "posicion", "goles", "asistencias", "valor_mercado"],
    color_discrete_map={
        "Ha marcado": "darkturquoise",
        "No ha marcado": "coral"},
    labels = {"minutos_jugados": "Minutos jugados", "valor_mercado": "Valor de Mercado", "calificacion_media": "Calificacion media"},
    title = "Relación entre Minutos Jugados, Calificación Media y Valor de Mercado"
)

fig.update_layout(
    width=900,
    height=600)

fig.add_hline(y=jugadores_filtro["calificacion_media"].mean(), line_dash="dot", annotation_text="Calificación media del grupo") # media de calificación en horizontal
fig.show()


# ¿Se observan casos de sobrerendimiento o infrarrendimiento de jugadores?
# Se pueden observar algunos valores atípicos que implicaría sobrerrendimiento o infrarendimiento.




"ANÁLISIS 3"

"8) Defina un “Índice de Invervención Arbitral” "
"(tarjeta amarilla=1 punto; tarjeta roja=3 puntos, VAR Review=1 punto, Gol=0.2 puntos). "
"Represente para cada árbitro (eje Y) el valor en sus partidos arbitrados (eje X) y la media del índice. "
"Permita filtrar por Ronda y Selección."


rondas_disponibles = ["Group Stage", "Round of 32", "Round of 16", "Quarter-finals",
                "Semi-finals", "Third-place match", "Final"] # todas las rondas que hay para filtrar por ellas
seleccion_filtro = "Todas" # selección a elegir como filtro

eventos_arbitro = eventos.copy()

puntuaciones = {
    "Yellow Card": 1,
    "Red Card": 3,
    "VAR Review": 1,
    "Goal": 0.2
} # puntuaciones de los eventos


puntos_arb = eventos_arbitro["tipo_evento"].map(puntuaciones).fillna(0).round(1) # puntos del árbitro
indice_partidos = puntos_arb.groupby(eventos_arbitro["index_partido"]).sum() # por índice de partido, agrupamos los puntos de los árbitros en cada partido

arbitros = partidos.copy()
arbitros["indice_partidos"] = arbitros.index # el índice de los partidos es el índice del df
arbitros["indice"] = arbitros["indice_partidos"].map(indice_partidos).fillna(0).round(1) # rellenamos indice con la puntuación de los árbitros, y si es nulo, por 0

filtrado = arbitros[arbitros["ronda"].isin(rondas_disponibles)] # filtramos por la ronda
if seleccion_filtro != "Todas": # si se elige una selección, se filtra a partir de ella, en visitante como en local
    filtrado = filtrado[(filtrado["seleccion_local"] == seleccion_filtro) | (filtrado["seleccion_visitante"] == seleccion_filtro)]

media = filtrado.groupby("arbitro_partido")["indice"].mean().sort_values() # calculamos la media agrupada del árbitro del partido y el índice ordenados


fig = px.scatter(
    data_frame = filtrado,
    x = "indice",
    y = "arbitro_partido",
    hover_data = ["ronda", "arbitro_partido"],
    color = "ronda",
    color_discrete_map={
        "Group Stage": "skyblue",
        "Round of 32": "palevioletred",
        "Round of 16": "khaki",
        "Quarter-finals": "firebrick",
        "Semi-finals": "darkseagreen",
        "Third-place match": "darkorchid",
        "Final": "teal"},
    labels = {"indice": "Índice de intervención arbitral", "arbitro_partido": "Árbitro del partido"},
    title = "Índice de intervención arbitral por árbitro")

fig.add_scatter(x = media.values, y = media.index, mode = "markers", name = "Media del árbitro", marker_color = "darkmagenta") 
# añadimos al gráfico de dispersión la media de cada árbitro de todos los partidos que ha arbitrado
fig.update_layout(width = 900, height = 400)

fig.show()


# ¿Qué conclusiones puede obtener?
# De forma general, la gran mayoría de los árbitros suele intervenir poco durante los partidos, aunque en algunos casos, intervienen más.
# Suelen intervenir más en octavos, cuartos y semifinales que en las fases iniciales.
# Para cada selección, ¿qué árbitros han sido menos severos de todos los que han disputado y cuáles más? 
# Intervenciones menores: Drew Fischer, Clément Turpin y Jesús Valenzuela.
# Intervenciones mayores: Wilton Sampaio, Slavko Vincic y Alireza Faghani.

# ¿Hay coincidencias en los árbitros de dichos partidos?
# Sí, hay coincidencias: algunas de ellas corresponden al mismo partido, los árbitros pueden arbitrar varias veces.




"""STREAMLIT"""


%%writefile streamlit_bloque2_analisis2.py


import pandas as pd
import plotly.express as px
import streamlit as st

partidos = pd.read_excel("partidosWC26.xlsx")
partidos["ronda"] = partidos["ronda"].str.strip()

jugadores = pd.read_excel("jugadoresWC26.xlsx")
eventos = pd.read_excel("eventosWC26.xlsx")


def mostrar_figura(fig):
    st.plotly_chart(fig) # función para mostrar la figura directamente

st.set_page_config(
    page_title="Rendimiento de jugadores clave",
    layout="wide")

selecciones = sorted(jugadores["seleccion_nacional"].unique()) # ordenamos las selecciones y nos quedamos con los valores únicos
posiciones = sorted(jugadores["posicion"].unique()) # ordenamos las posiciones y nos quedamos con los valores únicos

st.header("Análisis 2")
st.subheader("4) Valor de mercado vs calificación media (≥ 180 minutos)")

datos = jugadores[jugadores["minutos_jugados"] >= 180] # filtramos por los jugadores que han jugado más de 180 min

c1, c2, c3 = st.columns(3)
sel4 = c1.multiselect("Selecciones", selecciones, key = "s4") # selección a elegir como filtro
pos4 = c2.multiselect("Posiciones", posiciones, key = "p4") # posición a elegir como filtro
pj_min, pj_max = int(datos["partidos_jugados"].min()), int(datos["partidos_jugados"].max()) # número min partidos y max partidos a elegir
rango = c3.slider("Partidos jugados", pj_min, pj_max, (pj_min, pj_max), key="pj4") # número de partidos a elegir como filtro


datos = datos[datos["partidos_jugados"].between(*rango)]
if sel4: # se filtra con la selección elegida
    datos = datos[datos["seleccion_nacional"].isin(sel4)]
if pos4: # se filtra con la posición elegida
    datos = datos[datos["posicion"].isin(pos4)]


st.title("Valor de Mercado vs Calificación Media")

fig = px.scatter(
    data_frame = datos, 
    x = "valor_mercado", 
    y = "calificacion_media",
    color = "posicion",
    color_discrete_map = {"FWD": "khaki", 
                        "MID": "palevioletred",
                        "DEF": "firebrick", 
                        "GK": "teal"},
    hover_data=["seleccion_nacional", "partidos_jugados", "minutos_jugados"],
    labels = {"valor_mercado": "Valor de mercado", "calificacion_media": "Calificación media"},
    title = "Valor de mercado vs Calificación media")

mostrar_figura(fig)
correlacion = datos["valor_mercado"].corr(datos["calificacion_media"]) # correlación entre valor mercado y calificación media
st.write("Correlación entre valor mercado y calificación media", correlacion)


st.subheader("5) Top 15 según una métrica")

metrica = "metrica_agregada" # métrica a elegir para filtrar
metricas = ["metrica_agregada", "goles_minuto", "goles_asistencias_minuto", "asistencias_minuto",
                "goles_concedidos_minuto", "tarjetas_amarillas_minuto", "tarjetas_rojas_minuto"] # total de métricas

c1, c2 = st.columns(2)
metrica = c1.selectbox("Métrica", metricas, key="m5") # métrica a elegir
min_min = c2.slider("Minutos mínimos jugados", 1, 540, 180, step=10, key="mm5") # min minutos 

jugadores_copia1 = jugadores.copy()
jugadores_copia1["ranking"] = jugadores_copia1["valor_mercado"].rank(ascending = False, method = "min").astype(int) # rankeamos los jugadores por el valor de mercado

rendimiento = jugadores_copia1[jugadores_copia1["minutos_jugados"] > 0].copy() # nos quedamos con los jugadores que han jugado 
minuto = rendimiento["minutos_jugados"]
rendimiento["goles_minuto"] = rendimiento["goles"] / minuto
rendimiento["goles_asistencias_minuto"] = (rendimiento["goles"] + rendimiento["asistencias"]) / minuto
rendimiento["asistencias_minuto"] = rendimiento["asistencias"] / minuto
rendimiento["goles_concedidos_minuto"] = rendimiento["goles_concedidos"] / minuto
rendimiento["tarjetas_amarillas_minuto"] = rendimiento["tarjetas_amarillas"] / minuto
rendimiento["tarjetas_rojas_minuto"] = rendimiento["tarjetas_rojas"] / minuto

rendimiento["metrica_agregada"] = (3 * rendimiento["goles_minuto"] 
                                        + 2 * rendimiento["asistencias_minuto"] 
                                        - rendimiento["tarjetas_amarillas_minuto"] 
                                        - 2 * rendimiento["tarjetas_rojas_minuto"]
                                        - rendimiento["goles_concedidos_minuto"]) # cálculo de las métricas 

datos5 = rendimiento[rendimiento["minutos_jugados"] >= min_min]
if metrica == "goles_concedidos_minuto": # los porterso son los que tienen goles concedidos
    datos = datos[datos["posicion"] == "GK"]

negativo = ["goles_concedidos_minuto", "tarjetas_amarillas_minuto", "tarjetas_rojas_minuto"]
ascendente = metrica in negativo # ordenamos con los valores que restan
top = datos5.sort_values([metrica, "minutos_jugados"], ascending=[ascendente, False]).head(15).copy() # ranking jugadores a partir de la métrica elegida y minutos jugados


top["jugador"] = top.index.astype(str) # jugador --> index
top50 = int((top["ranking"] <= 50).sum()) # top 50 
top["ranking"] = top["ranking"].astype(str) + "º"

st.title("Jugador por métrica agregada")
fig = px.bar(
    data_frame = top, 
    x = metrica, 
    y = "jugador",
    orientation = "h",
    text = "ranking",
    color = "calificacion_media",
    color_continuous_scale="Blues",
    hover_data=["minutos_jugados", "goles", "asistencias", "valor_mercado"],
    category_orders = {"jugador": top["jugador"].tolist()[::-1]})

fig.update_layout(width = 900, height = 500)
mostrar_figura(fig)

st.write(f"{top50} están entre los 50 jugadores más valiosos")



st.subheader("6) Minutos jugados, calificación media y valor de mercado")

c1, c2, c3 = st.columns(3)
sel6 = c1.multiselect("Selección (vacío = todas)", selecciones, key="s6") # selección a elegir de filtro
pos6 = c2.multiselect("Posición (vacío = todas)", posiciones, key="p6") # posición a elegir de filtro
min6 = c3.slider("Minutos mínimos", 1, 540, 90, step=10, key="mm6") # minutos min

jugadores_filtro = rendimiento[rendimiento["minutos_jugados"] >= min6].copy()
if sel6: # filtramos por selección
    jugadores_filtro = jugadores_filtro[jugadores_filtro["seleccion_nacional"].isin(sel6)]
if pos6: # filtramos por posición
    jugadores_filtro = jugadores_filtro[jugadores_filtro["posicion"].isin(pos6)]
jugadores_filtro["ha_marcado"] = (jugadores_filtro["goles"] >= 1).map({True: "Ha marcado", False: "No ha marcado"}) # indica si el jugador ha marcado o no


st.title("Relación entre Minutos Jugados, Calificación Media y Valor de Mercado")
fig = px.scatter(
    data_frame = jugadores_filtro,
    x = "minutos_jugados",
    y = "calificacion_media",
    size = "valor_mercado",
    color = "ha_marcado",
    hover_data = ["seleccion_nacional", "posicion", "goles", "asistencias", "valor_mercado"],
    color_discrete_map={
        "Ha marcado": "darkturquoise",
        "No ha marcado": "coral"},
    labels = {"minutos_jugados": "Minutos jugados", "valor_mercado": "Valor de Mercado", "calificacion_media": "Calificacion media"},
    title = "Relación entre Minutos Jugados, Calificación Media y Valor de Mercado"
)

fig.update_layout(
    width=900,
    height=600)

fig.add_hline(y=jugadores_filtro["calificacion_media"].mean(), line_dash="dot", annotation_text="Calificación media del grupo")
# ñade un alínea horizontal con la media

mostrar_figura(fig)



st.header("Análisis 3")
st.subheader("8) Índice de Intervención Arbitral por árbitro")

rondas_disponibles = ["Group Stage", "Round of 32", "Round of 16", "Quarter-finals", "Semi-finals", "Third-place match", "Final"] # rondas que hay
arbitros = partidos.copy()

c1, c2 = st.columns(2)
rondas8 = c1.multiselect("Ronda", rondas_disponibles, default=rondas_disponibles, key="r8") # seleccionamos una ronda
sel8 = c2.selectbox("Selección", ["Todas"] + selecciones, key="s8") # selección elegida


eventos_arbitro = eventos.copy()

puntuaciones = {
    "Yellow Card": 1,
    "Red Card": 3,
    "VAR Review": 1,
    "Goal": 0.2
} # puntuaciones de los eventos

puntos_arb = eventos_arbitro["tipo_evento"].map(puntuaciones).fillna(0).round(1) # ponemos las puntuaciones
indice_partidos = puntos_arb.groupby(eventos_arbitro["index_partido"]).sum() # agrupamos y sumamos los puntos de los árbitros por partido

arbitros = partidos.copy()
arbitros["indice_partidos"] = arbitros.index
arbitros["indice"] = arbitros["indice_partidos"].map(indice_partidos).fillna(0).round(1) # rellenamos con las puntuaciones o por cero si es nulo

filtrado = arbitros[arbitros["ronda"].isin(rondas8)] # filtramos por ronda
if sel8 != "Todas": # filtramos por selección
    filtrado = filtrado[(filtrado["seleccion_local"] == sel8) | (filtrado["seleccion_visitante"] == sel8)]

media = filtrado.groupby("arbitro_partido")["indice"].mean().sort_values() # calculamos la media agrupada del árbitro del partido y el índice ordenados


fig = px.scatter(
    data_frame = filtrado,
    x = "indice",
    y = "arbitro_partido",
    hover_data = ["ronda", "arbitro_partido"],
    color = "ronda",
    color_discrete_map={
        "Group Stage": "skyblue",
        "Round of 32": "palevioletred",
        "Round of 16": "khaki",
        "Quarter-finals": "firebrick",
        "Semi-finals": "darkseagreen",
        "Third-place match": "darkorchid",
        "Final": "teal"},
    labels = {"indice": "Índice de intervención arbitral", "arbitro_partido": "Árbitro del partido"},
    title = "Índice de intervención arbitral por árbitro")

fig.add_scatter(x = media.values, y = media.index, mode = "markers", name = "Media del árbitro", marker_color = "darkmagenta")
# añadimos al gráfico de dispersión la media de cada árbitro de todos los partidos que ha arbitrado 
fig.update_layout(width = 900, height = 400)

mostrar_figura(fig)
