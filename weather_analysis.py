import pandas as pd
import os
import matplotlib.pyplot as plt
import seaborn as sns
from functools import reduce
import math

folder_path = r"A:\Projects\Weather Analysis\Data"

dfs = []

for filename in os.listdir(folder_path):
    if filename.endswith('.csv'):
        file_path = os.path.join(folder_path, filename)
        df = pd.read_csv(file_path)

        if 'datetime' in df.columns and 'Seattle' in df.columns:
            df_seattle = df[['datetime', 'Seattle']].copy()
            col_name = os.path.splitext(filename)[0]
            df_seattle.rename(columns={'Seattle': col_name}, inplace=True)
            dfs.append(df_seattle)
            print(f"Loaded Seattle data from {filename}")
        else:
            print(f"Skipped {filename}: missing 'datetime' or 'Seattle' columns")

combined_df = reduce(lambda left, right: pd.merge(left, right, on='datetime', how='outer'), dfs)

combined_df['datetime'] = pd.to_datetime(combined_df['datetime'])
combined_df.sort_values('datetime', inplace=True)
combined_df.reset_index(drop=True, inplace=True)

print("\nCombined Data Info:")
print(combined_df.info())
print("\nSummary Statistics:")
print(combined_df.describe())

combined_df.set_index('datetime', inplace=True)
numeric_df = combined_df.select_dtypes(include='number')
numeric_df.fillna(method='ffill', inplace=True)
daily_df = numeric_df.resample('D').mean()

if 'temperature' in daily_df.columns:
    daily_df['temperature'] = (daily_df['temperature'] - 273.15) * 9/5 + 32

print("\nDaily Averages Sample:")
print(daily_df.head())

sns.set(style='whitegrid')

num_plots = len(daily_df.columns)
cols = 2
rows = math.ceil(num_plots / cols)

fig, axes = plt.subplots(rows, cols, figsize=(14, rows * 4), sharex=True)
axes = axes.flatten()

for i, column in enumerate(daily_df.columns):
    ax = axes[i]
    sns.lineplot(data=daily_df, x=daily_df.index, y=column, ax=ax)
    ylabel = 'Temperature (°F)' if column == 'temperature' else column.capitalize()
    ax.set_title(f'Daily Average {ylabel} in Seattle')
    ax.set_xlabel('Date')
    ax.set_ylabel(ylabel)

for j in range(i + 1, len(axes)):
    fig.delaxes(axes[j])

plt.tight_layout()
plt.show()
