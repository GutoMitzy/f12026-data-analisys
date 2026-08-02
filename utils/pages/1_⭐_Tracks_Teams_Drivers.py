from data.f1data import load_all_drivers_data, load_tracks_season, show_rate_limit_sidebar, load_constructors_data, load_url_cars_image, load_url_driver_image, load_drivers_career_stats, load_constructors_logo
from setup import globe_map, track_map_image
from Home import deploy_credits

import streamlit as st

st.set_page_config(
    page_title="Tracks, Teams, Drivers",
    page_icon="📈",
    layout="wide",
)

def dashboard_setup():
    df_drivers_info = load_all_drivers_data()
    tracks = load_tracks_season()
    constructors = load_constructors_data()
    df_career_stats = load_drivers_career_stats()

    if tracks is None or tracks.empty:
        st.sidebar.warning("Nenhuma pista encontrada na API. Default: 'Australian'")
        return None

    graph1 = globe_map(tracks)

    return {
        "df_drivers_info": df_drivers_info,
        "tracks": tracks,
        "constructors": constructors,
        "df_career_stats": df_career_stats,
        "g1": graph1
    }

def select_constructor(constructor):
    st.session_state.constructor_selected = constructor

def select_driver(driver):
    st.session_state.driver_selected = driver

def dashboard_deploy():
    st.sidebar.title("🔍 Search & Filters")
    data = dashboard_setup()

    show_rate_limit_sidebar()
    deploy_credits()

    if data is None:
        return

    st.title("⭐ Tracks, Teams, Drivers")
    st.markdown("Informações gerais sobre os Pilotos, Pistas e Equipes do Grid Atual.")
    st.markdown("---")
    st.subheader("Current Global Track Map for 2026 season")

    col_globe, col_track_info = st.columns([1, 2])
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
    st.subheader("Previous Grid Teams Information (2026 not deployed yet)")

    col_constructors, col_constructor_info = st.columns([1, 3])
    with col_constructors:
        st.markdown("### Constructors")
        st.markdown("---")
        
        if "constructor_selected" not in st.session_state:
            st.session_state.constructor_selected = (
                data["constructors"].iloc[0] if not data["constructors"].empty else None
            )

        for constructor in data["constructors"].values:
            st.button(
                f" {constructor[0]} ",
                key=f"btn_{constructor[0]}",
                width=200,
                icon_position="left",
                on_click=select_constructor,
                args=(constructor,)
            )

    with col_constructor_info:
        constructor_selected = st.session_state.get("constructor_selected")
        
        if constructor_selected is None or (isinstance(constructor_selected, str) and not constructor_selected):
            st.info("Nenhuma equipe selecionada.")
            return

        selected_id = constructor_selected[0]
        selected_name = constructor_selected[1]

        st.markdown(
            f"""
            <div style="
                display: flex; 
                align-items: center; 
                justify-content: center; 
                gap: 15px; 
                margin: 6px 0;
            ">
                <img src="{load_constructors_logo(selected_id)}" style="height: 50px; width: auto; object-fit: contain;">
                <h2 style="margin: 0; padding: 0; font-weight: 700; white-space: nowrap;">
                    {selected_name}
                </h2>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("---")

        col_data, col_image = st.columns([1, 2])
        with col_data:
            for i, column in enumerate(data["constructors"].columns[2:]):
                st.markdown(f"**{column}**: {constructor_selected[2 + i]}")

        with col_image:
            st.image(load_url_cars_image(selected_id), width="stretch")
            clean_selected_name = str(selected_name).strip().lower()

            team_drivers = [
                driver for driver in data["df_drivers_info"].values 
                if clean_selected_name in str(driver[1]).strip().lower() 
                or str(driver[1]).strip().lower() in clean_selected_name
            ]

            if team_drivers:
                col_margin1, col_center, col_margin2 = st.columns([1, 2, 1])
                with col_center:
                    col_driver1, col_driver2 = st.columns(2)
                    with col_driver1:
                        driver1 = team_drivers[0]
                        name1 = f"{driver1[3]} {driver1[4]}"
                                            
                        st.image(load_url_driver_image(driver1[3], driver1[4], selected_id), width=120)
                        driver_info = data["df_career_stats"][data["df_career_stats"]["Abbreviation"] == driver1[0]]
                        st.button(name1, on_click=select_driver, args=(driver_info,), key=f"btn_{name1}", width=200)
                    
                    if len(team_drivers) > 1:
                        with col_driver2:
                            driver2 = team_drivers[1]
                            name2 = f"{driver2[3]} {driver2[4]}"
                                                    
                            st.image(load_url_driver_image(driver2[3], driver2[4], selected_id), width=120)
                            driver_info = data["df_career_stats"][data["df_career_stats"]["Abbreviation"] == driver2[0]]
                            st.button(name2, on_click=select_driver, args=(driver_info,), key=f"btn_{name2}", width=200)
            else:
                st.warning(f"Nenhum piloto encontrado para a equipe '{selected_name}'.")

    st.markdown("---")
    st.subheader("Previous Grid Drivers Information (2026 not deployed yet)")
    driver_selected = st.session_state.get("driver_selected")

    if driver_selected is not None:
        for i, column in enumerate(driver_selected):
                st.markdown(f"**{column}**: {driver_selected[column].values[0]}")
    


dashboard_deploy()