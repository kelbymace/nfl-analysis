"""
Created 11/13/2025

@author: Kelby Mace

"""


import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
from utility import Team, Season


file_path = ''
file = 'nfl_games.csv'

df = pd.read_csv(os.path.join(file_path, file))

# Add better home/away team columns
df['home_team'] = df.apply(lambda row: row['loser'] if row['game_location'] == '@' else row['winner'], axis=1)
df['away_team'] = df.apply(lambda row: row['winner'] if row['game_location'] == '@' else row['loser'], axis=1)

# Extract team locations
df['home_city'] = df['home_team'].apply(lambda x: ' '.join(x.split(' ')[:-1]) if isinstance(x, str) else x)
df['away_city'] = df['away_team'].apply(lambda x: ' '.join(x.split(' ')[:-1]) if isinstance(x, str) else x)

# Remove team locations from team names
df['loser'] = df['loser'].apply(lambda x: x.split(' ')[-1] if isinstance(x, str) else x)
df['winner'] = df['winner'].apply(lambda x: x.split(' ')[-1] if isinstance(x, str) else x)
df['home_team'] = df['home_team'].apply(lambda x: x.split(' ')[-1] if isinstance(x, str) else x)
df['away_team'] = df['away_team'].apply(lambda x: x.split(' ')[-1] if isinstance(x, str) else x)

# Make team names consistent for those that changed mascot (not location)
team_columns = ['loser', 'winner', 'home_team', 'away_team']
team_change_dict = {
    "Redskins": "Commanders"
    }
for column in team_columns:
    df[column] = df[column].apply(lambda x: team_change_dict[x] if x in team_change_dict.keys() else x)

teams_list = df['home_team'].unique().tolist()
teams = []

for t in teams_list:
    team = Team(name=t, location=None)
    teams.append(team)
    # print(team.name)

for team in teams:
    team_df = df[(df['home_team'] == team.name) | (df['away_team'] == team.name)].copy()
    team_df.loc[:, 'win'] = np.where(team_df['winner'] == team.name, 1, 0)
    team_df.loc[:, 'loss'] = np.where(team_df['loser'] == team.name, 1, 0)
    team_df.loc[:, 'home_game'] = np.where(team_df['home_team'] == team.name, 1, 0)
    team_df.loc[:, 'away_game'] = np.where(team_df['away_team'] == team.name, 1, 0)
    team_df.loc[:, 'yards_earned'] = np.where(team_df['winner'] == team.name, team_df['yards_win'], team_df['yards_lose'])
    team_df.loc[:, 'yards_given_up'] = np.where(team_df['winner'] == team.name, team_df['yards_lose'], team_df['yards_win'])
    team_df.loc[:, 'points_scored'] = np.where(team_df['winner'] == team.name, team_df['pts_win'], team_df['pts_lose'])
    team_df.loc[:, 'points_allowed'] = np.where(team_df['winner'] == team.name, team_df['pts_lose'], team_df['pts_win'])
    team_df = team_df.drop(columns=['boxscore_url', 'boxscore_word', 'game_location', 'winner', 'loser', 'yards_win', 'yards_lose', 'pts_win', 'pts_lose', 'home_team', 'away_team'])

    team.record_df = team_df
    team.win_pct = team_df['win'].sum() / len(team_df) if len(team_df) > 0 else 0
    print(f"Win percentage for {team.name}: {team.win_pct:.3f}")

# print(teams[0].record_df.head())




# print(teams)

# print(df.info())
# print(df.head())

# print(df['winner'].value_counts(normalize=True))

# Check for missing values
# print("Missing Values:\n")
# print(df.isnull().sum())


# Summary statistics
# print(df.describe())

# Distribution of points scored by home and away teams
# plt.figure(figsize=(12, 6))
# sns.histplot(df['home_points'], color='blue', label='Home Points', kde=True, stat="density", bins=30)
# sns.histplot(df['away_points'], color='red', label='Away Points', kde=True, stat="density", bins=30)
# plt.title('Distribution of Points Scored by Home and Away Teams')
# plt.xlabel('Points Scored')
# plt.ylabel('Density')
# plt.legend()
# plt.show()

# # Correlation heatmap
# plt.figure(figsize=(10, 8))
# corr = df.corr()
# sns.heatmap(corr, annot=True, fmt=".2f", cmap='coolwarm', square=True)
# plt.title('Correlation Heatmap of NFL Game Statistics')
# plt.show()

# # Boxplot of points scored by home and away teams
# plt.figure(figsize=(10, 6))
# sns.boxplot(data=df[['home_points', 'away_points']])
# plt.title('Boxplot of Points Scored by Home and Away Teams')
# plt.ylabel('Points Scored')
# plt.show()

# # Scatter plot of home points vs away points
# plt.figure(figsize=(8, 6))
# sns.scatterplot(x='home_points', y='away_points', data=df)
# plt.title('Scatter Plot of Home Points vs Away Points')
# plt.xlabel('Home Points')
# plt.ylabel('Away Points')
# plt.show()

# # Time series of total points scored over seasons
# df['total_points'] = df['home_points'] + df['away_points']
# df['game_date'] = pd.to_datetime(df['game_date'])
# df = df.sort_values('game_date')
# plt.figure(figsize=(14, 7))
# sns.lineplot(x='game_date', y='total_points', data=df)
# plt.title('Total Points Scored Over Time')
# plt.xlabel('Game Date')
# plt.ylabel('Total Points Scored')
# plt.show()


# Save csv with new columns
# df.to_csv(os.path.join(file_path, 'nfl_games_added_columns.csv'), index=False)




