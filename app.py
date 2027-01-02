"""Streamlit matchup screen. Run alongside predictor.py."""
import sys
from pathlib import Path
from html import escape
from base64 import b64encode
import pandas as pd
import streamlit as st

root = Path(__file__).resolve().parent
if not (root / "predictor.py").exists():
    root = Path.home() / "cfp-predictor"
sys.path.insert(0, str(root))
from predictor import get_team_stats, get_teams, predict_matchup, model_package

st.set_page_config(page_title="College Football Matchup Predictor", layout="wide")
import predictor
profile_file = root / "data" / "team_profiles.csv"
revision = profile_file.stat().st_mtime_ns
if st.session_state.get("data_revision") != revision:
    predictor.team_profiles = pd.read_csv(profile_file, index_col="team")
    st.session_state.pop("forecast", None)
    st.session_state.data_revision = revision

@st.fragment(run_every=60)
def check_profiles():
    if profile_file.stat().st_mtime_ns != st.session_state.data_revision:
        st.rerun()

check_profiles()
teams = get_teams()

# ESPN college football directory: lettering fallback, primary, alternate, ESPN ID.
# Optional local PNGs live in logos/<ESPN ID>.png next to this script.
from urllib.request import urlopen
from functools import lru_cache

@lru_cache(maxsize=160)
def logo(team_id):
    path = Path(__file__).resolve().parent / "logos" / f"{team_id}.png"
    if path.is_file():
        return path.read_bytes()
    with urlopen(f"https://a.espncdn.com/i/teamlogos/ncaa/500/{team_id}.png", timeout=4) as response:
        data = response.read()
    if not data.startswith(b"\x89PNG"):
        raise ValueError("Invalid logo")
    return data

kits = {}
for line in """
Air Force|AF 003594 ffffff 2005
Akron|Z 041e42 c5b783 2006
Alabama|A 9e1b32 ffffff 333
App State|APP 000000 ffcd00 2026
Arizona|A cc0033 003366 12
"~/Documents/portfolio/cfp-predictor-app-fixed.py" 492L, 22786B                                  
