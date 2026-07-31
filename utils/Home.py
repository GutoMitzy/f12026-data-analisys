import streamlit as st
from data.f1data import load_data_track, load_data_driver, load_tracks_season, load_telemetry_by_race_lap
from setup import race_pace_analysis_track, race_positions, strategy_map, weather_time, telemetry_race_lap

st.set_page_config(
    page_title="F1 Data Analysis & Visualization Suite",
    page_icon="📊",
    layout="wide",
)


def deploy_weather_grid(df_track, track_name):
    st.subheader(f"🌡️ Condições Climáticas da Pista - {track_name} GP")
    weather_metrics = ["wTT", "wAT", "wH", "wP", "wWD", "wWS"]
    cols = st.columns(3)

    for index, metric in enumerate(weather_metrics):
        col = cols[index % 3]
        with col:
            fig = weather_time(df_track, metric, track_name)
            if fig is not None:
                st.pyplot(fig, width="stretch")
            else:
                st.warning(f"Sem dados: {metric}")

def deploy_driver_telemetry(df_telemetry, driver_name, track_name):
    telemetry_metrics = ['throttle', 'brake', 'speed', 'gear']

    for metric in telemetry_metrics:
        fig = telemetry_race_lap(df_telemetry, track_name, metric)
        if fig is not None:
            st.pyplot(fig, width="stretch")
        else:
            st.warning(f"Sem dados: {metric}")

def dashboard_setup():
    tracks = load_tracks_season()
    
    if not tracks:
        st.sidebar.warning("Nenhuma pista encontrada na API. Default: 'Australian'")
        tracks = ["Australian"]

    col_track, col_drv = st.sidebar.columns(2)

    with col_track:
        track_name = st.radio("Selecione a pista:", tracks, index=0)
    df_track = load_data_track(track_name)

    if df_track is None or df_track.empty:
        st.error(f"Erro ao carregar dados da pista {track_name}.")
        return None

    drivers_list = df_track["drv"].dropna().drop_duplicates().tolist()
    if not drivers_list:
        st.sidebar.warning("Nenhum piloto encontrado na API. Default: 'VER'")
        drivers_list = ["VER"]

    with col_drv:
        driver_name = st.radio("Selecione o piloto:", drivers_list, index=0)
    df_driver = load_data_driver(driver_name, track_name)
    
    lap_num = st.sidebar.slider("Seleciona a Volta:", 1, df_track["lap"].max(), 1)
    df_telemetry = load_telemetry_by_race_lap(driver_name, track_name, lap_num)

    graph1 = race_pace_analysis_track(df_track, track_name)
    graph2 = race_positions(df_track, track_name)
    graph3 = strategy_map(df_track, track_name)

    return {
        "track_name": track_name,
        "driver_name": driver_name,
        "df_track": df_track,
        "df_driver": df_driver,
        "df_telemetry": df_telemetry,
        "lap_num": lap_num,
        "g1": graph1,
        "g2": graph2,
        "g3": graph3,
    }


def dashboard_deploy():
    st.sidebar.title("🔍 Busca & Filtros")
    
    data = dashboard_setup()

    if data is None:
        return

    st.title("🎲 Dashboard de Análise de Dados sobre F1 2026")
    st.markdown("Visões detalhadas sobre ritmo de corrida, gerenciamento de pneus, evolução de posições e impacto ambiental no desempenho dos pilotos.")
    st.markdown("---")
    
    st.subheader(f"📊 Análise Geral do GP - {data['track_name']}")
    
    if data['g1'] is not None:
        st.pyplot(data['g1'], width="stretch")

    col_pos, col_strat = st.columns(2)
    with col_pos:
        if data['g2'] is not None:
            st.pyplot(data['g2'], width="stretch")
    with col_strat:
        if data['g3'] is not None:
            st.pyplot(data['g3'], width="stretch")

    st.markdown("---")

    deploy_weather_grid(data['df_track'], data['track_name'])
    st.markdown("---")

    st.subheader(f"Telemetria de Corrida - {data["driver_name"]} - {data["track_name"]} GP - LAP {data["lap_num"]}")
    deploy_driver_telemetry(data["df_telemetry"], data["driver_name"], data["track_name"])

dashboard_deploy()
