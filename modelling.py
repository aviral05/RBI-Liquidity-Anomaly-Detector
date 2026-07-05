import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest

merged = pd.read_csv('rbi_liquidity_merged.csv', parse_dates=['date'])
window = 30

merged['msf_share_roll_mean'] = merged['msf_share'].rolling(window=window, min_periods=10).mean()
merged['msf_share_roll_std'] = merged['msf_share'].rolling(window=window, min_periods=10).std()
merged['msf_share_zscore'] = (merged['msf_share'] - merged['msf_share_roll_mean']) / merged['msf_share_roll_std']

def pct_days_elevated(series, window, threshold=0.3, min_obs=3):
    def calc(x):
        valid = x[~np.isnan(x)]
        if len(valid) < min_obs:
            return np.nan
        return (valid > threshold).sum() / len(valid)
    return series.rolling(window=window, min_periods=1).apply(calc, raw=True)

merged['msf_share_persistence'] = pct_days_elevated(merged['msf_share'], window=10, threshold=0.3, min_obs=3)

# Surplus parking feature
merged['surplus_roll_mean'] = merged['total_surplus_parking'].rolling(window=window, min_periods=10).mean()
merged['surplus_roll_std'] = merged['total_surplus_parking'].rolling(window=window, min_periods=10).std()
merged['surplus_parking_zscore'] = (merged['total_surplus_parking'] - merged['surplus_roll_mean']) / merged['surplus_roll_std']
merged['surplus_parking_zscore'] = -merged['surplus_parking_zscore']

features = ['msf_share', 'bid_to_cover_combined', 'msf_share_persistence', 'surplus_parking_zscore']
model_df = merged[['date'] + features].copy()

model_df['features_available'] = model_df[features].notna().sum(axis=1)
model_df = model_df[model_df['features_available'] >= 3].copy()

for feat in features:
    model_df[feat] = model_df[feat].fillna(model_df[feat].median())

iso = IsolationForest(contamination=0.05, random_state=42)
model_df['iso_score'] = iso.fit_predict(model_df[features])
model_df['iso_anomaly_score'] = -iso.decision_function(model_df[features])

model_df['msf_zscore_pctile'] = model_df['msf_share'].rank(pct=True) * 100
model_df['iso_score_pctile'] = model_df['iso_anomaly_score'].rank(pct=True) * 100
model_df['persistence_pctile'] = model_df['msf_share_persistence'].rank(pct=True) * 100

model_df['stress_score'] = (
    model_df['msf_zscore_pctile'] +
    model_df['iso_score_pctile'] +
    model_df['persistence_pctile']
) / 3

model_df[['date', 'stress_score']].to_csv('rbi_stress_scores.csv', index=False)

