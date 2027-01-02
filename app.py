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
Arizona State|ASU ffc627 8c1d40 9
Arkansas|ARK a32136 ffffff 8
Arkansas State|AS cc092f 000000 2032
Army|ARMY 000000 d3bc8d 349
Auburn|AU 002b5c f26522 2
BYU|Y 0047ba 002e5d 252
Ball State|BSU ba0c2f ffffff 2050
Baylor|BU 154734 ffb81c 239
Boise State|BSU 0033a0 d64309 68
Boston College|BC 8c2232 dbcca6 103
Bowling Green|BG fd5000 4f2c1d 189
Buffalo|UB 005bbb ffffff 2084
California|CAL 041e42 ffc72c 25
Central Michigan|CMU 4c0027 fbab18 2117
Charlotte|CLT 005035 a49665 2429
Cincinnati|C 000000 e00122 2132
Clemson|C f56600 ffffff 228
Coastal Carolina|CCU 006f71 a27752 324
Colorado|CU cfb87c 000000 38
Colorado State|CSU 004c23 c8c372 36
Delaware|UD 00539f ffd200 48
Duke|D 00539b ffffff 150
East Carolina|ECU 582c83 ffc72c 151
Eastern Michigan|E 006938 ffffff 2199
Florida|F 0021a5 fa4616 57
Florida Atlantic|FAU 003366 cc0000 2226
Florida International|FIU 091f3f c3993f 2229
Florida State|FSU 782f40 ceb888 52
Fresno State|FS b1102b 13284c 278
Georgia|G ba0c2f 2c2a29 61
Georgia Southern|GS 041e42 a3aaae 290
Georgia State|GSU 0039a6 ffffff 2247
Georgia Tech|GT b3a369 ffffff 59
Hawai'i|H 005737 000000 62
Houston|UH c8102e ffffff 248
Illinois|I ff5f05 13294b 356
Indiana|IU 970310 ffffff 84
Iowa|I 231f20 fcd116 2294
Iowa State|ISU ae192d ffc72a 66
Jacksonville State|JSU cc0000 000000 55
James Madison|JMU 450084 cbb677 256
Kansas|KU 0051ba e8000d 2305
Kansas State|K 330a57 e2e3e4 2306
Kennesaw State|KSU fdbb30 0b1315 338
Kent State|KS 002664 eaab00 2309
Kentucky|UK 0033a0 ffffff 96
LSU|LSU 461d76 fdd023 99
Liberty|LU 0a254e b72025 2335
Louisiana|UL ce181e 000000 309
Louisiana Tech|LT 003087 cb333b 2348
Louisville|L c9001f ffffff 97
Marshall|M 00b140 000000 276
Maryland|M ce1126 ffffff 120
Massachusetts|UM 881c1c ffffff 113
Memphis|M 004991 8e908f 235
Miami|U f47423 035131 2390
Miami (OH)|M c41230 ffffff 193
Michigan|M 00274c ffcb05 130
Michigan State|S 173f35 ffffff 127
Middle Tennessee|MT 036eb7 ffffff 2393
Minnesota|M 5e0a2f fab41c 135
Mississippi State|MS 5d1725 c1c6c8 344
Missouri|M f1b82d 000000 142
Missouri State|MSU 5e0009 ffffff 2623
NC State|S cc0000 ffffff 152
Navy|NAVY 00225b b5a67c 2426
Nebraska|N e31937 ffffff 158
Nevada|N 041e42 8a8d8f 2440
New Mexico|NM ba0c2f a7a8aa 167
New Mexico State|NM 7e141b 231f20 166
North Carolina|NC 7bafd4 13294b 153
North Dakota State|NDSU 01402A ffffff 2449
North Texas|NT 068f33 ffffff 249
Northern Illinois|NIU c8102e 000000 2459
Northwestern|N 492f92 ffffff 77
Notre Dame|ND 062340 c99700 87
Ohio|OHIO 154734 ffffff 195
Ohio State|O ba0c2f a8adb4 194
Oklahoma|OU 990000 ffffff 201
Oklahoma State|OSU fe5c00 000000 197
Old Dominion|ODU 003768 a1d2f1 295
Ole Miss|OM 13294b cf142b 145
Oregon|O 00934b fff41b 2483
Oregon State|OSU dc4405 000000 204
Penn State|PSU 061440 ffffff 213
Pittsburgh|PITT 003594 ffb81c 221
Purdue|P ceb888 000000 2509
Rice|R 00205b c1c6c8 242
Rutgers|R ce0e2d ffffff 164
SMU|SMU a80000 0033a1 2567
Sacramento State|SAC 00573C cdb97d 16
Sam Houston|SH f56423 ffffff 2534
San Diego State|SD a6192e 000000 21
San José State|SJ 0038a8 ffb81a 23
South Alabama|USA 00205b bf0d3e 6
South Carolina|SC 73000a 000000 2579
South Florida|USF 006747 cfc493 58
Southern Miss|USM ffc72c 231f20 2572
Stanford|S 8c1515 ffffff 24
Syracuse|S 000e54 ff431b 183
TCU|TCU 4d1979 ffffff 2628
Temple|T a41e35 ffffff 218
Tennessee|T ff8200 ffffff 2633
Texas|T af5c37 ffffff 251
Texas A&M|ATM 500000 ffffff 245
Texas State|TX 501214 6a5638 326
Texas Tech|TT da291c 000000 2641
Toledo|UT 0b2240 ffcd00 2649
Troy|T 862633 b1b1b1 2653
Tulane|TU 006747 418fde 2655
Tulsa|TU 003595 d0b787 202
UAB|UAB 1a5632 fdb913 5
UCF|UCF 000000 b4a169 2116
UCLA|UCLA 2774ae f2a900 26
UConn|UC 0c2340 a2aaad 41
UL Monroe|ULM 840029 fdb913 2433
UNLV|UNLV cf0a2c cac8c8 2439
USC|SC 9d2235 ffc72c 30
UTEP|UTEP ff8200 041e42 2638
UTSA|UTSA 0c2340 f15a22 2636
Utah|U be0000 ffffff 254
Utah State|USU 0f2439 ffffff 328
Vanderbilt|V 000000 cfae70 238
Virginia|V 232d4b f84c1e 258
Virginia Tech|VT 6a2c3e cf4520 259
Wake Forest|WF ceb888 2c2a29 154
Washington|W 33006f e8d3a2 264
Washington State|WSU a60f2d 4d4d4d 265
West Virginia|WV eaaa00 002855 277
Western Kentucky|WKU e13a3e ffffff 98
Western Michigan|WMU 532e1f f1c500 2711
Wisconsin|W a00000 ffffff 275
Wyoming|W 492f24 ffc425 2751
""".strip().splitlines():
    school, kit = line.split("|")
    kits[school] = kit.split()


def helmet(team, flip):
    mark, base, trim, team_id = kits.get(team, [team[:3].upper(), "374965", "ffffff", None])
    shell, stripe = "#" + base, "#" + trim
    if team in {"BYU", "Nebraska", "Penn State", "Auburn", "Tennessee", "Texas", "Wisconsin", "Miami", "Stanford", "SMU", "Kentucky", "Duke", "Liberty"}:
        shell, stripe = "#f5f6fa", shell
    if team in {"LSU", "Ohio State", "Kansas State", "Notre Dame", "Florida State", "UCLA", "Boston College", "Washington", "Navy"}:
        shell, stripe = "#" + trim, "#" + base
    x = 207 if flip else 133
    ink = stripe if shell == "#f5f6fa" or trim in ("ffcd00","ffd000","ffcb00","ffc62a","ffcc26","fce400") else "#ffffff"
    try:
        png = b64encode(logo(team_id)).decode() if team_id else ""
    except (OSError, ValueError):
        png = ""
    # Keep the decal independent of the shell's mirror transform.
    if png:
        decal = f'<image href="data:image/png;base64,{png}" x="{x-48}" y="36" width="96" height="96" filter="url(#outline)"/>'
    else:
        decal = f'<text x="{x}" y="104" text-anchor="middle" font-family="Georgia,serif" font-weight="900" font-size="{[0,76,54,39,30][len(mark)]}" fill="{ink}">{escape(mark)}</text>'
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 340 250">
    <defs>
    <filter id="outline" x="-20%" y="-20%" width="140%" height="140%">
    <feMorphology in="SourceAlpha" operator="dilate" radius="1.4" result="edge"/>
    <feFlood flood-color="{'#ffffff' if shell != '#f5f6fa' else '#e4e8f2'}" result="keyline"/>
    <feComposite in="keyline" in2="edge" operator="in"/>
    <feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <radialGradient id="s" cx=".38" cy=".16" r=".86"><stop stop-color="white" stop-opacity=".65"/><stop offset=".48" stop-color="white" stop-opacity="0"/><stop offset=".87" stop-color="#000314" stop-opacity=".53"/><stop offset="1" stop-color="white" stop-opacity=".2"/></radialGradient>
    <linearGradient id="v" x2="1" y2="0"><stop stop-color="#060917"/><stop offset=".48" stop-color="#3a4653"/><stop offset=".57" stop-color="#10131e"/><stop offset="1" stop-color="#000"/></linearGradient>
    </defs>
    <g transform="{'translate(340 0) scale(-1 1)' if flip else ''}">
    <path fill="url(#v)" d="M154 79L253 88Q282 105 279 169L185 184Z"/>
    <path id="shape" d="M39 168C16 107 38 19 132 13Q229 5 265 87L257 100L207 101L181 141L200 206L169 220L112 188L51 178Z" fill="{shell}" stroke="#dce4ee" stroke-width="2"/>
    <path d="M39 168C16 107 38 19 132 13Q229 5 265 87L257 100L207 101L181 141L200 206L169 220L112 188L51 178Z" fill="url(#s)"/>
    <path fill="{stripe}" d="M136 13Q230 6 264 87L248 87Q221 20 136 13"/>
    <path d="M52 76Q75 22 151 23Q88 32 52 76M189 56L210 62L219 57L211 66L193 63Z" fill="white" opacity=".66"/>
    <path d="M53 140l23 9 10 13-23-8zM197 58l12 4 6-3-5 8-13-4z" fill="#0c111c"/>
    <circle cx="144" cy="153" r="14" fill="#101824" stroke="#bbc2cc" stroke-width="3"/>
    <g fill="none" stroke-linejoin="round" stroke-linecap="round">
    <path d="M102 143L155 193L215 201" stroke="#dde2eb" stroke-width="9"/>
    <path id="bars" d="M231 96L199 142L219 187L202 211L281 233Q302 216 309 166L201 148M214 187L304 201M229 96L303 98L270 100L276 161L262 226M167 177L220 188L239 221" stroke="#0b1019" stroke-width="10"/>
    <path d="M231 96L199 142L219 187L202 211L281 233Q302 216 309 166L201 148M214 187L304 201M229 96L303 98L270 100L276 161L262 226M167 177L220 188L239 221" stroke="#8895a4" stroke-width="5"/>
    <path d="M230 94L302 96M202 146L308 164M218 185L301 199" stroke="white" stroke-width="1.5"/>
    </g>
    <circle cx="169" cy="177" r="8" fill="#dedede" stroke="#353842" stroke-width="4"/>
    </g>
    {decal}</svg>"""
    return "data:image/svg+xml;base64," + b64encode(svg.encode()).decode()


st.html("""<style>
.stApp{background:#0c1019;color:#f6f4ed}
[data-testid="stHeader"]{background:transparent}
.block-container{max-width:none!important;padding:0 0 4rem!important}
.stApp [data-testid="stMainBlockContainer"]{padding-top:0!important}
.st-key-controls,.st-key-details{width:92%!important;max-width:1440px!important;margin-inline:auto!important}
.st-key-controls [data-testid="stCaptionContainer"] p{text-align:center}
.st-key-controls [data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important}
@media(max-width:750px){
.st-key-controls [data-testid="stHorizontalBlock"]{flex-wrap:wrap!important;gap:10px!important}
.st-key-controls [data-testid="stColumn"]{min-width:0!important;width:calc(50% - 5px)!important;flex:1 1 calc(50% - 5px)!important}
.st-key-controls button p{font-size:13px}
}
.stApp h1,.stApp h2,.stApp h3,.stApp label p,.stApp [data-testid=stMetricValue]{color:#f6f4ed}
.stApp [data-testid=stCaptionContainer] p{color:#b6c2d3}
.stApp [data-baseweb=select]>div{background:#202936;color:#fff;border:1px solid #48515f}
.stApp [data-baseweb=select] svg{fill:#fff}
.stApp button[kind=primary]{background:#c6fb57;border:0;color:#0d1520;min-height:48px}
.stApp button[kind=primary] p{font-weight:850;color:#0d1520}
.stApp button[kind=secondary]{color:white;background:#212a38;border:1px solid #495569}
.board{display:grid;grid-template-columns:1fr 1fr;position:relative;overflow:hidden;
grid-template-rows:auto minmax(0,1fr);height:max(330px,calc(100svh - 248px));isolation:isolate;color:white}
.board h1{grid-column:1/-1;text-align:center;margin:0!important;padding:clamp(64px,8svh,100px) 8% 26px!important;
font:800 clamp(21px,2.4vw,42px)/1.08 'Arial Black',Arial,sans-serif!important;letter-spacing:-.04em;text-shadow:0 2px 14px #0006}
.side{min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:center;
padding:0 0 20px;text-align:center;gap:1svh;text-shadow:0 2px 12px #0009}
.side:before{content:"";position:absolute;inset:0 -5% 0 -5%;z-index:-1;
background:linear-gradient(#090d18bd,transparent 28%,transparent 58%,#0c1019),
repeating-linear-gradient(115deg,#ffffff08 0 1px,transparent 1px 8px),
radial-gradient(ellipse at 50% 44%,var(--kit),color-mix(in srgb,var(--kit) 62%,#070913) 80%);
transform:skew(-5deg)}
.side:nth-child(2):before{right:50%}
.side:nth-child(3):before{left:50%;border-left:2px solid #ffffff35}
.side img{width:76%;height:0;flex:1;min-height:0;object-fit:contain;filter:drop-shadow(0 20px 16px #0008)}
.side strong,.vs{font-family:Impact,'Arial Black',sans-serif;font-weight:900;font-style:italic;line-height:1.04;text-transform:uppercase}
.side strong{font-size:clamp(27px,4.7vw,9svh);max-width:89%;overflow-wrap:anywhere;text-wrap:balance}
.side small{font:bold clamp(12px,1vw,18px) monospace;letter-spacing:.32em}
.vs{position:absolute;grid-row:2;top:45%;left:50%;transform:translate(-50%,-50%);font-size:clamp(24px,4vw,74px);text-shadow:0 4px 20px #0009}
.side em{font:800 clamp(20px,2.4vw,38px) Arial,sans-serif}
@media(max-width:750px){
.board{height:auto;min-height:max(252px,calc(100svh - 380px))}
.board h1{padding:68px 6% 22px!important;text-wrap:balance}
.side{padding:0 0 14px}
.side img{min-height:23vw;max-height:36vw}
.side:before{transform:skew(-2deg)}
.vs{top:47%}
.side strong{font-size:clamp(18px,5vw,32px)}
}
@media(max-height:700px){
.board h1{padding:56px 5% 12px!important;font-size:21px!important}
.side{padding-bottom:8px;gap:4px}
.side strong{font-size:clamp(17px,4.6vw,32px)}
.st-key-controls [data-testid="stVerticalBlock"]{gap:8px!important}
}
.winner{grid-row:2;grid-column:2;align-self:center;text-align:center;z-index:1;
font:900 clamp(26px,3.6vw,65px)/1.08 Impact,"Arial Black",sans-serif;text-shadow:0 3px 14px #000b;
overflow-wrap:anywhere;text-wrap:balance}
.winner small{display:block;font:800 clamp(12px,1.15vw,20px) Arial,sans-serif;letter-spacing:.1em;text-transform:uppercase;margin-bottom:8px}
.winner b{display:block;color:#c6fb57;font-size:1.1em;margin-top:5px}
@media(min-width:751px){
.board.result{grid-template-columns:35% 30% 35%}
.result .side img{width:96%}
.result .side strong{font-size:clamp(23px,3.3vw,6svh)}
}
@media(max-width:750px){
.result .winner{grid-column:1/-1;grid-row:2;font-size:clamp(22px,6vw,32px);padding:0 6px 10px}
.result .winner b{display:inline;margin-left:.35em}
.result .winner small{margin-bottom:3px}
.board.result{grid-template-rows:auto auto 1fr}
.board.result h1{padding-bottom:14px!important}
.result .side{gap:3px}
.result .side img{max-height:30vw}
}
.probs{display:flex;justify-content:space-between;gap:12px;font-size:clamp(16px,2vw,25px);font-weight:800}
.track{border-radius:5px;overflow:hidden;display:flex;height:14px;margin:10px 0;background:#fff;gap:3px}
.stApp [data-testid=stExpander] details{background:#171e2a;color:white}
</style>""")
# Keep widget interactions inside a fragment so Streamlit updates this app
# without rerunning the full page and moving the browser viewport.
@st.fragment
def app_body():
    state = st.session_state
    state.setdefault("home", "BYU")
    state.setdefault("away", "Utah")
    state.setdefault("kick", 15*60)
    state.setdefault("neutral", False)


    def clear():
        state.pop("forecast", None)


    def swap():
        state.home, state.away = state.away, state.home
        clear()


    def clock(minutes):
        hour, minute = divmod(minutes, 60)
        return f"{hour % 12 or 12}:{minute:02d} {'a.m.' if hour < 12 else 'p.m.'}"


    def panel(team, right):
        color = kits.get(team, ["", "374965"])[1]
        odds = ""
        if "forecast" in state:
            key = "home_prob" if right else "away_prob"
            odds = f'<em>{state.forecast[key]:.2%}</em>'
        role = ("HOME" if right else "AWAY") if not state.neutral else "NEUTRAL"
        return f"""<div class="side" style="--kit:#{color}"><small>{role}</small>
        <img alt="{escape(team)} helmet" src="{helmet(team, right)}">
        <strong>{escape(team)}</strong>{odds}</div>"""


    stage = st.empty()
    with st.container(key="controls"):
        left, right = st.columns(2)
        left.selectbox("Away team", teams, key="away", on_change=clear)
        right.selectbox("Home team", teams, key="home", on_change=clear)
        a, b, c, d = st.columns([1.05,1,1.25,1.55], vertical_alignment="bottom")
        a.button("⇄  Swap teams", on_click=swap, width="stretch")
        b.checkbox("Neutral site", key="neutral", on_change=clear)
        c.selectbox("Local kickoff", list(range(0,1440,15)), format_func=clock, key="kick", on_change=clear)
        same = state.home == state.away
        calculate = d.button("Calculate win chances", type="primary", width="stretch", disabled=same)
        hour = state.kick // 60
        if same:
            st.warning("Choose two different teams.")
        elif calculate:
            try:
                state.forecast = predict_matchup(state.home, state.away, state.neutral, hour)
            except ValueError as error:
                st.error(str(error))

        if "forecast" in state:
            r = state.forecast
            p = r["away_prob"]
            colors = [kits.get(t, ["", "374965"])[1] for t in (state.away, state.home)]
            if colors[0] == colors[1]:
                colors[1] = "bccddd"
            st.html(f"""<div class="probs"><span>{escape(state.away)} · {p:.2%}</span>
            <span>{1-p:.2%} · {escape(state.home)}</span></div>
            <div class="track"><div style="background:#{colors[0]};flex:{p}"></div>
            <div style="background:#{colors[1]};flex:{1-p}"></div></div>""")
            if state.neutral:
                st.caption("Both teams are scored in each position and the two estimates are averaged to remove the effect of listing order.")


    if "forecast" in state:
        probability = max(r["home_prob"], r["away_prob"])
        title = "Even matchup" if abs(probability - .5) < 1e-10 else (
            f'<small>Projected Winner</small>{escape(r["winner"])}'
        )
        center = f'<div class="winner" role="status">{title}<b>{probability:.2%}</b></div>'
        board_class = "board result"
    else:
        matchup_label = "VS" if state.neutral else "AT"
        center = f'<span class="vs">{matchup_label}</span>'
        board_class = "board"

    stage.html(
        f'<div class="{board_class}"><h1>College Football Matchup Predictor</h1>'
        + panel(state.away, False) + panel(state.home, True)
        + center + '</div>'
    )

    with st.container(key="details"):
        st.divider()
        st.subheader("Head-to-head")
        st.markdown(
            "**What is an Elo rating?** Elo estimates a team’s strength relative to other teams. "
            "A win raises its rating and a loss lowers it. Beating a strong favorite earns more points "
            "than beating a heavy underdog."
        )
        st.write(
            "For example, a team rated 1,800 has a 100-point Elo advantage over a team rated 1,700. "
            "That gap measures relative strength and doesn’t predict the score. The model combines it "
            "with recent results, schedule strength and game conditions to estimate win chances."
        )
        stats = {
            "Elo Rating": "elo",
            "Points Per Game": "avg_points_scored",
            "Points Allowed": "avg_points_allowed",
            "Win Percentage": "win_pct",
            "Strength of Schedule": "strength_of_schedule",
            "Last 5 Win Percentage": "last_5_win_pct",
            "Last 5 Point Differential": "last_5_point_diff",
            "Home Win Streak": "home_win_streak",
            "Away Win Streak": "away_win_streak",
            "Home Night Win Percentage": "home_night_win_pct",
            "Away Night Win Percentage": "away_night_win_pct"
        }


        def format_stat(key, value):

            if pd.isna(value):
                return "N/A"

            if "pct" in key:
                return f"{value:.1%}"

            if "streak" in key or key == "elo":
                return f"{value:.0f}"

            return f"{value:.2f}"


        if not same:
            table = {"Statistic": list(stats)}
            for team in [state.away, state.home]:
                row = get_team_stats(team)
                table[team] = [format_stat(key, row[key]) for key in stats.values()]
            st.dataframe(pd.DataFrame(table), hide_index=True, width="stretch", height=430)

        st.divider()
        st.subheader("How the predictor works")
        st.markdown("""
    **Learning from past games**  
    For each game, the model compares 12 pregame features, including the teams’ Elo ratings, scoring averages, recent form, schedule strength, home advantage and kickoff time. It learns from the results of past games to estimate the chance that each team wins.

    **Combining two predictions**  
    Logistic regression learns how each feature shifts the odds. A random forest averages predictions from many decision trees, which can capture how features interact. We tested different blends on past seasons and chose the one with the lowest log loss. The final forecast gives **70% weight to logistic regression and 30% to the random forest**. If they give a team 60% and 50% chances, respectively, the combined forecast is **57%**.
        """)
        st.subheader("How accurate was it?")
        st.write(
            f"The model trained on games through 2024 picked the winner in **{model_package['holdout_accuracy']:.2%}** "
            "of 2025 test games, compared with **70.54%** for picking the team with the higher Elo rating. "
            "That’s about 72 correct picks per 100 games across the test season."
        )
        a,b,c = st.columns(3)
        a.metric("Accuracy", f"{model_package['holdout_accuracy']:.2%}")
        b.metric("Log loss", f"{model_package['holdout_log_loss']:.5f}")
        c.metric("Brier score", f"{model_package['holdout_brier_score']:.5f}")
        st.caption("These results describe the 2025 test. The current predictor was retrained later and includes a neutral-site adjustment.")
        with st.expander("What do accuracy, log loss and Brier score mean?"):
            st.markdown("""
        **Accuracy** is the fraction of games where the predicted winner won. A 51% pick and a 99% pick count equally here.

        **Log loss** averages the negative natural logarithm of the probability assigned to the actual winner. Confident misses are costly. If BYU gets a 70% chance, the loss is 0.357 if BYU wins and 1.204 if BYU loses.

        **Brier score** averages the squared difference between the predicted home win probability and the outcome (1 for a home win, 0 for a loss). If BYU is home at 70%, its score for that game is 0.09 if it wins and 0.49 if it loses.

        **Lower is better for both losses.** Perfect forecasts score zero. Always predicting 50–50 gives about 0.693 log loss and 0.25 Brier score. These are averages across games, not the odds for this matchup.
        """)

        st.caption("Team logos and colors via ESPN · Original helmet illustrations · Uniform designs may vary.")

app_body()
