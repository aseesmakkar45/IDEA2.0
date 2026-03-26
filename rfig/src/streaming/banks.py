"""
Multi-Bank Simulation Layer for R-FIG v3.0
Partitions the account space into 5 virtual Indian banks,
each with distinct regions, branches, and account pools.
"""
import random

BANKS = [
    {"bank_id": "SBI", "name": "State Bank of India", "color": "#1a5276", "region": "PAN India", "account_prefix": "SBI"},
    {"bank_id": "HDFC", "name": "HDFC Bank", "color": "#1e8449", "region": "West & South", "account_prefix": "HDFC"},
    {"bank_id": "ICICI", "name": "ICICI Bank", "color": "#b03a2e", "region": "North & West", "account_prefix": "ICICI"},
    {"bank_id": "PNB", "name": "Punjab National Bank", "color": "#7d3c98", "region": "North India", "account_prefix": "PNB"},
    {"bank_id": "AXIS", "name": "Axis Bank", "color": "#2e86c1", "region": "Urban Metro", "account_prefix": "AXIS"},
]

class BankSimulator:
    """Manages 5 virtual banks with partitioned account pools."""
    
    def __init__(self, accounts_per_bank=300):
        self.banks = {b["bank_id"]: {**b, "accounts": []} for b in BANKS}
        self.account_to_bank = {}
        self._generate_accounts(accounts_per_bank)
    
    def _generate_accounts(self, per_bank):
        for bank_id, bank in self.banks.items():
            for i in range(per_bank):
                acc_id = f"{bank['account_prefix']}_{i:05d}"
                bank["accounts"].append(acc_id)
                self.account_to_bank[acc_id] = bank_id
    
    def get_random_account(self, bank_id=None):
        if bank_id and bank_id in self.banks:
            return random.choice(self.banks[bank_id]["accounts"])
        all_accounts = list(self.account_to_bank.keys())
        return random.choice(all_accounts)
    
    def get_bank_for_account(self, account_id):
        return self.account_to_bank.get(account_id, "UNKNOWN")
    
    def get_all_accounts(self):
        return list(self.account_to_bank.keys())
    
    def get_bank_info(self):
        return [
            {
                "bank_id": b["bank_id"],
                "name": b["name"],
                "color": b["color"],
                "region": b["region"],
                "total_accounts": len(b["accounts"])
            }
            for b in self.banks.values()
        ]
