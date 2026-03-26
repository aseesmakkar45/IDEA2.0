import pandas as pd
import numpy as np
import random
import os
from datetime import datetime, timedelta

class ExternalDatasetLoader:
    def __init__(self, csv_path: str, sample_size: int = 15000):
        self.csv_path = csv_path
        self.sample_size = sample_size
        
    def load(self):
        if not os.path.exists(self.csv_path):
            raise FileNotFoundError(f"External Dataset missing at {self.csv_path}")
            
        print(f"Ingesting top {self.sample_size} records from {self.csv_path}...")
        df = pd.read_csv(self.csv_path, nrows=self.sample_size)
        
        # 1. Map Transactions
        tx_df = pd.DataFrame()
        tx_df['id'] = df['transaction_id']
        tx_df['sender'] = df['sender_account']
        tx_df['receiver'] = df['receiver_account']
        tx_df['amount'] = df['amount']
        tx_df['timestamp'] = pd.to_datetime(df['timestamp'])
        tx_df['label'] = df['is_fraud'].astype(int)
        
        # Pull all unique accounts
        unique_accounts = list(set(df['sender_account'].unique().tolist() + df['receiver_account'].unique().tolist()))
        
        # 2. Extract Device Topology
        devices_df = pd.DataFrame()
        devices_df['account_id'] = df['sender_account']
        devices_df['device_id'] = df['device_hash']
        devices_df['ip_address'] = df['ip_address']
        devices_df['device_type'] = df['device_used']
        devices_df['is_trusted'] = np.where(df['is_fraud'], False, True)
        devices_df = devices_df.drop_duplicates(subset=['account_id', 'device_id'])
        
        # 3. Synthesize Missing Accounts Demographics
        accounts = []
        for acc in unique_accounts:
            accounts.append({
                "account_id": acc,
                "customer_id": f"CUST_{str(random.randint(1000, 99999)).zfill(5)}",
                "name": f"Entity_{acc[-4:]}",
                "account_type": random.choices(["SAVINGS", "CURRENT", "CORPORATE"], weights=[0.7, 0.2, 0.1])[0],
                "balance": round(random.uniform(500, 500000), 2),
                "risk_category": "LOW"
            })
        acc_df = pd.DataFrame(accounts)
        
        # 4. Synthesize Missing Telecom Matrix
        telecoms = []
        for _, row in acc_df.iterrows():
            if random.random() > 0.3:
                telecoms.append({
                    "customer_id": row['customer_id'],
                    "phone_number": f"+91-{random.randint(6000000000, 9999999999)}",
                    "provider": random.choice(["Airtel", "Jio", "Vi", "BSNL"]),
                    "trust_score": random.randint(30, 100)
                })
        tel_df = pd.DataFrame(telecoms)
        
        # 5. Synthesize Missing National Registry Matrix
        bad_actors = tx_df[tx_df['label'] == 1]['sender'].unique().tolist()
        registry = []
        for actor in bad_actors:
            if random.random() > 0.5:
                registry.append({
                    "entity_id": actor,
                    "entity_type": "ACCOUNT",
                    "reported_date": (datetime.now() - timedelta(days=random.randint(1, 300))).strftime("%Y-%m-%d"),
                    "reason": "Suspicious Activity (External Upload Marker)",
                    "severity": "HIGH"
                })
        reg_df = pd.DataFrame(registry)
        
        return {
            "transactions": tx_df,
            "accounts": acc_df,
            "telecom": tel_df,
            "devices": devices_df,
            "registry": reg_df
        }
