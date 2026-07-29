from data.races import load_races_data
from data.teams import load_teams_data

def get_data():
    races_df = load_races_data()
    teams_df = load_teams_data()
    return races_df, teams_df

races_df, teams_df = get_data()
