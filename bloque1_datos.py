import pandas as pd
import numpy as np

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

ficheros = [eurocopa_fem_stats, match_lineups, match_register, nationalteams,
    player_stats, squads_and_player, index_referees, matches_mundial202, matches_mundial2026,
    tournament_stages, worldcup_venues]
for fichero in ficheros:
    print(fichero.columns)

partidos = matches_mundial2026.merge(tournament_stages, on="stage_id", how="left")
partidos = partidos.merge(worldcup_venues, on="venue_id", how="left")
partidos = partidos.merge(nationalteams, left_on="home_team_id", right_on="team_id", how="left")
partidos = partidos.merge(nationalteams, left_on="away_team_id", right_on="team_id", how="left")
partidos = partidos.merge(index_referees, on="referee_id", how="left")


partidos = partidos.rename(columns={
    "match_id": "index_partido",
    "date": "fecha_partido",
    "stage_name": "ronda",
    "stadium_name": "estadio",
    "city": "ciudad_partido",
    "country_x": "pais_partido",
    "team_name_x": "seleccion_local",
    "team_name_y": "seleccion_visitante",
    "home_score": "marcador_local",
    "away_score": "marcador_visitante",
    "home_penalty_score": "penalty_local",
    "away_penalty_score": "penalty_visitante",
    "name": "arbitro_partido"
})

columnas_partidos = ["index_partido",
    "fecha_partido", "ronda", "estadio", "ciudad_partido", "pais_partido",
    "seleccion_local", "seleccion_visitante", "marcador_local", "marcador_visitante",
    "penalty_local", "penalty_visitante", "arbitro_partido"]

partidos = partidos[columnas_partidos].set_index("index_partido")


jugadores = squads_and_player.merge(
    player_stats, on="player_id", how="left")

jugadores = jugadores.merge(nationalteams, left_on="team_id_x", right_on="team_id", how="left")

print(jugadores.columns)
jugadores = jugadores.rename(
    columns={
        "player_name_x": "nombre_jugador",
        "team_name": "seleccion_nacional",
        "club_team": "club_jugador",
        "caps": "partidos_seleccion",
        "position_x": "posicion",
        "market_value_eur": "valor_mercado",
        "matches_played": "partidos_jugados",
        "minutes_played": "minutos_jugados",
        "goals": "goles",
        "assists": "asistencias",
        "shots": "tiros",
        "yellow_cards": "tarjetas_amarillas",
        "red_cards": "tarjetas_rojas",
        "saves": "paradas",
        "goals_conceded": "goles_concedidos",
        "average_rating": "calificacion_media",
    }
)

columnas_jugadores = [
    "nombre_jugador",
    "seleccion_nacional",
    "club_jugador",
    "partidos_seleccion",
    "posicion",
    "valor_mercado",
    "partidos_jugados",
    "minutos_jugados",
    "goles",
    "asistencias",
    "tiros",
    "tarjetas_amarillas",
    "tarjetas_rojas",
    "paradas",
    "goles_concedidos",
    "calificacion_media",
]

jugadores = jugadores[columnas_jugadores].set_index("nombre_jugador")

eventos = match_register.merge(nationalteams, on="team_id", how="left")
eventos = eventos.merge(squads_and_player, on="player_id", how="left")

eventos = eventos.rename(
    columns={
        "event_id": "index_evento",
        "minute": "minuto_evento",
        "match_id": "index_partido",
        "player_name": "nombre_jugador",
        "event_type": "tipo_evento",
        "team_name": "seleccion_evento",
    }
)

cols_eventos = [
    "index_evento",
    "minuto_evento",
    "index_partido",
    "nombre_jugador",
    "tipo_evento",
    "seleccion_evento",
]
eventos = (eventos[cols_eventos].set_index("index_evento").sort_index())


partidos.drop_duplicates()
 
resumen_partidos = pd.DataFrame({"dtype": partidos.dtypes,
"nulos": partidos.isna().sum(),
"pct_nulos": partidos.isna().mean().mul(100),
"n_unicos": partidos.nunique(dropna=False) }).sort_values("pct_nulos", ascending=False)
 
partidos["penalty_local"].fillna(0)
partidos["penalty_visitante"].fillna(0)
 
 
jugadores.drop_duplicates()
 
resumen_jugadores = pd.DataFrame({"dtype": jugadores.dtypes,
"nulos": jugadores.isna().sum(),
"pct_nulos": jugadores.isna().mean().mul(100),
"n_unicos": jugadores.nunique(dropna=False) }).sort_values("pct_nulos", ascending=False)
 
 
eventos.drop_duplicates()
 
resumen_eventos = pd.DataFrame({"dtype": eventos.dtypes,
"nulos": eventos.isna().sum(),
"pct_nulos": eventos.isna().mean().mul(100),
"n_unicos": eventos.nunique(dropna=False) }).sort_values("pct_nulos", ascending=False)