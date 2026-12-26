import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

print("Starting data generation...")

num_rows = 1_000_000
states = ['Karnataka', 'Telangana', 'Maharashtra', 'Tamil Nadu', 'Delhi', 'Uttar Pradesh']
auth_modes = ['Fingerprint', 'Iris', 'OTP', 'Demographic']
statuses = ['Success', 'Failure']

start_date = datetime(2026, 12, 1)

data = {
    'transaction_id': [f'TXN_{i:07d}' for i in range(num_rows)],
    'timestamp': [start_date + timedelta(seconds=random.randint(0, 86400 * 10)) for _ in range(num_rows)],
    'state': np.random.choice(states, num_rows, p=[0.25, 0.20, 0.20, 0.15, 0.10, 0.10]),
    'auth_mode': np.random.choice(auth_modes, num_rows, p=[0.50, 0.15, 0.25, 0.10]),
    'device_id': [f'DEV_{random.randint(1000, 5000)}' for _ in range(num_rows)],
    'status': np.random.choice(statuses, num_rows, p=[0.92, 0.08]),
    'error_code': np.random.choice([None, 'ERR_300_BIOMETRIC', 'ERR_400_OTP', 'ERR_999_TIMEOUT'], num_rows, p=[0.92, 0.04, 0.02, 0.02])
}

df = pd.DataFrame(data)

# Inject dirty data: 5,000 duplicate rows and 1% missing device_ids
duplicates = df.sample(5000)
df = pd.concat([df, duplicates], ignore_index=True)
df.loc[df.sample(frac=0.01).index, 'device_id'] = None

df.to_csv('data/raw_auth_logs.csv', index=False)
print(f"Success! Generated data/raw_auth_logs.csv with {len(df)} rows.")
