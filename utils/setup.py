from resources.driver_colors import driver_colors
from resources.compound_colors import compound_colors

from PIL import Image
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import plotly.express as px
import requests
from io import BytesIO


def clear_none(df, col):
    if df is None or df.empty or col not in df.columns:
        return pd.DataFrame()
    df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=[col]).copy()
    df[col] = df[col].astype(int)
    return df


def race_pace_analysis_track(df, track_name):
    try:
        if df is None or df.empty:
            return None

        required_cols = {'time', 'drv', 'compound'}
        if not required_cols.issubset(df.columns):
            return None

        df_filtered = df.copy()
        df_filtered['time'] = pd.to_numeric(df_filtered['time'], errors='coerce')
        df_filtered = df_filtered.dropna(subset=['time', 'drv', 'compound'])

        if df_filtered.empty:
            return None

        q1 = df_filtered['time'].quantile(0.25)
        q3 = df_filtered['time'].quantile(0.75)
        iqr = q3 - q1

        lower_bound = q1 - 1.5 * iqr
        upper_bound = q3 + 2.5 * iqr

        df_filtered = df_filtered[
            (df_filtered['time'] >= lower_bound) &
            (df_filtered['time'] <= upper_bound)
        ]

        if df_filtered.empty:
            return None

        plt.style.use("dark_background")
        fig, ax = plt.subplots(figsize=(14, 7))

        fig.patch.set_facecolor("#1e1e1e")
        ax.set_facecolor("#1e1e1e")

        sns.violinplot(
            data=df_filtered,
            x='drv',
            y="time",
            hue="drv",
            width=0.7,
            inner=None,
            density_norm="area",
            cut=1,
            palette=driver_colors,
            legend=False,
            alpha=0.4,
            linewidth=1.2,
        )

        sns.stripplot(
            data=df_filtered,
            x='drv',
            y='time',
            hue="compound",
            palette=compound_colors,
            hue_order=["SOFT", "MEDIUM", "HARD", "INTERMEDIATE", "WET"],
            size=5.0,
            linewidth=0.5,
            edgecolor="#1e1e1e",
        )

        ax.set_xlabel(None)
        ax.set_ylabel("Tempo de Volta (s)", fontsize=10, color="#ffffff")
        ax.tick_params(colors="#ffffff", which='both', labelsize=9)

        min_y = df_filtered['time'].min()
        max_y = df_filtered['time'].max()
        ax.set_ylim(bottom=min_y - 2.0, top=max_y + 2.0)

        ax.set_title(f"{track_name} Grand Prix - Distribuição de Tempo de Volta", color="#ffffff", fontsize=12, pad=15)
        sns.despine(left=True, bottom=True)

        ax.legend(title="Compound", bbox_to_anchor=(1.01, 1), loc="upper left", frameon=True)

        plt.tight_layout()
        return fig
    except Exception as e:
        print(f"Error generating race pace chart: {e}")
        return None


def race_positions(df, track_name):
    try:
        if df is None or df.empty or "drv" not in df.columns or "lap" not in df.columns:
            return None

        df = clear_none(df, "pos")

        if df.empty:
            return None

        fig, ax = plt.subplots(figsize=(6, 4.5))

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

        max_pos = df["pos"].max()
        if pd.isna(max_pos):
            plt.close(fig)
            return None

        plt.gca().invert_yaxis()
        plt.yticks(range(1, int(max_pos) + 1))
        plt.xlabel("Volta")
        plt.ylabel("Posição")
        plt.title(f"Evolução das posições - {track_name} Grand Prix")
        plt.grid(alpha=0.3)
        handles, labels = ax.get_legend_handles_labels()
        by_label = dict(zip(labels, handles))

        ordered_handles = []
        ordered_labels = []

        for driver in driver_colors.keys():
            if driver in by_label:
                ordered_labels.append(driver)
                ordered_handles.append(by_label[driver])

        ax.legend(ordered_handles, ordered_labels, ncol=2, fontsize=8)

        plt.tight_layout()
        return fig
    except Exception as e:
        print(f"Error loading data: {e}")
        return None


def strategy_map(df, track_name):
    try:
        columns = ['drv', 'stint', 'compound', 'lap']

        if df is None or df.empty or not set(columns).issubset(df.columns):
            return None

        stints = df[columns].copy()
        stints = stints.dropna(subset=['drv', 'stint', 'compound'])

        if stints.empty:
            return None

        drivers = stints[['drv']].copy()
        drivers = drivers.drop_duplicates().reset_index(drop=True)

        stints = stints.groupby(['drv', 'stint', 'compound'])
        stints = stints.count().reset_index()
        stints = stints.rename(columns={"lap": "stintlength"})

        fig, ax = plt.subplots(figsize=(6, 4.5))
        for driver in drivers["drv"]:
            driver_stints = stints.loc[stints["drv"] == driver]
            previous_stint_end = 0

            for idx, row in driver_stints.iterrows():
                compound_color = compound_colors.get(row["compound"], "#808080")

                plt.barh(
                    y=driver,
                    width=row["stintlength"],
                    left=previous_stint_end,
                    color=compound_color,
                    edgecolor="black",
                    fill=True,
                    height=0.6
                )

                previous_stint_end += row["stintlength"]

        ax.invert_yaxis()
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['left'].set_visible(False)
        ax.grid(visible=False)
        plt.title(f"Estratégias de Pit Stop - {track_name} Grand Prix")
        plt.xlabel("Número da Volta")
        plt.tight_layout()
        return fig
    except Exception as e:
        print(f"Error generating strategy map: {e}")
        return None


def weather_time(df, metric_col, track_name):
    try:
        if df is None or df.empty or metric_col not in df.columns or "lap" not in df.columns:
            return None

        sns.set_theme(style="darkgrid")
        df_track = df.copy()
        df_track[metric_col] = pd.to_numeric(df_track[metric_col], errors="coerce")

        df_track["lap"] = pd.to_numeric(df_track["lap"], errors="coerce")
        df_weather = df_track.groupby("lap")[metric_col].mean().reset_index()
        df_weather = df_weather.dropna(subset=[metric_col])

        if df_weather.empty:
            return None

        fig, ax = plt.subplots(figsize=(3.5, 2.5))

        sns.lineplot(
            data=df_weather,
            x="lap",
            y=metric_col,
            ax=ax,
            linewidth=2.0,
        )

        metric_names = {
            "wTT": "Track Temperature",
            "wAT": "Air Temperature",
            "wH": "Humidity",
            "wP": "Pressure",
            "wWD": "Wind Direction",
            "wWS": "Wind Speed"
        }

        ax.set_title(f"{metric_names.get(metric_col, metric_col)} - {track_name} GP", fontsize=9, pad=6)
        ax.set_xlabel("Volta", fontsize=7)
        ax.set_ylabel(metric_names.get(metric_col, metric_col), fontsize=7)
        ax.tick_params(labelsize=7)

        plt.tight_layout()
        return fig
    except Exception as e:
        print(f"Error generating chart for {metric_col}: {e}")
        return None


def telemetry_race_lap(df, track_name, telemetry_metrics):
    try:
        if df is None or df.empty or telemetry_metrics not in df.columns or "time" not in df.columns:
            return None

        sns.set_theme(style="darkgrid")

        df_telemetry = df.copy()
        df_telemetry[telemetry_metrics] = pd.to_numeric(df_telemetry[telemetry_metrics], errors="coerce")
        df_telemetry["time"] = pd.to_numeric(df_telemetry["time"], errors="coerce")
        df_telemetry = df_telemetry.dropna(subset=[telemetry_metrics, "time"])

        if df_telemetry.empty:
            return None

        fig, ax = plt.subplots(figsize=(9, 2.5))

        if telemetry_metrics == "throttle":
            color="#00FF00"
        elif telemetry_metrics == "brake":
            color="#FF0000"
        elif telemetry_metrics == "speed":
            color="#FFBB00"
        elif telemetry_metrics == "gear":
            color="#006EFF"
        else:
            color="#71BCE1"

        sns.lineplot(
            data=df_telemetry,
            x="time",
            y=telemetry_metrics,
            ax=ax,
            color=color,
            linewidth=2.0,
        )

        ax.set_title(f"{telemetry_metrics} Telemetry- {track_name} GP", fontsize=9, pad=6)
        ax.set_xlabel("Tempo de Volta", fontsize=7)
        ax.tick_params(labelsize=7)

        plt.tight_layout()
        return fig
    except Exception as e:
        print(f"Error generating chart: {e}")
        return None


def globe_map(tracks):
    try:
        if tracks is None or tracks.empty or "abreviation" not in tracks.columns:
            return None

        fig = px.line_geo(
            tracks,
            locations="abreviation",
            projection="orthographic",
            markers=True,
            hover_name="country",
            text="order",
        )

        fig.update_geos(
            showcoastlines=True, coastlinecolor="#444444",
            showland=True, landcolor="#1e222a",
            showocean=True, oceancolor="#0b0e14",
            showcountries=True, countrycolor="#333333",
            bgcolor="#0b0e14",
            domain=dict(x=[0, 0.7], y=[0, 1])
        )

        fig.update_layout(
            width=100,
            height=350,
            paper_bgcolor="#0b0e14",
            plot_bgcolor="#0b0e14",
            margin=dict(l=0, r=0, t=10, b=10, pad=0),
            font=dict(color="#ffffff")
        )

        fig.update_traces(
            line=dict(width=2, color="#FF1801"),
            marker=dict(size=8, color="#FFFFFF"),
            textposition="top center",
            textfont=dict(color="#FFFFFF", size=11)
        )

        return fig
    except Exception as e:
        print(f"Error generating chart: {e}")
        return None


def track_map_image(df_tracks, track_name):
    try:
        if df_tracks is None or df_tracks.empty or not track_name:
            return None

        if "country" not in df_tracks.columns or "image_url" not in df_tracks.columns:
            return None

        linha = df_tracks[df_tracks["country"] == track_name]
        if linha.empty:
            return None

        url_imagem = linha.iloc[0]["image_url"]
        if not url_imagem or pd.isna(url_imagem):
            return None

        response = requests.get(url_imagem, headers={"User-Agent": "Mozilla/5.0"})
        if response.status_code != 200:
            return None

        img = Image.open(BytesIO(response.content)).convert("RGBA")

        return img
    except Exception as e:
        print(f"Erro ao processar imagem da pista: {e}")
        return None

