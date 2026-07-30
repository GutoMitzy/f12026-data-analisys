from data.f1data import load_data_driver, load_data_track, check_data
from resources.driver_colors import driver_colors
from resources.compound_colors import compound_colors

import matplotlib.pyplot as plt
from matplotlib.widgets import Slider
import seaborn as sns
import plotly.express as px
import pandas as pd
import numpy as np

def race_pace_analysis_track(df, track_name):
    try:
        df_filtered = df.copy()
        df_filtered['time'] = pd.to_numeric(df_filtered['time'], errors='coerce')
        df_filtered = df_filtered.dropna(subset=['time', 'drv', 'compound'])

        plt.style.use("dark_background")
        fig, ax = plt.subplots(figsize=(15, 10))
        
        fig.patch.set_facecolor("#1e1e1e")
        ax.set_facecolor("#1e1e1e")

        sns.violinplot(
            df_filtered,
            x='drv',
            y="time",
            hue="drv",
            width=0.5,
            inner=None,
            density_norm="area",
            cut=2,
            palette=driver_colors,
            legend=False
        )
            
        sns.swarmplot(
            df_filtered,
            x='drv',
            y='time',
            hue="compound",
            palette=compound_colors,
            hue_order=["SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET"],
            linewidth=0,
            size=3.5,
        )

        ax.set_xlabel(None)
        ax.set_ylabel("Tempo de Volta (s)")
        ax.tick_params(colors="#ffffff", which='both')

        auto_bottom, auto_top = ax.get_ylim()
        padding = 20
        ax.set_ylim(bottom=auto_bottom - padding, top=auto_top + padding)

        plt.title(f"{track_name} Grand Prix - Distribuição de Tempo de Volta")
        sns.despine(left=True, bottom=True)

        plt.tight_layout()
        plt.show()
    except Exception as e:
        print(f"Error loading data: {e}")


def race_positions(df, track_name):
    try:
        df = clear_none(df, "pos")

        team_count = {}

        for driver, data in df.groupby("drv"):
            data = data.sort_values("lap")

            color = driver_colors.get(driver)
            team_count[color] = team_count.get(color, 0) + 1

            plt.plot(
                data["lap"],
                data["pos"],
                color=color,
                linestyle="-" if team_count[color] == 1 else "--",
                linewidth=2,
                label=driver
            )

        plt.gca().invert_yaxis()
        plt.yticks(range(1, df["pos"].max() + 1))
        plt.xlabel("Volta")
        plt.ylabel("Posição")
        plt.title(f"Evolução das posições - {track_name} Grand Prix")
        plt.grid(alpha=0.3)
        plt.legend(ncol=2, fontsize=8)

        plt.tight_layout()
        plt.show()

    except Exception as e:
        print(f"Error loading data: {e}")
        return

def clear_none(df, col):
    df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=[col]).copy()
    df[col] = df[col].astype(int)
    return df

def correlation_wTT_time(df, driver_name, track_name):
    try:
        df_filtered = df[df["drv"] == driver_name].copy()
        df_filtered = clear_none(df_filtered, "time")

        columns = ["wTT", "time"]
        correlacao = df_filtered[columns].corr()
            
        sns.heatmap(
            correlacao,
            annot=True,
            cmap="coolwarm",
            fmt=".2f"
        )
        
        plt.title(f"Temperatura da Pista vs Tempo de Volta - {driver_name} - {track_name} Grand Prix")
        plt.tight_layout()
        plt.show()
    except Exception as e:
        print(f"Error calculating correlation: {e}")

def strategy_map(df, track_name):
    columns = ['drv', 'stint', 'compound', 'lap']
    stints = df[columns].copy()

    drivers = df[['drv']].copy()
    drivers = drivers.drop_duplicates().reset_index(drop=True)

    stints = stints.groupby(['drv', 'stint', 'compound'])
    stints = stints.count().reset_index()
    stints = stints.rename(columns={"lap":"stintlength"})

    fig, ax = plt.subplots(figsize=(5, 10))
    for driver in drivers["drv"]:
        driver_stints = stints.loc[stints["drv"] == driver]
        previous_stint_end = 0

        for idx, row in driver_stints.iterrows():
            compound_color = compound_colors.get(row["compound"])

            plt.barh(
                y=driver,
                width=row["stintlength"],
                left=previous_stint_end,
                color=compound_color,
                edgecolor="black",
                fill=True
            )

            previous_stint_end += row["stintlength"]

    ax.invert_yaxis()
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['left'].set_visible(False)
    plt.title(f"Estratégias de Pit Stop - {track_name} Grand Prix")
    plt.xlabel("Número da Volta")
    plt.tight_layout()
    plt.show()

def dashboard_config(driver_name, track_name):
    df_track = load_data_track(track_name)
    df_driver = load_data_driver(driver_name, track_name)

    #race_analysis_driver(df_driver, "NOR", "Australian")
    race_pace_analysis_track(df_track, "Australian")
    #race_positions(df_track, "Australian")
    #correlation_wTT_time(df_track, driver_name, track_name)
    #strategy_map(df_track, track_name)

dashboard_config("NOR", "British")