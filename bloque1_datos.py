#Clara Ferré y Blanca García grupo 22

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import re
from sklearn.linear_model import LinearRegression

#APARTADO 1
eurocopa_fem_stats = pd.read_csv("2001eurocopa_fem_stats.csv", sep = ",")
match_lineups = pd.read_csv("2026match_lineups.csv", sep = ";")
match_register = pd.read_csv("2026match_register.csv", sep = ";")
nationalteams = pd.read_csv("2026nationalteams.csv", sep = ",")
player_stats = pd.read_csv("2026player_stats.csv", sep = ";")
squads_and_player = pd.read_csv("2026squads_and_players.csv", sep = ";")
index_referees = pd.read_csv("index_referees.csv", sep = ";")
matches_mundial202 = pd.read_csv("matches_mundial202.csv", sep = ",")
matches_mundial2026 = pd.read_csv("matches_mundial2026.csv", sep = ";")
tournament_stages = pd.read_csv("tournament_stages.csv", sep = ",")
worldcup_venues = pd.read_csv("worldcup_venues.csv", sep = ";")

ficheros = [match_lineups, match_register, nationalteams,
    player_stats, squads_and_player, index_referees, matches_mundial2026,
    tournament_stages, worldcup_venues]
for fichero in ficheros:
    print(fichero.shape)
    print(fichero.columns)
    print(fichero.dtypes)

#En player_stats los nombres con tildes vienen con la codificación rota (e.g. "Juli‡n AndrŽs" en vez de "Julián Andrés")
#Los nombres bien escritos están en squads_and_player, así que los cogemos de ahí usando el player_id
#Si en squads_and_player no está o está incompleto (algunos son solo "Mc"), reparamos la codificación del nombre original
def reparar(texto):
    if pd.isna(texto) or texto.isascii():
        return texto
    octetos = bytearray()
    for c in texto:
        try:
            octetos += c.encode("cp1252")
        except UnicodeEncodeError:
            octetos.append(ord(c))
    return octetos.decode("mac_roman")

nombres_buenos = squads_and_player.set_index("player_id")["player_name"]
nombres = []
for i in player_stats.index:
    nombre = nombres_buenos.get(player_stats.loc[i, "player_id"])
    if isinstance(nombre, str) and len(nombre.strip()) >= 4:
        nombres.append(nombre.strip())
    else:
        nombres.append(reparar(player_stats.loc[i, "player_name"]))
player_stats["player_name"] = nombres

#APARTADO 2 Y 3

partidos = pd.merge(matches_mundial2026[["match_id", "date", "home_score", "away_score", "result_type", "home_penalty_score", "away_penalty_score", "venue_id", "stage_id", "referee_id", "home_team_id", "away_team_id"]],
                    tournament_stages[["stage_name", "stage_id"]], on = "stage_id", how = "left")
partidos = pd.merge(partidos, worldcup_venues[["venue_id", "city", "country", "stadium_name"]], on = "venue_id", how = "left")
partidos = pd.merge(partidos, index_referees[["referee_id", "name"]], on = "referee_id", how = "left")
partidos = pd.merge(partidos, nationalteams[["team_id", "team_name"]], left_on = "home_team_id", right_on = "team_id", how = "left")
partidos = partidos.rename(columns = {"team_name": "seleccion_local"})
partidos = partidos.drop(columns = {"team_id"})
partidos = pd.merge(partidos, nationalteams[["team_id", "team_name"]], left_on = "away_team_id", right_on = "team_id", how = "left")

partidos = partidos.rename(columns = {"match_id": "index_partido", "date": "fecha_partido", "stage_name": "ronda", 
                                      "stadium_name": "estadio", "city": "ciudad_partido", "country": "pais_partido", 
                                      "team_name": "seleccion_visitante", "home_score": "marcador_local", "away_score": "marcador_visitante", "result_type": "prorroga",
                                      "home_penalty_score": "penalty_local", "away_penalty_score": "penalty_visitante", "name": "arbitro_partido"})
partidos = partidos[["index_partido", "fecha_partido", "ronda", "estadio", "ciudad_partido", "pais_partido", 
                    "seleccion_local", "seleccion_visitante", "marcador_local", "marcador_visitante", "prorroga", "penalty_local", "penalty_visitante", "arbitro_partido"]]
partidos = partidos.set_index("index_partido")


jugadores = pd.merge(player_stats, squads_and_player[["player_id", "club_team", "market_value_eur", "caps"]], on = "player_id", how = "left")
jugadores = pd.merge(jugadores, nationalteams[["team_id", "team_name"]], on = "team_id", how = "left")

jugadores = jugadores.rename(columns = {"player_name": "nombre_jugador", "team_name": "seleccion_nacional", "club_team": "club_jugador", 
                                      "caps": "partidos_seleccion", "position": "posicion", "market_value_eur": "valor_mercado", 
                                      "matches_played": "partidos_jugados", "minutes_played": "minutos_jugados", "goals": "goles",
                                      "assists": "asistencias", "shots": "tiros", "yellow_cards": "tarjetas_amarillas",
                                      "red_cards": "tarjetas_rojas", "saves": "paradas", "goals_conceded": "goles_concedidos", "average_rating": "calificacion_media"})

jugadores = jugadores[["nombre_jugador", "seleccion_nacional", "club_jugador", "partidos_seleccion", "posicion", "valor_mercado", 
                    "partidos_jugados", "minutos_jugados", "goles", "asistencias", "tiros", "tarjetas_amarillas", "tarjetas_rojas",
                    "paradas", "goles_concedidos", "calificacion_media"]]
jugadores = jugadores.set_index("nombre_jugador")


eventos = pd.merge(match_register, player_stats[["player_id", "player_name"]], on = "player_id", how = "left")
eventos = pd.merge(eventos, nationalteams[["team_id", "team_name"]], on = "team_id", how = "left")

eventos = eventos.rename(columns = {"event_id": "index_evento", "minute": "minuto_evento", "match_id": "index_partido", 
                                      "player_name": "nombre_jugador", "event_type": "tipo_evento", "team_name": "seleccion_evento"})

eventos = eventos[["index_evento", "minuto_evento", "index_partido", "nombre_jugador", "tipo_evento", "seleccion_evento"]]
eventos = eventos.set_index("index_evento")

#APARTADO 4

def resumen(df):
    resumen = pd.DataFrame({"dtype": df.dtypes,
    "nulos": df.isna().sum(),
    "pct_nulos": (df.isna().mean()) * 100,
    "n_unicos": df.nunique(dropna=False)}).sort_values("pct_nulos", ascending=False)
    return resumen

print(resumen(partidos))

partidos_copia1 = partidos.copy() #Trabajamos con una copia
print(partidos_copia1.duplicated().sum())
#Eliminamos los duplicados
partidos_copia1 = partidos_copia1.drop_duplicates()
#En penaltis los datos faltantes se pueden sustituir por cero
partidos_copia1["penalty_local"] = partidos_copia1["penalty_local"].fillna(0)
partidos_copia1["penalty_visitante"] = partidos_copia1["penalty_visitante"].fillna(0)

print(resumen(partidos_copia1))

columnas = ["ronda", "pais_partido", "ciudad_partido", "marcador_local", "marcador_visitante", "prorroga", "penalty_local", "penalty_visitante"]
for columna in columnas:
    print(partidos_copia1[columna].value_counts())
    print()

#Ponemos la columna de prorroga como una variable booleana (True si hubo prorroga o penaltis, False si no)
prorroga = {"Regular": False, "AET": True, "Penalties": True}
partidos_copia1["prorroga"] = partidos_copia1["prorroga"].map(prorroga)
print(partidos_copia1["prorroga"].dtype)

#Errores en pais_partido, y los penaltis estan multiplicados por 10
partidos_copia1["pais_partido"] = partidos_copia1["pais_partido"].replace("usa", "USA")
partidos_copia1["penalty_local"] = partidos_copia1["penalty_local"] / 10
partidos_copia1["penalty_visitante"] = partidos_copia1["penalty_visitante"] / 10

print(jugadores.duplicated().sum())
jugadores_copia1 = jugadores.copy()
jugadores_copia1 = jugadores_copia1.drop_duplicates()
resumen(jugadores_copia1)

#En valor_mercado y calificacion_media hay ceros que en realidad son datos que faltan
#(una calificación de 0 no existe y todos esos jugadores han jugado; un valor de mercado de 0 tampoco es real)
print((jugadores_copia1["calificacion_media"] == 0).sum(), (jugadores_copia1["valor_mercado"] == 0).sum())
#Los ponemos como nan para que se imputen igual que el resto de faltantes (y no empeoren la media ni la regresión)
jugadores_copia1["calificacion_media"] = jugadores_copia1["calificacion_media"].replace(0, np.nan)
jugadores_copia1["valor_mercado"] = jugadores_copia1["valor_mercado"].replace(0, np.nan)

#En goles concedidos, paradas, tiros, goles, asistencias y tarjetas los datos faltantes se pueden sustituir por cero
jugadores_copia1["goles_concedidos"] = jugadores_copia1["goles_concedidos"].fillna(0)
jugadores_copia1["paradas"] = jugadores_copia1["paradas"].fillna(0)
jugadores_copia1["tiros"] = jugadores_copia1["tiros"].fillna(0)
jugadores_copia1["goles"] = jugadores_copia1["goles"].fillna(0)
jugadores_copia1["asistencias"] = jugadores_copia1["asistencias"].fillna(0)
jugadores_copia1["tarjetas_amarillas"] = jugadores_copia1["tarjetas_amarillas"].fillna(0)
jugadores_copia1["tarjetas_rojas"] = jugadores_copia1["tarjetas_rojas"].fillna(0)

print(eventos.duplicated().sum())
eventos_copia1 = eventos.copy()
eventos_copia1 = eventos_copia1.drop_duplicates()
print(resumen(eventos_copia1))


print(eventos_copia1["tipo_evento"].value_counts())
print(eventos_copia1["seleccion_evento"].value_counts())
#Hay inconsistencias en tipo evento y en seleccion evento hay equipos que no son nacionales, son errores
eventos_copia1["tipo_evento"] = eventos_copia1["tipo_evento"].replace("Review VAR", "VAR Review")
def seleccion_erronea(seleccion):
    if seleccion in ["Bayern Munich", "Real Madrid", "Manchester City", "Catalonia", "Zanzibar", "Greenland", "Tibet"]:
        return True
    return False
eventos_copia1 = eventos_copia1.drop(eventos_copia1[eventos_copia1["seleccion_evento"].apply(seleccion_erronea)].index)

eventos_copia1 = eventos_copia1.reset_index()
print(eventos_copia1.describe())

#Hay valores negativos en index_evento
print(eventos_copia1.loc[eventos_copia1["index_evento"] < 0, "index_evento"].count())
#No son un error de numeración: son copias de eventos reales (mismo partido, jugador y tipo de evento) con el índice cambiado
#Como drop_duplicates no las detecta (el minuto de la copia está estropeado), las eliminamos y no renumeramos el resto
eventos_copia1 = eventos_copia1[eventos_copia1["index_evento"] > 0]
eventos_copia1 = eventos_copia1.set_index("index_evento")

#APARTADO 5

#Hay valores anómalos en minuto evento
#Podemos representar un grafico con los minutos para ver cuantos anomalos hay, se ve bien con el box plot y el IQR
plt.boxplot(eventos_copia1["minuto_evento"].dropna(), vert = False)
plt.show()

#Hay 6 valores anomalos, 1 negativo y 5 positivos y muy grandes

q1 = eventos_copia1["minuto_evento"].quantile(0.25)
q3 = eventos_copia1["minuto_evento"].quantile(0.75)
iqr = q3 - q1
limite_inferior = q1 - 1.5 * iqr
limite_superior = q3 + 1.5 * iqr

#El IQR no detecta los negativos pequeños (-10, -5, -2, -1) porque el límite inferior es negativo,
#pero un minuto nunca puede ser negativo, así que también los marcamos como anómalos
#Podemos ponerlos como nan para luego imputarlos con los demás que faltan
eventos_copia1.loc[(eventos_copia1["minuto_evento"] < limite_inferior) | (eventos_copia1["minuto_evento"] > limite_superior) | (eventos_copia1["minuto_evento"] < 0), "minuto_evento"] = np.nan

#APARTADO 6

print(partidos_copia1["fecha_partido"].value_counts())

#Reemplazamos lo que contenga jun por 06 y jul por 07
partidos_copia1["fecha_partido"] = partidos_copia1["fecha_partido"].astype(str).str.lower()
partidos_copia1["fecha_partido"] = partidos_copia1["fecha_partido"].replace(r"\b\w*jun\w*\b", "06", regex = True)
partidos_copia1["fecha_partido"] = partidos_copia1["fecha_partido"].replace(r"\b\w*jul\w*\b", "07", regex = True)

#Ahora podemos quitar el 2026 y el t19:00:00z limpiar las fechas

partidos_copia1["fecha_partido"] = partidos_copia1["fecha_partido"].replace(r"t.*z", "", regex = True)
partidos_copia1["fecha_partido"] = partidos_copia1["fecha_partido"].str.replace("2026", "")



def fechas(fecha):
    pattern_fecha = re.search(r"(\d{1,2}).*?(\d{2})", fecha).groups()
    if pattern_fecha[0] in ("06", "07") and pattern_fecha[1] not in ("06", "07"):
        return f"{pattern_fecha[1]}/{pattern_fecha[0]}/2026"
    #Si los dos números son 07 es el 7 de julio (antes lo convertíamos en 6 de julio)
    elif pattern_fecha[0] in ("07", "7") and pattern_fecha[1] in ("07", "7"):
        return "07/07/2026"
    elif pattern_fecha[0] in ("06", "07", "7") and pattern_fecha[1] in ("06", "07", "7"):
        return "06/07/2026"
    else:
        #zfill(2) añade un 0 delante si el día tiene una cifra (03/07 y no 3/07)
        return f"{pattern_fecha[0].zfill(2)}/{pattern_fecha[1]}/2026"

partidos_copia1["fecha_partido"] = partidos_copia1["fecha_partido"].apply(fechas)
print(partidos_copia1)

#APARTADO 7

#Valor mercado
jugadores_imputed_valor_mercado = jugadores_copia1.copy()
jugadores_imputed_valor_mercado["valor_mercado"] = jugadores_imputed_valor_mercado["valor_mercado"].fillna(jugadores_copia1.groupby("seleccion_nacional")["valor_mercado"].transform("mean"))
#Comprobamos que no quedan nulos
nulos = jugadores_imputed_valor_mercado["valor_mercado"].isna().sum()
print(nulos)

#Calificacion media
#Distinguimos entre los que son porteros y los que no
#Primero imputamos los porteros
jugadores_imputed_porteros = jugadores_imputed_valor_mercado.copy()
columnas = ["paradas", "goles_concedidos"]

train = jugadores_imputed_porteros.loc[jugadores_imputed_porteros["posicion"] == "GK"]
train = train.dropna(subset=["calificacion_media"])
mask = (jugadores_imputed_porteros["posicion"] == "GK") & (jugadores_imputed_porteros["calificacion_media"].isna())

model = LinearRegression().fit(train[columnas], train["calificacion_media"])
jugadores_imputed_porteros.loc[mask, "calificacion_media"] = model.predict(jugadores_imputed_porteros.loc[mask, columnas])

#Ahora el resto
jugadores_imputed_total = jugadores_imputed_porteros.copy()
columnas = ["goles", "asistencias", "tarjetas_amarillas", "tarjetas_rojas"]

train = jugadores_imputed_total.loc[jugadores_imputed_total["posicion"] != "GK"]
train = train.dropna(subset=["calificacion_media"])
mask = (jugadores_imputed_total["posicion"] != "GK") & (jugadores_imputed_total["calificacion_media"].isna())

model = LinearRegression().fit(train[columnas], train["calificacion_media"])
jugadores_imputed_total.loc[mask, "calificacion_media"] = model.predict(jugadores_imputed_total.loc[mask, columnas])

#Comprobamos que no quedan nulos
nulos = jugadores_imputed_total["calificacion_media"].isna().sum()
print(nulos)

eventos_imputed = eventos_copia1.copy()

def interpolacion(minutos):
    return minutos.interpolate(method = "linear")
eventos_imputed["minuto_evento"] = eventos_imputed.groupby("index_partido")["minuto_evento"].transform(interpolacion)
eventos_imputed["minuto_evento"] = eventos_imputed["minuto_evento"].bfill()

print(partidos_copia1)
print(jugadores_imputed_total)
print(eventos_imputed)

#Comprobaciones finales: sin duplicados en eventos, minutos entre 0 y 130 y sin ceros en calificación ni valor de mercado
print(eventos_imputed.duplicated().sum())
print(eventos_imputed["minuto_evento"].min(), eventos_imputed["minuto_evento"].max())
print((jugadores_imputed_total["calificacion_media"] <= 0).sum(), (jugadores_imputed_total["valor_mercado"] <= 0).sum())

#APARTADO 8

partidos_copia1.to_excel("partidosWC26.xlsx", index = True, index_label = "index_partido")
eventos_imputed.to_excel("eventosWC26.xlsx", index = True, index_label = "index_evento")
jugadores_imputed_total.to_excel("jugadoresWC2026.xlsx", index = True, index_label = "nombre_jugador")