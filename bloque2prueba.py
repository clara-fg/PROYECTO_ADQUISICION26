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
