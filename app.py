import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
st.cache_data.clear()

st.set_page_config(page_title="RBI Liquidity Anomaly Detector", layout="wide")

@st.cache_data
def load_data():
    data = pd.read_csv('rbi_dashboard_data.csv', parse_dates=['date'])
    merged = pd.read_csv('rbi_liquidity_merged.csv', parse_dates=['date'])
    scores = pd.read_csv('rbi_stress_scores.csv', parse_dates=['date'])
    return data, merged, scores

data, merged, scores = load_data()

st.title("RBI Liquidity Anomaly Detecting System")
st.write(f"Data range: {data['date'].min().date()} to {data['date'].max().date()}")

st.caption(
    "Note: the stress score is only computed on days RBI conducted repo/reverse-repo operations. "
    "During periods of ultra-loose monetary policy, banks had less need to participate in these auctions, "
    "so the data is genuinely sparse in some stretches - This is a reflection of reduced activity, not missing data."
)

fig = px.scatter(data, x='date', y='stress_score', title='Daily Liquidity Stress Score', opacity=0.6)
fig.update_traces(marker=dict(size=4))
st.plotly_chart(fig, use_container_width=True)

st.subheader("Yearly Stress Overview")
yearly_data = data.copy()
yearly_data['year'] = yearly_data['date'].dt.year
yearly = yearly_data.groupby('year').agg(
    pct_days_elevated=('stress_score', lambda x: (x > 70).mean() * 100),
    max_stress_score=('stress_score', 'max'),
    total_days=('stress_score', 'count')
).reset_index()
yearly = yearly[yearly['total_days'] >= 30].reset_index(drop=True)

fig_yearly = px.bar(yearly, x='year', y='pct_days_elevated', title='% of Days with Elevated Stress, by Year',
                     hover_data=['max_stress_score', 'total_days'])
fig_yearly.update_xaxes(range=[2011.5, 2026.5])
st.plotly_chart(fig_yearly, use_container_width=True)

st.subheader("Crisis Deep Dive: COVID-19 (Feb–Apr 2020)")
st.caption("Raw signals shown with full coverage; stress score shown only where the composite model could evaluate all three inputs simultaneously with gaps real, not a display error.")

merged_covid = merged[(merged['date'] >= '2020-02-01') & (merged['date'] <= '2020-04-15')].copy()
scores_covid = scores[(scores['date'] >= '2020-02-01') & (scores['date'] <= '2020-04-15')]
merged_covid = pd.merge(merged_covid, scores_covid, on='date', how='left')

global_min = merged['bid_to_cover_combined'].min()
global_max = merged['bid_to_cover_combined'].max()
merged_covid['msf_share_scaled'] = merged_covid['msf_share'] * 100
merged_covid['bid_to_cover_scaled'] = (merged_covid['bid_to_cover_combined'] - global_min) / (global_max - global_min) * 100

fig_covid = go.Figure()
for col, name in [('msf_share_scaled', 'MSF Share (scaled)'),
                    ('bid_to_cover_scaled', 'Bid-to-Cover (scaled)'),
                    ('stress_score', 'Stress Score')]:
    fig_covid.add_trace(go.Scatter(x=merged_covid['date'], y=merged_covid[col], mode='lines+markers', name=name, connectgaps=True))

fig_covid.update_layout(title='COVID Liquidity Stress: Underlying Signals')
st.plotly_chart(fig_covid, use_container_width=True)

st.subheader("Validated Crisis Summary")

crisis_summary = pd.DataFrame([
    {
        "Crisis": "2013 Taper Tantrum",
        "Period": "Jul 2013 – Sep 2013",
        "Peak Stress Score": data[(data['date'] >= '2013-07-26') & (data['date'] <= '2013-09-30')]['stress_score'].max(),
        "Signature": "Liquidity shortage — sustained MSF reliance",
    },
    {
        "Crisis": "2017 NPA / PCA Disruption",
        "Period": "Jan 2017 – Dec 2017",
        "Peak Stress Score": data[(data['date'] >= '2017-01-01') & (data['date'] <= '2017-12-31')]['stress_score'].max(),
        "Signature": "Liquidity paralysis — ~4x surplus parking vs. calm-year baseline",
    },
    {
        "Crisis": "2019 NBFC/Shadow Banking Crisis",
        "Period": "Oct 2019 – Dec 2019",
        "Peak Stress Score": data[(data['date'] >= '2019-10-01') & (data['date'] <= '2019-12-31')]['stress_score'].max(),
        "Signature": "Liquidity shortage — sustained MSF reliance",
    },
    {
        "Crisis": "COVID-19 Onset",
        "Period": "Feb 2020 – Mar 2020",
        "Peak Stress Score": data[(data['date'] >= '2020-02-01') & (data['date'] <= '2020-03-31')]['stress_score'].max(),
        "Signature": "Auction competition spike, not MSF-driven",
    },
])

st.dataframe(crisis_summary, use_container_width=True, hide_index=True)

