from data.f1data import load_all_drivers_data, load_tracks_season
from resources.country_abreviations import country_codes
from setup import globe_map

import streamlit as st
import pandas as pd

import plotly.express as px

st.set_page_config(
    page_title="Global Statistics", 
    page_icon="📈",
    layout="wide",
)

def dashboard_setup():
    df_drivers_info = load_all_drivers_data()
    tracks = load_tracks_season()

    if not tracks:
        st.sidebar.warning("Nenhuma pista encontrada na API. Default: 'Australian'")
        return

    tracks = pd.DataFrame(tracks, columns=['tracks'])

    country_list = []
    for gp in tracks:
        country_name = country_codes.get(gp)
        country_list.append(country_name)

    tracks["country"] = tracks["tracks"].map(country_codes)
    
    graph1 = globe_map(tracks)

    return {
        "df_drivers_info": df_drivers_info,
        "tracks": tracks,
        "g1": graph1
    }

#drivers, teams, tracks
def dashboard_deploy():
    st.markdown("# Global Statistics")
    st.sidebar.title("🔍 Busca & Filtros")
    
    data = dashboard_setup()

    if data is None:
        return

    st.title("🎲 ???")
    st.markdown("Informações gerais sobre os Pilotos, Pistas e Equipes do Grid Atual.")
    st.markdown("---")
    st.subheader("Current Global Track Map for 2026 season")

    col_globe, col_track_info = st.columns(2)
    with col_globe:
        st.plotly_chart(data["g1"], width="stretch", config={"scrollZoom":False, "displayModeBar": False})
    with col_track_info:
        pass

dashboard_deploy()
