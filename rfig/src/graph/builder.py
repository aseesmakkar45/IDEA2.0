import networkx as nx
import pandas as pd

class GraphBuilder:
    def __init__(self, data_dict: dict):
        self.data_dict = data_dict
        self.graph = nx.DiGraph()

    def build_graph(self):
        print("Building unified identity graph...")
        # 1. Accounts
        if "accounts" in self.data_dict:
            for _, row in self.data_dict["accounts"].iterrows():
                self.graph.add_node(row['account_id'], entity_type='account', risk_category=row['risk_category'])
                
        # Registry mapping
        registry_map = {}
        if "registry" in self.data_dict:
            for _, row in self.data_dict["registry"].iterrows():
                registry_map[row['account_id']] = row['previous_flags']
                
        for node, data in self.graph.nodes(data=True):
            if data.get('entity_type') == 'account':
                data['previous_flags'] = registry_map.get(node, 0)

        # 2. Telecom
        if "telecom" in self.data_dict:
            for _, row in self.data_dict["telecom"].iterrows():
                self.graph.add_node(row['phone_number'], entity_type='phone', sim_risk=row['sim_risk_score'])
                self.graph.add_edge(row['account_id'], row['phone_number'], edge_type='OWNS_PHONE', weight=1.0)

        # 3. Devices
        if "devices" in self.data_dict:
            for _, row in self.data_dict["devices"].iterrows():
                self.graph.add_node(row['device_id'], entity_type='device', ip=row.get('ip_address', ''), dev_risk=row['device_risk'])
                self.graph.add_edge(row['account_id'], row['device_id'], edge_type='USES_DEVICE', weight=1.0)

        # 4. Transactions
        tx_df = self.data_dict.get("transactions", pd.DataFrame())
        if not tx_df.empty:
            edge_data = tx_df.groupby(['sender', 'receiver']).agg(
                total_amount=('amount', 'sum'),
                frequency=('transaction_id', 'count'),
                mean_amount=('amount', 'mean'),
                timestamps=('timestamp', list)
            ).reset_index()

            for _, row in edge_data.iterrows():
                self.graph.add_edge(
                    row['sender'],
                    row['receiver'],
                    edge_type='TRANSACTS',
                    weight=row['total_amount'],
                    amount=row['total_amount'],
                    frequency=row['frequency'],
                    mean_amount=row['mean_amount'],
                    timestamps=[str(t) for t in row['timestamps']]
                )
                
        print(f"Unified Graph built: {self.graph.number_of_nodes()} nodes, {self.graph.number_of_edges()} edges.")
        return self.graph

    def get_node_labels(self):
        tx_df = self.data_dict.get("transactions", pd.DataFrame())
        if tx_df.empty: return {}
        
        fraud_accounts = set(tx_df[tx_df['label'] == 1]['sender']).union(
            set(tx_df[tx_df['label'] == 1]['receiver'])
        )
        labels = {}
        for node, data in self.graph.nodes(data=True):
            if data.get('entity_type') == 'account':
                labels[node] = 1 if node in fraud_accounts else 0
            else:
                labels[node] = 0
        return labels
