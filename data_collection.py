# Drew Gladwell

# Import libraries
import requests
import pandas as pd
import os
from dotenv import load_dotenv


# Load key from college football data
load_dotenv()

api_key = os.getenv("CFBD_API_KEY")

url = "https://api.collegefootballdata.com/games"


headers = {
    "Authorization": f"Bearer {api_key}"
}


# Columns we want to keep for data
columns_to_keep = [
    "id",
    "season",
    "week",
    "seasonType",
    "startDate",
    "completed",
    "neutralSite",
    "conferenceGame",
    "homeTeam",
    "awayTeam",
    "homePoints",
    "awayPoints",
    "homePregameElo",
    "awayPregameElo",
    "homePostgameElo",
    "awayPostgameElo",
    "homeClassification",
    "awayClassification",
    "venueId",
    "venue"
]

# Create empty list
all_games = []

for year in range(2017, 2027):

    print(f"Fetching {year} season...")

    params = {
        "year": year,
        "seasonType": "both",
        "classification": "fbs"
    }

    response = requests.get(url, headers=headers, params=params, timeout=30)

    response.raise_for_status()

    # Convert JSON response
    games = response.json()
    # Convert to DataFrame
    df = pd.DataFrame(games)
    # Keep selected columns
    df = df[columns_to_keep].copy()
    # Append DataFrame to all_games
    all_games.append(df)



# Combine all seasons into one DataFrame
combined_df = pd.concat(all_games, ignore_index=True)

# Display dataset dimensions
print(combined_df.shape)

# Display number of games per season
print(combined_df.groupby("season").size())

# Save dataset as CSV
combined_df.to_csv("data/historical_games.csv", index=False)

print("Historical data saved successfully!")