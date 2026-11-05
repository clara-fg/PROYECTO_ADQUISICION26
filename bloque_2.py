import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Bloque 2", layout="wide")

# Carga de datos
eventos = pd.read_excel("eventosWC26.xlsx")
partidos = pd.read_excel("partidosWC26.xlsx")
# Quitamos los espacios que sobran en el nombre de la ronda
partidos["ronda"] = partidos["ronda"].str.strip()

# Colores fijos para cada tipo de evento
colores_eventos = {"Goal": "green",
                   "Assist": "lightgreen",
                   "Yellow Card": "gold",
                   "Red Card": "red",
                   "VAR Review": "grey",
                   "Penalty Shootout Goal": "darkcyan",
                   "Penalty Shootout Miss": "darkorange"}


st.header("Análisis 1")
st.subheader("1) Eventos de un partido")

# Partido a elegir
partido_sel = st.selectbox("Elige un partido", eventos["index_partido"].unique().tolist(), key="p1")

partido = eventos.loc[eventos["index_partido"] == partido_sel].copy()
partido["n_eventos"] = 1 # cada evento cuenta como una barra de altura 1
# Ordenamos los eventos por minuto
partido = partido.sort_values("minuto_evento")

grafico = px.bar(
    partido,
    x="minuto_evento",
    y="n_eventos",
    color="tipo_evento",
    barmode="group",
    color_discrete_map=colores_eventos,
    hover_name="nombre_jugador",
    hover_data={"minuto_evento": True,
                "tipo_evento": True,
                "seleccion_evento": True,
                "n_eventos": False},
    labels={"minuto_evento": "Minuto",
            "n_eventos": "Nº de eventos",
            "tipo_evento": "Tipo de evento",
            "seleccion_evento": "Selección"},
    title=f"Eventos del partido {partido_sel}",
)
st.plotly_chart(grafico, use_container_width=True)


st.subheader("2) Densidad de eventos a lo largo del partido")

# Añadimos la ronda a cada evento
df = eventos.merge(partidos[["index_partido", "ronda"]], on="index_partido", how="inner")

tipos = df["tipo_evento"].unique().tolist()
rondas = df["ronda"].unique().tolist()

c1, c2 = st.columns(2)
# Filtros
tipos_sel = c1.multiselect("Tipo de evento", tipos, default=tipos, key="t2")
rondas_sel = c2.multiselect("Ronda", rondas, default=rondas, key="r2")

df = df[df["tipo_evento"].isin(tipos_sel) & df["ronda"].isin(rondas_sel)]

# Misma etiqueta para todos los eventos, para que salga una sola franja
df["eventos"] = "Eventos"
grafico2 = px.density_heatmap(
    df,
    x="minuto_evento",
    y="eventos",
    nbinsx=120,
    color_continuous_scale="YlOrRd",
    labels={"minuto_evento": "Minuto", "eventos": ""},
    title="Densidad de eventos por minuto de partido")
st.plotly_chart(grafico2, use_container_width=True)

# ¿En qué intervalo se producen más goles? ¿Son las segundas partes más "entretenidas" que las primeras? ¿Y las prórrogas?
# Viendo el gráfico, se producen más goles en el minuto 45 y el minuto 90, es decir, al final de cada
# parte del partido. Las segundas partes sí son más entretenidas, ya que se producen muchos más eventos
# en ese intervalo de tiempo. La franja de la prórroga es más clara, lo que podría significar que se producen
# menos eventos, pero hay que tener en cuenta que no en todos los partidos se llega a la prórroga.


st.subheader("3) Eventos de una selección a favor y en contra")

selecciones = sorted(eventos["seleccion_evento"].unique().tolist())
# Seleccion a elegir
seleccion_sel = st.selectbox("Elige una selección", selecciones, key="s3")

partidos_sel = partidos.loc[(partidos["seleccion_local"] == seleccion_sel) | (partidos["seleccion_visitante"] == seleccion_sel), "index_partido"]
eventos_sel = eventos.loc[eventos["index_partido"].isin(partidos_sel)].copy()

# Eventos que perjudican a quien los recibe
negativos = ["Yellow Card", "Red Card", "Penalty Shootout Miss"]

# Condiciones: el evento es de la selección elegida, y el evento es negativo
propio = eventos_sel["seleccion_evento"] == seleccion_sel
malo = eventos_sel["tipo_evento"].isin(negativos)

# Los ponemos todos a favor y luego filtramos
eventos_sel["lado"] = "A favor" 
eventos_sel.loc[propio & malo, "lado"] = "En contra"
eventos_sel.loc[~propio & ~malo, "lado"] = "En contra"

grafico3 = px.sunburst(
    eventos_sel,
    path=["lado", "tipo_evento"],
    color="lado",
    color_discrete_map={"A favor": "seagreen", "En contra": "indianred"},
    title=f"Eventos de {seleccion_sel} en el Mundial")
st.plotly_chart(grafico3, use_container_width=True)



jugadores = pd.read_excel("jugadoresWC26.xlsx")
eventos = pd.read_excel("eventosWC26.xlsx")


def mostrar_figura(fig):
    st.plotly_chart(fig) # función para mostrar la figura directamente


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
    color_discrete_map = {"Delantero": "khaki", 
                        "Centrocampista": "palevioletred",
                        "Defensa": "firebrick", 
                        "Portero": "teal"},
    hover_name = "nombre_jugador",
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
    datos5 = datos5[datos5["posicion"] == "Portero"]

negativo = ["goles_concedidos_minuto", "tarjetas_amarillas_minuto", "tarjetas_rojas_minuto"]
ascendente = metrica in negativo # ordenamos con los valores que restan
top = datos5.sort_values([metrica, "minutos_jugados"], ascending=[ascendente, False]).head(15).copy() # ranking jugadores a partir de la métrica elegida y minutos jugados


top["jugador"] = top["nombre_jugador"]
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
    hover_name = "nombre_jugador",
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

st.subheader("7) Tarjetas por partido según la ronda")

tarjetas = eventos[eventos["tipo_evento"].isin(["Yellow Card", "Red Card"])] # nos quedamos solo con las tarjetas

numero_tarjetas = tarjetas.groupby("index_partido")["tipo_evento"].count() # contamos las tarjetas de cada partido
numero_tarjetas = numero_tarjetas.reset_index()
numero_tarjetas = numero_tarjetas.rename(columns={"tipo_evento": "n_tarjetas"})

por_partido = partidos.merge(numero_tarjetas, on="index_partido", how="left") # añadimos el número de tarjetas a cada partido
por_partido["n_tarjetas"] = por_partido["n_tarjetas"].fillna(0) # los partidos sin tarjetas quedan con 0

orden = ["Group Stage", "Round of 32", "Round of 16", "Quarter-finals",
         "Semi-finals", "Third-place match", "Final"] # orden de las rondas en el torneo

grafico4 = px.box(
    por_partido,
    x="ronda",
    y="n_tarjetas",
    points="all",
    hover_data=["index_partido", "seleccion_local", "seleccion_visitante"],
    category_orders={"ronda": orden},
    labels={"ronda": "Ronda", "n_tarjetas": "Nº de tarjetas",
            "index_partido": "Partido", "seleccion_local": "Local", "seleccion_visitante": "Visitante"},
    title="Tarjetas por partido según la ronda")
st.plotly_chart(grafico4, use_container_width=True)

# ¿Se puede observar algún cambio en el criterio arbitral al avanzar la competición?
# No se observa un cambio claro en el criterio arbitral, la mediana se mantiene en 
# 2 tarjetas por partido aproximadamente, y las últimas rondas 
# tienen muy pocos partidos y no se pueden sacar conclusiones.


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
arbitros["indice_partidos"] = arbitros["index_partido"]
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
