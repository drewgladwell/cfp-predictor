import requests
import pandas as pd
import os
from dotenv import load_dotenv
from timezonefinder import TimezoneFinder

load_dotenv()

api_key = os.getenv("CFBD_API_KEY")

url = "https://api.collegefootballdata.com/venues"

headers = {
    "Authorization": f"Bearer {api_key}"
}

response = requests.get(url, headers=headers, timeout=30)

response.raise_for_status()

venues = response.json()

venues_df = pd.DataFrame(venues)

print(venues_df.shape)
print(venues_df.isnull().sum())

tf = TimezoneFinder()

def get_timezone(row):
    if pd.isna(row["latitude"]) or pd.isna(row["longitude"]):
        return None

    return tf.timezone_at(
        lat=row["latitude"],
        lng=row["longitude"]
    )
    
venues_df["timezone"] = venues_df.apply(get_timezone, axis=1)

print(venues_df["timezone"].value_counts())

print(venues_df["timezone"].isnull().sum())


print(venues_df[
    venues_df["city"] == "Provo"
][["name", "city", "state", "timezone"]])

venues_df.to_csv("data/venues.csv", index=False)