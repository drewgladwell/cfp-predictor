"""Refresh the active CFBD season and rebuild V9 team profiles."""
import argparse
import os
import time
import tempfile
from pathlib import Path
import pandas as pd
import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
HISTORY = DATA / "historical_games.csv"
PROFILES = DATA / "team_profiles.csv"


def build(games, season):
    d = games.loc[games.completed.eq(True) & games.homeClassification.eq("fbs")
                  & games.awayClassification.eq("fbs") & games.season.le(season)].copy()
    d["date"] = pd.to_datetime(d.startDate, utc=True, format="mixed")
    d = d.sort_values(["date", "id"])
    if d[["date","homePoints","awayPoints","neutralSite"]].isna().any().any():
        raise ValueError("Incomplete final game")
    venues = pd.read_csv(DATA / "venues.csv").set_index("id").timezone
    zones = d.venueId.map(venues).fillna(d.venue.map({
        "Ford Center At The Star":"America/Chicago",
        "Hiram Bithorn Stadium":"America/Puerto_Rico",
        "Juan Ramón Loubriel Stadium":"America/Puerto_Rico"}))
    d["night"] = [None if pd.isna(z) else dt.tz_convert(z).hour >= 18
                  for dt,z in zip(d.date,zones)]
    rows = []
    splits = []
    for side, opp in [("home","away"),("away","home")]:
        t = d[["id","season","date",side+"Team",opp+"Team",side+"Points",
               opp+"Points",opp+"PregameElo",side+"PostgameElo"]].copy()
        t.columns = ["id","season","date","team","opponent","points_scored",
                     "points_allowed","opponent_elo","elo"]
        t["point_diff"] = t.points_scored - t.points_allowed
        t["win"] = (t.point_diff > 0).astype(int)
        rows.append(t[t.season == season])
        site = t.loc[~d.neutralSite].copy()
        site["night"] = d.night
        w = site.groupby("team").win
        splits.append(w.agg(lambda x: x.tail(15).mean() if len(x)>=3 else float("nan")).rename(side+"_win_pct_15"))
        splits.append(w.agg(lambda x: x.iloc[::-1].cumprod().sum()).rename(side+"_win_streak"))
        for flag, label in [(True,"night"),(False,"day")]:
            splits.append(site[site.night.eq(flag)].groupby("team").win.agg(
                lambda x: x.tail(10).mean() if len(x)>=3 else float("nan")
            ).rename(f"{side}_{label}_win_pct"))
    games = pd.concat(rows).sort_values(["date","id"])
    g = games.groupby("team")
    out = g.tail(1).set_index("team").sort_index()
    # Preserve the notebook's two pregame metadata fields.
    out["games_played"] = g.size()-1
    out["avg_point_diff"] = g.point_diff.agg(lambda x: x.iloc[:-1].mean())
    out["avg_points_scored"] = g.points_scored.mean()
    out["avg_points_allowed"] = g.points_allowed.mean()
    out["win_pct"] = g.win.mean()
    out["strength_of_schedule"] = g.opponent_elo.mean()
    recent = g.tail(5).groupby("team")
    out["last_5_win_pct"] = recent.win.mean()
    out["last_5_point_diff"] = recent.point_diff.mean()
    return out.join(splits)


def publish(frame, target):
    with tempfile.NamedTemporaryFile(dir=DATA, delete=False) as f:
        temp = Path(f.name)
    try:
        frame.to_csv(temp,index=False)
        os.replace(temp,target)
    finally:
        temp.unlink(missing_ok=True)


def refresh(offline=False, rebuild=False):
    old = pd.read_csv(HISTORY)
    prev = pd.read_csv(PROFILES,index_col="team")
    year = int(old.season.max())
    games = old
    if not offline and not rebuild:
        load_dotenv(ROOT / ".env")
        key = os.getenv("CFBD_API_KEY")
        if not key:
            raise ValueError("Set CFBD_API_KEY in .env first")
        response = requests.get("https://api.collegefootballdata.com/games",
            params={"year":year,"seasonType":"both","classification":"fbs"},
            headers={"Authorization":"Bearer "+key},timeout=30)
        response.raise_for_status()
        fresh = pd.DataFrame(response.json())[old.columns]
        finals = set(old.loc[old.season.eq(year) & old.completed.eq(True),"id"])
        if (fresh.empty or not fresh.season.eq(year).all() or fresh.id.isna().any()
                or fresh.id.duplicated().any() or not finals.issubset(fresh.loc[fresh.completed.eq(True),"id"])):
            raise ValueError("Missing or inconsistent games, keeping previous profiles")
        games = pd.concat([old[old.season!=year],fresh],ignore_index=True)
    new = build(games,year)[prev.columns]
    if not prev.index.isin(new.index).all() or new.elo.isna().any():
        raise ValueError("Missing teams or final Elo ratings, try again later")
    if offline:
        cutoff = pd.to_datetime(prev.date,utc=True).max()
        snapshot = build(old[pd.to_datetime(old.startDate,utc=True,format="mixed") <= cutoff],year)
        for col in prev.columns.difference(["date"]):
            pd.testing.assert_series_equal(prev[col],snapshot[col],check_dtype=False,check_exact=False)
        print("Verified",len(new),"team profiles offline")
        print("Teams with later results:", (new.date > cutoff).sum())
        return
    if not rebuild:
        publish(games,HISTORY)
    if not new.reset_index().equals(prev.reset_index()):
        publish(new.reset_index(),PROFILES)
    print(time.ctime(),year,len(new),"profiles refreshed",flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--rebuild",action="store_true")
    mode.add_argument("--verify",action="store_true")
    mode.add_argument("--hourly",action="store_true")
    args = parser.parse_args()
    if not args.hourly:
        refresh(args.verify,args.rebuild)
    else:
        while True:
            try:
                refresh()
            except Exception as exc:
                print(time.ctime(),str(exc),"Retrying in one hour",flush=True)
            time.sleep(3600)
