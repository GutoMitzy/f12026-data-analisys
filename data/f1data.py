import pandas as pd
import re
import unicodedata
import requests
import streamlit as st

from resources.country_abreviations import country_codes


def _normalize(text):
    if not text or not isinstance(text, str):
        return ""
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]", "", text.lower())


def _update_rate_limit(response):
    try:
        remaining = response.headers.get("X-RateLimit-Remaining")
        limit = response.headers.get("X-RateLimit-Limit")
        reset = response.headers.get("X-RateLimit-Reset")
        if remaining is not None and limit is not None:
            st.session_state["github_rate_limit"] = {
                "remaining": int(remaining),
                "limit": int(limit),
                "reset": reset,
            }
    except Exception:
        pass


def show_rate_limit_sidebar():
    info = st.session_state.get("github_rate_limit")
    if not info:
        return

    remaining = info.get("remaining")
    limit = info.get("limit")

    if remaining is None or limit is None:
        return

    st.sidebar.metric("GitHub API - Requisições restantes", f"{remaining}/{limit}")

    if limit > 0 and remaining / limit < 0.15:
        st.sidebar.warning("Rate limit da API do GitHub quase no fim.")


def _github_get(url, extra_headers=None):
    headers = {"User-Agent": "Mozilla/5.0"}
    if extra_headers:
        headers.update(extra_headers)

    res = requests.get(url, headers=headers)
    _update_rate_limit(res)
    return res


@st.cache_data(ttl=3600, show_spinner=False)
def load_data_track(track_name):
    if not track_name:
        return pd.DataFrame()
    try:
        df = pd.read_json(f"https://raw.githubusercontent.com/TracingInsights/2026/main/{track_name}%20Grand%20Prix/Race/session_laptimes.json")
        if df is None:
            return pd.DataFrame()
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=3600, show_spinner=False)
def load_data_driver(driver_name, track_name):
    if not driver_name or not track_name:
        return pd.DataFrame()
    try:
        df = pd.read_json(f"https://raw.githubusercontent.com/TracingInsights/2026/main/{track_name}%20Grand%20Prix/Race/{driver_name}/laptimes.json")
        if df is None:
            return pd.DataFrame()
        return df
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=3600, show_spinner=False)
def load_tracks_season():
    try:
        url = "https://api.github.com/repos/TracingInsights/2026/contents"
        res = _github_get(url)

        if res.status_code != 200:
            print(f"Erro na API do GitHub (Status {res.status_code}): {res.text}")
            return pd.DataFrame()

        tracks_list = []
        items = res.json()

        for item in items:
            if item.get("type") == "dir":
                folder_name = item.get("name", "")
                if "grand prix" in folder_name.lower():
                    clean_name = re.sub(r"\s*grand\s*prix.*", "", folder_name, flags=re.IGNORECASE).strip()
                    if clean_name:
                        tracks_list.append(clean_name)

        if not tracks_list:
            return pd.DataFrame()

        tracks = pd.DataFrame(tracks_list, columns=['tracks'])

        tracks["abreviation"] = tracks["tracks"].map(lambda x: country_codes.get(x, {}).get("abr", "N/A"))
        tracks["country"] = tracks["tracks"].map(lambda x: country_codes.get(x, {}).get("country", x))
        tracks["order"] = tracks["tracks"].map(lambda x: country_codes.get(x, {}).get("order", x))
        tracks["lat"] = tracks["tracks"].map(lambda x: country_codes.get(x, {}).get("lat", None))
        tracks["lon"] = tracks["tracks"].map(lambda x: country_codes.get(x, {}).get("lon", None))

        tracks = tracks.sort_values(by="order").reset_index(drop=True)

        all_urls = load_all_urls("https://api.github.com/repos/toUpperCase78/formula1-datasets/contents/F1%20Race%20Tracks")
        tracks["image_url"] = tracks["country"].apply(lambda pais: buscar_url_por_pais(pais, all_urls))

        return tracks
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=3600, show_spinner=False)
def load_telemetry_by_race_lap(driver_name, track_name, lap):
    if not driver_name or not track_name or not lap:
        return pd.DataFrame()
    try:
        df_telemetry = pd.read_json(f"https://raw.githubusercontent.com/TracingInsights/2026/refs/heads/main/{track_name}%20Grand%20Prix/Race/{driver_name}/{lap}_tel.json")

        if df_telemetry is None or df_telemetry.empty or "tel" not in df_telemetry.columns:
            print(f"Telemetria vazia para {driver_name} na volta {lap} ({track_name}).")
            return pd.DataFrame()

        df_telemetry = pd.DataFrame(df_telemetry["tel"].to_dict())

        return df_telemetry
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=3600, show_spinner=False)
def load_all_drivers_data():
    try:
        df_drivers_info = pd.read_json("https://raw.githubusercontent.com/TracingInsights/2026/refs/heads/main/Australian%20Grand%20Prix/Practice%202/drivers.json")

        if df_drivers_info is None or df_drivers_info.empty or "drivers" not in df_drivers_info.columns:
            print("Informação de pilotos não encontrada.")
            return pd.DataFrame()

        df_drivers_info = pd.DataFrame(df_drivers_info["drivers"].to_list())

        return df_drivers_info
    except Exception as e:
        print(f"Error loading data: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=3600, show_spinner=False)
def load_all_urls(api_url):
    res = _github_get(api_url, extra_headers={"User-Agent": "Python-F1-App"})

    if res.status_code != 200:
        print(f"Erro ao acessar API do GitHub: {res.status_code}")
        return []

    arquivos = res.json()
    urls_png = []

    for arquivo in arquivos:
        nome = arquivo.get("name", "")
        if nome.lower().endswith(".png"):
            download_url = arquivo.get("download_url")
            if download_url:
                urls_png.append(download_url)

    return urls_png


def buscar_url_por_pais(pais, lista_urls):
    if not pais or not isinstance(pais, str) or not lista_urls:
        return None

    pais_limpo = _normalize(pais)
    if not pais_limpo:
        return None

    for url in lista_urls:
        nome_arquivo = url.split("/")[-1]
        nome_normalizado = _normalize(nome_arquivo)

        if pais_limpo in nome_normalizado:
            return url

    return None

@st.cache_data(ttl=3600)
def load_constructors_data():
    try:
        df_constructors = pd.read_csv("https://raw.githubusercontent.com/toUpperCase78/formula1-datasets/refs/heads/master/Formula1_2025Season_Teams.csv")

        if df_constructors is None or df_constructors.empty:
            print("Informação de construtores não encontrada.")
            return pd.DataFrame()

        return df_constructors
    except Exception as e:
        print(f"Error loading constructors data: {e}")
        return pd.DataFrame()

@st.cache_data(ttl=3600)
def load_url_cars_image(constructor_name):
    constructor_name = constructor_name.lower().replace(" ", "")
    url = f"https://media.formula1.com/image/upload/c_lfill,h_224/q_auto/d_common:f1:2026:fallback:car:2026fallbackcarright.webp/v1740000001/common/f1/2026/{constructor_name}/2026{constructor_name}carright.webp"

    return url

@st.cache_data(ttl=3600)
def load_url_driver_image(driver_firstname, driver_lastname, constructor_name):
    #Handle special case for Kimi Antonelli
    if(driver_firstname == 'Kimi'):
        driver_firstname = 'Andrea'

    fname_code = str(driver_firstname).strip().lower()[:3]
    lname_code = str(driver_lastname).strip().lower()[:3]
    driver_name = f"{fname_code}{lname_code}"

    constructor_name = constructor_name.lower().replace(" ", "")

    url = f"https://media.formula1.com/image/upload/c_lfill,w_440/q_auto/v1740000001/common/f1/2026/{constructor_name}/{driver_name}01/2026{constructor_name}{driver_name}01right.webp"

    return url

def load_drivers_career_stats():
    try:
        df_career_stats = pd.read_csv("https://raw.githubusercontent.com/toUpperCase78/formula1-datasets/refs/heads/master/Formula1_2025Season_Drivers.csv")
        
        if df_career_stats.empty or df_career_stats is None:
            print("Informação de carreira de pilotos não encontrada.")
            return pd.DataFrame()

        return df_career_stats
    except Exception as e:
        print(f"Error loading drivers career data: {e}")
        return pd.DataFrame()

def load_constructors_logo(constructors_name):
    constructors_name = constructors_name.lower().replace(" ", "")
    url = f"https://media.formula1.com/image/upload/c_lfill,h_64/q_auto/v1740000001/common/f1/2026/{constructors_name}/2026{constructors_name}logo.webp"

    if constructors_name=="astonmartin" or "mercedes":
        url = f"https://media.formula1.com/image/upload/c_lfill,h_64/q_auto/v1740000001/common/f1/2026/{constructors_name}/2026{constructors_name}logowhite.webp"

    return url
    