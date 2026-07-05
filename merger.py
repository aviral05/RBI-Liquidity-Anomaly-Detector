import pandas as pd
from cleaning import load_liquidity_ops
from cleaning2 import load_auction_data

df1 = load_liquidity_ops()
df2 = load_auction_data()

df_file1 = df1[['date', 'msf_share', 'total_repo', 'msf', 'total_surplus_parking']]
df_file2 = df2[['date', 'bid_to_cover_combined', 'total_bids_recv', 'total_bids_acc']]

df_file2 = df_file2.groupby('date', as_index=False).agg({
    'bid_to_cover_combined': 'max',
    'total_bids_recv': 'max',
    'total_bids_acc': 'max'
})

merged = pd.merge(df_file1, df_file2, on='date', how='outer')
merged = merged.sort_values('date').reset_index(drop=True)
merged.to_csv('rbi_liquidity_merged.csv', index=False)

