import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

np.random.seed(42)
random.seed(42)

n = 5000

contract_types = [
    'Supply Agreement', 'Service Contract', 'Lease Agreement',
    'Construction Contract', 'Consulting Agreement', 'Licensing Agreement',
    'Partnership Agreement', 'Employment Contract', 'Insurance Contract',
    'Loan Agreement'
]

party_types = ['Vendor', 'Customer', 'Partner', 'Contractor', 'Government']
regions = ['North America', 'Europe', 'Asia Pacific', 'Latin America', 'Middle East', 'Africa']
jurisdictions = ['Civil Law', 'Common Law', 'Religious Law', 'Customary Law', 'Mixed']

data = {
    'contract_id': [f'CTR-{i:05d}' for i in range(1, n + 1)],
    'contract_type': [random.choice(contract_types) for _ in range(n)],
    'contract_value': np.round(np.random.lognormal(mean=12.5, sigma=1.2, size=n), 2),
    'payment_delay': np.random.poisson(lam=15, size=n).clip(0, 180),
    'breach_history': np.random.choice(['Yes', 'No'], size=n, p=[0.25, 0.75]),
    'contract_duration': np.random.randint(30, 1095, size=n),
    'party_type': [random.choice(party_types) for _ in range(n)],
    'region': [random.choice(regions) for _ in range(n)],
    'jurisdiction': [random.choice(jurisdictions) for _ in range(n)],
    'start_date': [
        (datetime(2020, 1, 1) + timedelta(days=int(np.random.randint(0, 1825)))).strftime('%Y-%m-%d')
        for _ in range(n)
    ]
}

df = pd.DataFrame(data)

high_val_threshold = np.percentile(df['contract_value'], 75)
high_delay_threshold = 60

def assign_risk(row):
    score = 0
    if row['contract_value'] > high_val_threshold:
        score += 2
    if row['payment_delay'] > high_delay_threshold:
        score += 3
    elif row['payment_delay'] > 30:
        score += 1
    if row['breach_history'] == 'Yes':
        score += 3
    if row['contract_duration'] > 730:
        score += 1
    if score >= 5:
        return 'High'
    elif score >= 2:
        return 'Medium'
    return 'Low'

df['risk_category'] = df.apply(assign_risk, axis=1)

def assign_dispute(row):
    if row['risk_category'] == 'High':
        prob = 0.65
    elif row['risk_category'] == 'Medium':
        prob = 0.25
    else:
        prob = 0.05
    return 'Yes' if np.random.random() < prob else 'No'

df['dispute_status'] = df.apply(assign_dispute, axis=1)

df['end_date'] = df.apply(
    lambda r: (datetime.strptime(r['start_date'], '%Y-%m-%d') + timedelta(days=int(r['contract_duration']))).strftime('%Y-%m-%d'),
    axis=1
)

cols = ['contract_id', 'contract_type', 'contract_value', 'payment_delay',
        'breach_history', 'dispute_status', 'risk_category', 'contract_duration',
        'party_type', 'region', 'jurisdiction', 'start_date', 'end_date']
df = df[cols]

raw_path = r'C:\Users\Harsh Bagha\OneDrive\Desktop\Work & Projects\New DataAnalystics Projects\Project 1\contract-dispute-risk-analytics\data\raw\contract_disputes_raw.csv'
df.to_csv(raw_path, index=False)
print(f"Raw data saved: {raw_path}")
print(f"Shape: {df.shape}")
print(f"Columns: {list(df.columns)}")
print(f"\nDispute distribution:\n{df['dispute_status'].value_counts()}")
print(f"\nRisk category distribution:\n{df['risk_category'].value_counts()}")
print(f"\nAverage contract value: ${df['contract_value'].mean():,.2f}")
print(f"Average payment delay: {df['payment_delay'].mean():.1f} days")
print(f"Dispute rate: {df['dispute_status'].value_counts(normalize=True)['Yes']*100:.1f}%")
