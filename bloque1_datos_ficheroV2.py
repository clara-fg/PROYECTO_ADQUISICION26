import pandas as pd
import numpy as np
import re
from sklearn.linear_model import LinearRegression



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
#for fichero in ficheros:
#    print(fichero.columns)


# PARTIDOS

partidos = (
    matches_mundial2026
    .merge(
        tournament_stages[["stage_id", "stage_name"]],
        on="stage_id",
        how="left"
    )
    .merge(
        worldcup_venues[
            ["venue_id", "stadium_name", "city", "country"]
        ].rename(columns={
            "stadium_name": "estadio",
            "city": "ciudad_partido",
            "country": "pais_partido"
        }),
        on="venue_id",
        how="left"
    )
    .merge(
        nationalteams[["team_id", "team_name"]].rename(columns={
            "team_name": "seleccion_local"
        }),
        left_on="home_team_id",
        right_on="team_id",
        how="left"
    )
    .merge(
        nationalteams[["team_id", "team_name"]].rename(columns={
            "team_name": "seleccion_visitante"
        }),
        left_on="away_team_id",
        right_on="team_id",
        how="left"
    )
    .merge(
        index_referees.rename(columns={
            "name": "arbitro_partido"
        }),
        on="referee_id",
        how="left"
    )
)



partidos = partidos.rename(columns={
    "match_id": "index_partido",
    "date": "fecha_partido",
    "stage_name": "ronda",
    "home_score": "marcador_local",
    "away_score": "marcador_visitante",
    "home_penalty_score": "penalty_local",
    "away_penalty_score": "penalty_visitante"
})


columnas_partidos = [
    "index_partido",
    "fecha_partido",
    "ronda",
    "estadio",
    "ciudad_partido",
    "pais_partido",
    "seleccion_local",
    "seleccion_visitante",
    "marcador_local",
    "marcador_visitante",
    "penalty_local",
    "penalty_visitante",
    "arbitro_partido"
]

partidos = partidos[columnas_partidos].set_index("index_partido")


# JUGADORES

jugadores = (
    squads_and_player
    .merge(
        player_stats,
        on="player_id",
        how="left",
        suffixes=("", "_stats")
    )
)


# EVENTOS

eventos = (
    match_register
    .merge(nationalteams.rename(columns={"team_name": "seleccion_evento"}), on="team_id", how="left")
    .merge(squads_and_player[["player_id", "player_name"]], on="player_id", how="left")
)

eventos = eventos.rename(columns={
    "event_id": "index_evento",
    "minute": "minuto_evento",
    "match_id": "index_partido",
    "player_name": "nombre_jugador",
    "event_type": "tipo_evento"
})

cols_eventos = [
    "index_evento", "minuto_evento", "index_partido",
    "nombre_jugador", "tipo_evento", "seleccion_evento"
]

eventos = eventos[cols_eventos].set_index("index_evento").sort_index()



# LIMPIEZA DE DATOS

partidos = partidos.drop_duplicates()
jugadores = jugadores.drop_duplicates()
eventos = eventos.drop_duplicates()


partidos["penalty_local"] = partidos["penalty_local"].fillna(0)
partidos["penalty_visitante"] = partidos["penalty_visitante"].fillna(0)


resumen_partidos = pd.DataFrame({
    "dtype": partidos.dtypes,
    "nulos": partidos.isna().sum(),
    "pct_nulos": partidos.isna().mean().mul(100),
    "n_unicos": partidos.nunique(dropna=False)
}).sort_values("pct_nulos", ascending=False)


resumen_jugadores = pd.DataFrame({
    "dtype": jugadores.dtypes,
    "nulos": jugadores.isna().sum(),
    "pct_nulos": jugadores.isna().mean().mul(100),
    "n_unicos": jugadores.nunique(dropna=False)
}).sort_values("pct_nulos", ascending=False)


resumen_eventos = pd.DataFrame({
    "dtype": eventos.dtypes,
    "nulos": eventos.isna().sum(),
    "pct_nulos": eventos.isna().mean().mul(100),
    "n_unicos": eventos.nunique(dropna=False)
}).sort_values("pct_nulos", ascending=False)



# APARTADO 5.
eventos = eventos.drop(index = -45)

partidos["fecha_partido"] = partidos["fecha_partido"].astype(str).str.replace("+", ":")

jugadores = jugadores.drop(columns = ["Unnamed: 18", "shots_on_target"])
jugadores["goals"] = pd.to_numeric(jugadores["goals"].fillna(0))
jugadores["assists"] = pd.to_numeric(jugadores["assists"].fillna(0))
jugadores["shots"] = pd.to_numeric(jugadores["shots"].fillna(0))
jugadores["goals_conceded"] = pd.to_numeric(jugadores["goals_conceded"], errors = "coerce").fillna(0).astype(int)
jugadores["red_cards"] = pd.to_numeric(jugadores["red_cards"].fillna(0))
jugadores["yellow_cards"] = pd.to_numeric(jugadores["yellow_cards"].fillna(0))
jugadores["clean_sheets"] = pd.to_numeric(jugadores["clean_sheets"], errors = "coerce").fillna(0).astype(int)
jugadores["saves"] = pd.to_numeric(jugadores["saves"], errors = "coerce").fillna(0).astype(int)


# APARTADO 6.
def ordenar_fechas(fecha):
    fecha = str(fecha)
    pattern_fecha = re.match(r'(\d{4})[-/](\d{1,2})[-/](\d{1,2})', fecha)
    if pattern_fecha:
        year, month, day = pattern_fecha.groups()
        return f"{day}/{month}/{year}"
    return fecha

partidos["fecha_partido"] = partidos["fecha_partido"].apply(lambda x: pd.to_datetime(x, errors = "coerce", dayfirst=True))
partidos["fecha_partido"] = partidos["fecha_partido"].apply(ordenar_fechas)


# APARTADO 7.
jugadores["market_value_eur"] = jugadores["market_value_eur"].fillna(jugadores.groupby("team_id")["market_value_eur"].transform("median"))


def fit_linear_regression(df: pd.DataFrame, x_col: str, y_col: str) -> LinearRegression:
    df_non_nan = df.dropna(subset=[y_col])
    model = LinearRegression().fit(df_non_nan[[x_col]], df_non_nan[y_col])
    return model

def predict_linear_regression(df: pd.DataFrame, x_col: str, model: LinearRegression) -> pd.Series:
    return model.predict(df[[x_col]])


def imputar_por_posicion(jugadores):
    porteros = jugadores["position_stats"].values[0] == "GK"
    if porteros:
        columnas = ["saves", "goals_conceded"]
    else:
        columnas = ["goals", "assists", "yellow_cards", "red_cards"]

    train = jugadores.dropna(subset=["average_rating"])
    train[columnas] = train[columnas].fillna(0)
    model = LinearRegression().fit(train[columnas], train["average_rating"])

    jugadores_imputed = jugadores.copy()
    jugadores_imputed[columnas] = jugadores_imputed[columnas].fillna(0)
    mask = jugadores_imputed["average_rating"].isna()
    jugadores_imputed.loc[mask, "average_rating"] = model.predict(jugadores_imputed.loc[mask, columnas])
    jugadores_imputed["imputed"] = mask

    return jugadores_imputed

jugadores = jugadores.groupby("position_stats").apply(imputar_por_posicion)


eventos["minuto_evento"] = pd.to_numeric(eventos["minuto_evento"], errors = "coerce")
eventos["minuto_evento"] = eventos["minuto_evento"].interpolate("linear").bfill()


print(partidos)
print(jugadores)
print(eventos)

