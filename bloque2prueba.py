import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Bloque 2", layout="wide")

eventos = pd.read_excel("eventosWC26.xlsx")
partidos = pd.read_excel("partidosWC26.xlsx")
partidos["ronda"] = partidos["ronda"].str.strip()

# Grafico de barras
st.title("Análisis 1 · Ventanas de partidos")

partido_sel = st.selectbox("Elige un partido", eventos["index_partido"].unique().tolist())

partido = eventos.loc[eventos["index_partido"] == partido_sel].copy()
partido["n_eventos"] = 1
partido = partido.sort_values("minuto_evento")

grafico = px.bar(
    partido,
    x="minuto_evento",
    y="n_eventos",
    color="tipo_evento",
    barmode="group",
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

# Mapa de calor
df = eventos.merge(partidos[["index_partido", "ronda"]], on="index_partido")

tipos = df["tipo_evento"].unique().tolist()
rondas = df["ronda"].unique().tolist()
tipos_sel = st.multiselect("Tipo de evento", tipos, default=tipos)
rondas_sel = st.multiselect("Ronda", rondas, default=rondas)

df = df[df["tipo_evento"].isin(tipos_sel) & df["ronda"].isin(rondas_sel)]

df["eventos"] = "Eventos"
grafico2 = px.density_heatmap(df, x="minuto_evento", y="eventos", nbinsx=120, color_continuous_scale="YlOrRd")
st.plotly_chart(grafico2, use_container_width=True)

# Viendo el gráfico, se producen más goles en el minuto 45 y el minuto 90, es decir, al final de cada
# parte del partido. Las segundas partes sí son más entretenidas, ya que se producen muchos más eventos
# en ese intervalo de tiempo. La franja de la prórroga es más clara, lo que podría significar que se producen
# menos eventos, pero hay que tener en cuenta que no en todos los partidos se llega a la prórroga.

# Grafico circular

selecciones = sorted(eventos["seleccion_evento"].unique().tolist())
seleccion_sel = st.selectbox("Elige una selección", selecciones)

partidos_sel = partidos.loc[(partidos["seleccion_local"] == seleccion_sel) | (partidos["seleccion_visitante"] == seleccion_sel), "index_partido"]
eventos_sel = eventos.loc[eventos["index_partido"].isin(partidos_sel)].copy()

negativos = ["Yellow Card", "Red Card", "Penalty Shootout Miss"]
propio = eventos_sel["seleccion_evento"] == seleccion_sel
malo = eventos_sel["tipo_evento"].isin(negativos)
eventos_sel["lado"] = "A favor"
eventos_sel.loc[propio & malo, "lado"] = "En contra"
eventos_sel.loc[~propio & ~malo, "lado"] = "En contra"

grafico3 = px.sunburst(eventos_sel, path=["lado", "tipo_evento"],
                       title=f"Eventos de {seleccion_sel} en el Mundial")
st.plotly_chart(grafico3, use_container_width=True)

# Box plot
st.title("Análisis 3 · Impacto arbitral")

tarjetas = eventos[eventos["tipo_evento"].isin(["Yellow Card", "Red Card"])]

numero_tarjetas = tarjetas.groupby("index_partido")["tipo_evento"].count()
numero_tarjetas = numero_tarjetas.reset_index()
numero_tarjetas = numero_tarjetas.rename(columns={"tipo_evento": "n_tarjetas"})

por_partido = partidos.merge(numero_tarjetas, on="index_partido", how="left")
por_partido["n_tarjetas"] = por_partido["n_tarjetas"].fillna(0)

orden = ["Group Stage", "Round of 32", "Round of 16", "Quarter-finals",
         "Semi-finals", "Third-place match", "Final"]

grafico4 = px.box(por_partido, x="ronda", y="n_tarjetas",
                  points="all",
                  hover_data=["seleccion_local", "seleccion_visitante"],
                  category_orders={"ronda": orden})
st.plotly_chart(grafico4, use_container_width=True)

# No se observa un cambio claro en el criterio arbitral, la mediana se mantiene en 
# 2 tarjetas por partido aproximadamente, y las últimas rondas 
# tienen muy pocos partidos y no se pueden sacar conclusiones.