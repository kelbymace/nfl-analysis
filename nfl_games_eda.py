import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os


file_path = ''
file = 'nfl_games.csv'

df = pd.read_csv(os.path.join(file_path, file))

print(df.info())
print(df.head())

# Check for missing values
print("Missing Values:\n")
print(df.isnull().sum())


# Summary statistics
print(df.describe())


