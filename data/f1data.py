import pandas as pd
import re
import requests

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

def load_tracks_season():
    try:
        url = "https://api.github.com/repos/TracingInsights/2026/contents"
        headers = {"User-Agent": "Mozilla/5.0"}
        res = requests.get(url, headers)

        if res.status_code != 200:
            print(f"Erro na API do GitHub (Status {res.status_code}): {res.text}")
            return []

        tracks = []
        items = res.json()

        for item in items:
            if (item["type"] == "dir"):
                folder_name = item["name"]
                if "grand prix" in folder_name.lower():
                    clean_name = re.sub(r"\s*grand\s*prix.*", "", folder_name, flags=re.IGNORECASE).strip()
                    tracks.append(clean_name)

        return tracks
    except Exception as e:
        print(f"Error loading data: {e}")
        return []

def load_telemetry_by_race_lap(driver_name, track_name, lap):
    try:
        df_telemetry = pd.read_json(f"https://raw.githubusercontent.com/TracingInsights/2026/refs/heads/main/{track_name}%20Grand%20Prix/Race/{driver_name}/{lap}_tel.json")

        if df_telemetry is None or df_telemetry.empty:
            print(f"Telemetria vazia para {driver_name} na volta {lap} ({track_name}).")
            return

        df_telemetry = pd.DataFrame(df_telemetry["tel"].to_dict())

        return df_telemetry
    except Exception as e:
        print(f"Error loading data: {e}")
        return

def load_all_drivers_data():
    try:
        df_drivers_info = pd.read_json("https://raw.githubusercontent.com/TracingInsights/2026/refs/heads/main/Australian%20Grand%20Prix/Practice%202/drivers.json")

        if df_drivers_info is None or df_drivers_info.empty:
            print(f"Informação de pilotos não encontrada.")
            return

        df_drivers_info = pd.DataFrame(df_drivers_info["drivers"].to_dict())

        return df_drivers_info
    except Exception as e:
        print(f"Error loading data: {e}")
