from data.f1data import load_all_drivers_data, load_tracks_season, show_rate_limit_sidebar, load_constructors_data
from setup import globe_map, track_map_image
from resources.constructors_colors import constructors_colors

import streamlit as st
import pandas as pd

import plotly.express as px

st.set_page_config(
    page_title="Tracks, Teams, Drivers",
    page_icon="📈",
    layout="wide",
)

def dashboard_setup():
    df_drivers_info = load_all_drivers_data()
    tracks = load_tracks_season()
    constructors = load_constructors_data()

    if tracks is None or tracks.empty:
        st.sidebar.warning("Nenhuma pista encontrada na API. Default: 'Australian'")
        return None

    graph1 = globe_map(tracks)

    return {
        "df_drivers_info": df_drivers_info,
        "tracks": tracks,
        "constructors": constructors,
        "g1": graph1
    }

def select_constructor(constructor):
    st.session_state.constructor_selected = constructor

def dashboard_deploy():
    st.sidebar.title("🔍 Search & Filters")

    data = dashboard_setup()

    show_rate_limit_sidebar()

    if data is None:
        return

    st.title("⭐ Tracks, Teams, Drivers")
    st.markdown("Informações gerais sobre os Pilotos, Pistas e Equipes do Grid Atual.")
    st.markdown("---")
    st.subheader("Current Global Track Map for 2026 season")

    col_globe, col_track_info = st.columns([1,2])
    with col_globe:
        if data["g1"] is None:
            st.warning("Não foi possível gerar o mapa global.")
            evento = None
        else:
            evento = st.plotly_chart(
                data["g1"],
                width="stretch",
                config={"scrollZoom": False, "displayModeBar": False},
                on_select="rerun",
                selection_mode="points"
            )

        track_map_name = "Australia"
        if evento and "points" in evento.get("selection", {}):
            pontos = evento["selection"]["points"]
            if pontos:
                track_map_name = pontos[0].get("hovertext", track_map_name)

    with col_track_info:
        imagem_pista = track_map_image(data["tracks"], track_map_name)
        if imagem_pista:
            st.image(imagem_pista, width="stretch")
        else:
            st.error("Erro ao carregar imagem.")

    st.markdown("---")
    #deploy teams information
    st.subheader("Previous Grid Teams Information (2026 not deployed yet)")

    col_constructors, col_constructor_info = st.columns([1,3])
    constructor_selected = ""

    with col_constructors:
        if "constructor_selected" not in st.session_state:
            st.session_state.constructor_selected = data["constructors"].iloc[0] if not data["constructors"].empty else ""

        for constructor in data["constructors"].values:
            st.button(f" {constructor[0]} ", key=f"btn_{constructor[0]}", width=200, icon_position="left", on_click=select_constructor, args=(constructor,))

    with col_constructor_info:
        constructor_selected = st.session_state.get("constructor_selected")
        st.markdown(f"### {constructor_selected[1]}")
        st.markdown("---")

        for i, column in enumerate(data["constructors"].columns[2:]):
            st.markdown(f"**{column}**: {constructor_selected[2:][i]}")

dashboard_deploy()