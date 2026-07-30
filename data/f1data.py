import pandas as pd

def load_data_track(track_name):
    try:
        df = pd.read_json(f"https://raw.githubusercontent.com/TracingInsights/2026/main/{track_name}%20Grand%20Prix/Race/session_laptimes.json")
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return

def load_data_driver(driver_name, track_name):
    try:
        df = pd.read_json(f"https://raw.githubusercontent.com/TracingInsights/2026/main/{track_name}%20Grand%20Prix/Race/{driver_name}/laptimes.json")
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return


def check_data(df):
    print(df)