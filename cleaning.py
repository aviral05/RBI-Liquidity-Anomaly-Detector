import pandas as pd
def load_liquidity_ops():
    df = pd.read_excel('LiquidOps.xlsx', sheet_name='Report 1', header=None, skiprows=8)
    df.columns = ['blank', 'date','repo', 'reverse_repo', 'var_repo', 'var_reverse_repo', 'msf', 'sdf', 'slf', 'omo_sale', 'omo_purchase',
                'mss', 'ltro', 'tltro', 'sltro', 'special_reverse_repo', 'slf_mf', 'sls', 'net_injection']
    df = df.drop(columns=['blank'])

    cols_to_clean = ['repo', 'reverse_repo', 'var_repo', 'var_reverse_repo', 'msf', 'sdf']

    for col in cols_to_clean:
        df[col] = df[col].replace('-', pd.NA)
        df[col] = pd.to_numeric(df[col], errors='coerce')


    df['total_repo'] = df[['repo','var_repo']].sum(axis=1, skipna=True)
    df['total_reverse_repo'] = df[['reverse_repo', 'var_reverse_repo']].sum(axis=1, skipna=True)
    df['total_surplus_parking'] = df['total_reverse_repo'] + df['sdf'].fillna(0)
    df['total_laf_borrowing'] = df['total_repo'] + df['msf']

    auction_happened = df['repo'].notna() | df['var_repo'].notna()
    df['msf_share'] = df['msf'] / df['total_laf_borrowing']
    df.loc[~auction_happened, 'msf_share'] = pd.NA
   
    return df