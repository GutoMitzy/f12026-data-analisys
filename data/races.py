import pandas as pd

def load_races_data():
    df = pd.read_csv("https://raw.githubusercontent.com/toUpperCase78/formula1-datasets/refs/heads/master/Formula1_2026Season_Races.csv")
    return df
