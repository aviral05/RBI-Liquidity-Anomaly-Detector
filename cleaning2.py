import pandas as pd

def load_auction_data():
    df2 = pd.read_excel('RepoRate.xlsx', sheet_name=0, header=None)
    data = df2.iloc[6:10751, 1:].reset_index(drop=True)

    data.columns = [
        'date', 'period_days_fixed_repo',
        'fixed_repo_bids_recv_num', 'fixed_repo_bids_recv_amt',
        'fixed_repo_bids_acc_num', 'fixed_repo_bids_acc_amt', 'fixed_repo_cutoff',
        'fixed_rrepo_bids_recv_num', 'fixed_rrepo_bids_recv_amt',
        'fixed_rrepo_bids_acc_num', 'fixed_rrepo_bids_acc_amt', 'fixed_rrepo_cutoff',
        'period_days_var_repo',
        'var_repo_bids_recv_num', 'var_repo_bids_recv_amt',
        'var_repo_bids_acc_num', 'var_repo_bids_acc_amt', 'var_repo_cutoff',
        'period_days_var_rrepo',
        'var_rrepo_bids_recv_num', 'var_rrepo_bids_recv_amt',
        'var_rrepo_bids_acc_num', 'var_rrepo_bids_acc_amt', 'var_rrepo_cutoff'
    ]

    data['date'] = pd.to_datetime(data['date'], errors='coerce')
    data = data[data['date'].notna()].reset_index(drop=True)
    data = data.sort_values('date').reset_index(drop=True)

    numeric_cols = [c for c in data.columns if c != 'date']
    for col in numeric_cols:
        data[col] = data[col].replace('-', pd.NA)
        data[col] = pd.to_numeric(data[col], errors='coerce')

    data = data[data['date'] >= '2012-11-01'].reset_index(drop=True)
    data['total_bids_recv'] = data[['fixed_repo_bids_recv_amt', 'var_repo_bids_recv_amt']].sum(axis=1, skipna=True)
    data['total_bids_acc'] = data[['fixed_repo_bids_acc_amt', 'var_repo_bids_acc_amt']].sum(axis=1, skipna=True)

    data['bid_to_cover_combined'] = data['total_bids_recv'] / data['total_bids_acc']
    data.loc[data['bid_to_cover_combined'] < 1.0, 'bid_to_cover_combined'] = pd.NA

    return data
