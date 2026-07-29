import pandas as pd

def load_teams_data():
    df = pd.read_csv("https://raw.githubusercontent.com/toUpperCase78/formula1-datasets/refs/heads/master/Formula1_2026Season_Teams.csv")
    return df
