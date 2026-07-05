import pandas as pd

scores = pd.read_csv('rbi_stress_scores.csv', parse_dates=['date'])

scores['year'] = scores['date'].dt.year
threshold = 70

yearly = scores.groupby('year').agg(
    pct_days_elevated=('stress_score', lambda x: (x > threshold).mean() * 100),
    max_stress_score=('stress_score', 'max'),
    total_days=('stress_score', 'count')
).reset_index()


