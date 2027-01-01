import pandas as pd
import numpy as np
import joblib
from pathlib import Path


# Project directory
BASE_DIR = Path(__file__).resolve().parent


# Load trained model
model_package = joblib.load(
    BASE_DIR / "models" / "cfp_predictor_v9.joblib"
)

model = model_package["model"]
features = model_package["features"]


# Load team statistics
team_profiles = pd.read_csv(
    BASE_DIR / "data" / "team_profiles.csv",
    index_col="team"
)


# Available teams
def get_teams():
    return sorted(team_profiles.index.tolist())


# Retrieve individual team statistics
def get_team_stats(team):
    return team_profiles.loc[team]


# Predict a matchup
def predict_matchup(
    home_team,
    away_team,
    neutral_site=False,
    kickoff_hour=18
):

    if home_team == away_team:
        raise ValueError("Select two different teams.")

    if not 0 <= kickoff_hour < 24:
        raise ValueError("Invalid kickoff hour.")

    home = get_team_stats(home_team)
    away = get_team_stats(away_team)

    if pd.isna(home["elo"]) or pd.isna(away["elo"]):
        raise ValueError("Missing Elo rating.")

    is_night = int(kickoff_hour >= 18)

    period = "night" if is_night else "day"

    matchup = {
        "elo_diff":
            home["elo"] - away["elo"],

        "home_advantage":
            int(not neutral_site),

        "avg_points_scored_diff":
            home["avg_points_scored"] -
            away["avg_points_scored"],

        "avg_points_allowed_diff":
            home["avg_points_allowed"] -
            away["avg_points_allowed"],

        "win_pct_diff":
            home["win_pct"] - away["win_pct"],

        "strength_of_schedule_diff":
            home["strength_of_schedule"] -
            away["strength_of_schedule"],

        "last_5_win_pct_diff":
            home["last_5_win_pct"] -
            away["last_5_win_pct"],

        "last_5_point_diff_diff":
            home["last_5_point_diff"] -
            away["last_5_point_diff"],

        "venue_win_pct_diff":
            0 if neutral_site else
            home["home_win_pct_15"] -
            away["away_win_pct_15"],

        "win_streak_diff":
            0 if neutral_site else
            home["home_win_streak"] -
            away["away_win_streak"],

        "time_win_pct_diff":
            0 if neutral_site else
            home[f"home_{period}_win_pct"] -
            away[f"away_{period}_win_pct"],

        "is_night": is_night
    }

    matchup_df = pd.DataFrame([matchup])[features]

    home_prob = model.predict_proba(matchup_df)[0, 1]

    if neutral_site:
        reversed_df = matchup_df.copy()

        for col in reversed_df.columns:
            if col.endswith("_diff"):
                reversed_df[col] *= -1

        reverse_prob = model.predict_proba(
            reversed_df
        )[0, 1]

        home_prob = (home_prob + 1 - reverse_prob) / 2

    away_prob = 1 - home_prob

    winner = home_team if home_prob > 0.5 else away_team

    return {
        "home_team": home_team,
        "away_team": away_team,
        "home_prob": float(home_prob),
        "away_prob": float(away_prob),
        "winner": winner,
        "confidence": float(max(home_prob, away_prob)),
        "neutral_site": neutral_site,
        "is_night": bool(is_night)
    }


# Test the prediction engine
if __name__ == "__main__":

    result = predict_matchup(
        "BYU",
        "Georgia",
        False,
        20
    )

    print(f"Available teams: {len(get_teams())}")
    print(f"BYU: {result['home_prob']:.2%}")
    print(f"Georgia: {result['away_prob']:.2%}")
    print(f"Predicted winner: {result['winner']}")