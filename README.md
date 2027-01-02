# College Football Matchup Predictor

A Streamlit app that estimates the winner of a college football matchup using historical game data and machine learning.

## Tech stack

- Python
- Streamlit
- pandas
- scikit-learn
- joblib
- ESPN data/API for team updates and logos

## How it works

The app compares two teams using 12 pregame features, including Elo rating, scoring averages, recent form, strength of schedule, home advantage, and kickoff time. A logistic regression model and a random forest each estimate the chance of a win. The final prediction blends them, with 70% weight on logistic regression and 30% on the random forest.

An API updates team results after their latest games so the team data can stay current. The app reloads updated team profiles when the data file changes.

## Model evaluation

The model was trained on games through 2024 and evaluated on 2025 games. The app reports accuracy, log loss, and Brier score. Accuracy measures how often the predicted winner was correct; log loss and Brier score measure probability quality, with lower scores being better.

## Run locally

```bash
streamlit run app.py
```

The app also needs `predictor.py` and the project data files, including `data/team_profiles.csv`.
