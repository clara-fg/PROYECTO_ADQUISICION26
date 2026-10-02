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


partidos_dict = {"index_partido": eurocopa_fem_stats["id_match"], "fecha_partido": eurocopa_fem_stats["date"], 
                "ronda": eurocopa_fem_stats["round"], "estadio": eurocopa_fem_stats["stadium_name"], "ciudad_partido": worldcup_venues["city"],
                "pais_partido": worldcup_venues["country"], "seleccion_local": eurocopa_fem_stats["home_team"], "seleccion_visitante": eurocopa_fem_stats["away_team"],
                "marcador_local": eurocopa_fem_stats["home_score"], "marcador_visitante": eurocopa_fem_stats["away_score"], "penalty_local": eurocopa_fem_stats["home_penalty"],
                "penalty_visitante": eurocopa_fem_stats["away_penalty"], "arbitro_partido": index_referees["name"]}

jugadores_dict = {"nombre_jugador": player_stats["player_name"], "seleccion_nacional": nationalteams["team_name"], "club_jugador": squads_and_player["club_team"], 
                "partidos_seleccion": eurocopa_fem_stats["round"], "posicion": eurocopa_fem_stats["stadium_name"], "valor_mercado": worldcup_venues["city"],
                "partidos_jugados": worldcup_venues["country"], "minutos_jugados": eurocopa_fem_stats["home_team"], "goles": eurocopa_fem_stats["away_team"],
                "asistencias": eurocopa_fem_stats["home_score"], "tiros": eurocopa_fem_stats["away_score"], "tarjetas_amarillas": eurocopa_fem_stats["home_penalty"],
                "tarjetas_rojas": eurocopa_fem_stats["away_penalty"], "paradas": index_referees["name"], "goles_concedidos": player_stats["goals_conceded"], "calificacion_media": index_referees["name"]}

eventos_dict = {}





partidos = pd.DataFrame({
    "index_partido": matches_mundial2026["match_id"],
    "fecha_partido": matches_mundial2026["date"],
    "ronda": tournament_stages["stage_name"],
    "estadio": worldcup_venues["stadium_name"],
    "ciudad_partido": worldcup_venues["city"],
    "pais_partido": worldcup_venues["country"],
    "seleccion_local": matches_mundial2026["home_team_id"],
    "seleccion_visitante": matches_mundial2026["away_team_id"],
    "marcador_local": matches_mundial2026["home_score"],
    "marcador_visitante": matches_mundial2026["away_score"],
    "prorroga": matches_mundial2026["extra_time"],
    "penalty_local": matches_mundial2026["home_penalty_score"],
    "penalty_visitante": matches_mundial2026["away_penalty_score"],
    "arbitro_partido": index_referees["name"]
}).set_index("index_partido")


jugadores = pd.DataFrame({
    "nombre_jugador": player_stats["player_name"],
    "seleccion_nacional": squads_and_player["club_team"],
    "club_jugador": squads_and_player["club_team"],
    "partidos_seleccion": player_stats["matches_played"],
    "posicion": player_stats["position"],
    "valor_mercado": squads_and_player["market_value_eur"],
    "partidos_jugados": player_stats["matches_played"],
    "minutos_jugados": player_stats["minutes_played"],
    "goles": player_stats["goals"],
    "asistencias": player_stats["assists"],
    "tiros": player_stats["shots"],
    "tarjetas_amarillas": player_stats["yellow_cards"],
    "tarjetas_rojas": player_stats["red_cards"],
    "paradas": player_stats["saves"],
    "goles_concedidos": player_stats["goals_conceded"],
    "calificacion_media": player_stats["average_rating"]
}).set_index("nombre_jugador")


eventos = pd.DataFrame({
    "index_evento": match_register["event_id"],
    "minuto_evento": match_register["minute"],
    "index_partido": match_register["match_id"],
    "nombre_jugador": match_register["player_id"],
    "tipo_evento": match_register["event_type"],
    "seleccion_evento": match_register["team_id"]
}).set_index("index_evento")


pd.display(partidos)
pd.display(jugadores)
pd.display(eventos)
