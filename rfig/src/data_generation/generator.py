import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta
import uuid
import os

class DataGenerator:
    def __init__(self, num_accounts=10000, num_transactions=50000):
        self.num_accounts = num_accounts
        self.num_transactions = num_transactions
        self.accounts = [f"ACC_{i:06d}" for i in range(self.num_accounts)]
        self.transactions = []
        self.accounts_db = []
        self.telecom_db = []
        self.devices_db = []
        self.registry_db = []
        self.start_date = datetime(2023, 1, 1)

    def _random_timestamp(self, days_range=365):
        random_days = random.randrange(days_range)
        random_seconds = random.randrange(86400)
        return self.start_date + timedelta(days=random_days, seconds=random_seconds)

    def generate_base_transactions(self):
        print(f"Generating {self.num_transactions} base transactions...")
        for _ in range(self.num_transactions):
            sender = random.choice(self.accounts)
            receiver = random.choice(self.accounts)
            while receiver == sender:
                receiver = random.choice(self.accounts)
            
            # Realistic skew: most transactions are small, some are large
            amount = round(np.random.lognormal(mean=log_mean, sigma=log_sigma), 2)
            timestamp = self._random_timestamp()
            
            self.transactions.append({
                "transaction_id": str(uuid.uuid4()),
                "sender": sender,
                "receiver": receiver,
                "amount": amount,
                "timestamp": timestamp,
                "label": 0  # 0 for normal
            })

    def inject_circular_loops(self, num_loops=50, loop_size=4):
        print(f"Injecting {num_loops} circular loops...")
        for _ in range(num_loops):
            loop_accounts = random.sample(self.accounts, loop_size)
            base_amount = random.uniform(50000, 500000)
            start_time = self._random_timestamp()
            
            for i in range(loop_size):
                sender = loop_accounts[i]
                receiver = loop_accounts[(i + 1) % loop_size]
                # Slight variation in amount to avoid exact match detection easily
                amount = round(base_amount * random.uniform(0.95, 1.0), 2)
                timestamp = start_time + timedelta(hours=i)
                
                self.transactions.append({
                    "transaction_id": str(uuid.uuid4()),
                    "sender": sender,
                    "receiver": receiver,
                    "amount": amount,
                    "timestamp": timestamp,
                    "label": 1  # 1 for fraud
                })

    def inject_layering(self, num_layering=50, stages=3):
        # Split -> Route -> Merge
        print(f"Injecting {num_layering} layering patterns...")
        for _ in range(num_layering):
            source = random.choice(self.accounts)
            destination = random.choice(self.accounts)
            while destination == source:
                destination = random.choice(self.accounts)
            
            base_amount = random.uniform(100000, 1000000)
            start_time = self._random_timestamp()
            
            # Split stage
            intermediate_accounts = random.sample([a for a in self.accounts if a not in [source, destination]], stages)
            split_amount = round(base_amount / stages, 2)
            
            for i, inter in enumerate(intermediate_accounts):
                # Send from source to intermediate
                self.transactions.append({
                    "transaction_id": str(uuid.uuid4()),
                    "sender": source,
                    "receiver": inter,
                    "amount": split_amount,
                    "timestamp": start_time + timedelta(minutes=random.randint(5, 60)),
                    "label": 1
                })
                # Send from intermediate to destination
                self.transactions.append({
                    "transaction_id": str(uuid.uuid4()),
                    "sender": inter,
                    "receiver": destination,
                    "amount": round(split_amount * random.uniform(0.98, 1.0), 2),
                    "timestamp": start_time + timedelta(hours=random.randint(2, 24)),
                    "label": 1
                })

    def inject_mule_accounts(self, num_mules=20, fan_in=10, fan_out=10):
        print(f"Injecting {num_mules} mule accounts patterns...")
        for _ in range(num_mules):
            mule = random.choice(self.accounts)
            sources = random.sample(self.accounts, fan_in)
            destinations = random.sample(self.accounts, fan_out)
            
            start_time = self._random_timestamp()
            amount_per_source = random.uniform(5000, 20000)
            
            # Fan in
            for src in sources:
                self.transactions.append({
                    "transaction_id": str(uuid.uuid4()),
                    "sender": src,
                    "receiver": mule,
                    "amount": round(amount_per_source, 2),
                    "timestamp": start_time - timedelta(days=random.randint(1, 5)),
                    "label": 1
                })
                
            # Fan out
            amount_per_dest = (amount_per_source * fan_in) / fan_out
            for dest in destinations:
                self.transactions.append({
                    "transaction_id": str(uuid.uuid4()),
                    "sender": mule,
                    "receiver": dest,
                    "amount": round(amount_per_dest * random.uniform(0.95, 1.0), 2),
                    "timestamp": start_time + timedelta(days=random.randint(1, 5)),
                    "label": 1
                })

    def inject_bursts(self, num_bursts=30, burst_size=15):
        print(f"Injecting {num_bursts} burst transactions...")
        for _ in range(num_bursts):
            sender = random.choice(self.accounts)
            receiver = random.choice(self.accounts)
            start_time = self._random_timestamp()
            for i in range(burst_size):
                self.transactions.append({
                    "transaction_id": str(uuid.uuid4()),
                    "sender": sender,
                    "receiver": receiver,
                    "amount": round(random.uniform(100, 500), 2),
                    "timestamp": start_time + timedelta(seconds=i*30),
                    "label": 1
                })

    def generate_auxiliary_databases(self):
        for acc in self.accounts:
            # KYC
            self.accounts_db.append({
                "account_id": acc,
                "pan": f"PAN{random.randint(10000, 99999)}{random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ')}",
                "aadhaar": f"{random.randint(1000, 9999)} {random.randint(1000, 9999)} {random.randint(1000, 9999)}",
                "risk_category": random.choices(["LOW", "MEDIUM", "HIGH"], weights=[0.8, 0.15, 0.05])[0]
            })
            
            # Telecom
            if random.random() > 0.1: # 90% have phones
                self.telecom_db.append({
                    "phone_number": f"+91 {random.randint(6,9)}{random.randint(100000000, 999999999)}",
                    "account_id": acc,
                    "sim_risk_score": round(random.uniform(0, 1), 2)
                })
                
            # Devices
            if random.random() > 0.2: # 80% have devices
                self.devices_db.append({
                    "device_id": f"DEV_{uuid.uuid4().hex[:8].upper()}",
                    "account_id": acc,
                    "ip_address": f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}",
                    "device_risk": round(random.uniform(0, 1), 2)
                })
                
            # Fraud Registry
            if random.random() > 0.98: # 2% are known fraudsters
                self.registry_db.append({
                    "account_id": acc,
                    "previous_flags": random.randint(1, 5),
                    "flag_reason": random.choice(["Suspicious Activity", "Money Laundering", "Mule Account", "Terrorist Financing"])
                })

    def generate(self, output_path="data/synthetic_data.csv"):
        global log_mean, log_sigma
        log_mean = 6.0  # approximate mean around 400
        log_sigma = 1.5
        
        self.generate_auxiliary_databases()
        self.generate_base_transactions()
        self.inject_circular_loops()
        self.inject_layering()
        self.inject_mule_accounts()
        self.inject_bursts()
        
        df_tx = pd.DataFrame(self.transactions).sort_values("timestamp").reset_index(drop=True)
        df_acc = pd.DataFrame(self.accounts_db)
        df_tel = pd.DataFrame(self.telecom_db)
        df_dev = pd.DataFrame(self.devices_db)
        df_reg = pd.DataFrame(self.registry_db)
        
        os.makedirs("data", exist_ok=True)
        df_tx.to_csv("data/transactions.csv", index=False)
        df_acc.to_csv("data/accounts.csv", index=False)
        df_tel.to_csv("data/telecom.csv", index=False)
        df_dev.to_csv("data/devices.csv", index=False)
        df_reg.to_csv("data/registry.csv", index=False)
        
        print(f"Generated complete multi-db synthetic landscape.")
        return {
            "transactions": df_tx,
            "accounts": df_acc,
            "telecom": df_tel,
            "devices": df_dev,
            "registry": df_reg
        }

if __name__ == "__main__":
    generator = DataGenerator()
    generator.generate()
