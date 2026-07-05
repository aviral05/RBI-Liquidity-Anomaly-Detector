import pandas as pd

merged = pd.read_csv('rbi_liquidity_merged.csv', parse_dates=['date'])
scores = pd.read_csv('rbi_stress_scores.csv', parse_dates=['date'])

dashboard_data = pd.merge(merged, scores, on='date', how='inner')
dashboard_data = dashboard_data.sort_values('date').reset_index(drop=True)

dashboard_data.to_csv('rbi_dashboard_data.csv', index=False)
print(dashboard_data.shape)
print(dashboard_data.columns.tolist())
