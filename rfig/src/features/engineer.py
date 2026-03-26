import networkx as nx
import pandas as pd
import numpy as np
from src.graph.builder import GraphBuilder

class FeatureEngineer:
    def __init__(self, graph: nx.DiGraph, data: pd.DataFrame):
        self.graph = graph
        self.data = data
        self.node_features = pd.DataFrame(index=list(self.graph.nodes()))
        self.graph_features = {}

    def compute_node_features(self):
        print("Computing node features...")
        
        # Centralities
        print(" - Degree Centrality")
        degree_cen = nx.degree_centrality(self.graph)
        self.node_features['degree_centrality'] = pd.Series(degree_cen)
        
        print(" - PageRank")
        try:
            pagerank = nx.pagerank(self.graph, weight='weight')
            self.node_features['pagerank'] = pd.Series(pagerank)
        except Exception:
            self.node_features['pagerank'] = 0.0

        print(" - Betweenness Centrality (approximated)")
        # Approximating k for speed on large graphs
        k_val = min(100, len(self.graph.nodes()))
        betweenness = nx.betweenness_centrality(self.graph, k=k_val)
        self.node_features['betweenness_centrality'] = pd.Series(betweenness)
        
        print(" - Clustering Coefficient")
        # Clustering coeff works on undirected normally, utilizing DiGraph variation
        clustering = nx.clustering(self.graph)
        self.node_features['clustering_coefficient'] = pd.Series(clustering)

        print(" - Transaction Velocity & In/Out Ratio")
        # Inflow / Outflow
        in_degree = dict(self.graph.in_degree(weight='weight'))
        out_degree = dict(self.graph.out_degree(weight='weight'))
        
        self.node_features['inflow_weight'] = pd.Series(in_degree)
        self.node_features['outflow_weight'] = pd.Series(out_degree)
        self.node_features['in_out_ratio'] = (self.node_features['inflow_weight'] / (self.node_features['outflow_weight'] + 1e-5)).fillna(0)
        
        # Transaction Velocity (Handle transactions if present, else 0)
        tx_counts = pd.Series(dtype=float)
        if 'transactions' in getattr(self, 'data_dict', {}) and not self.data_dict['transactions'].empty:
            tx_data = self.data_dict['transactions']
            tx_counts = tx_data['sender'].value_counts().add(tx_data['receiver'].value_counts(), fill_value=0)
        
        self.node_features['transaction_velocity'] = tx_counts.fillna(0)
        
        # Fill NA
        self.node_features.fillna(0, inplace=True)
        return self.node_features

    def compute_graph_features(self):
        print("Computing graph features...")
        try:
            comp = list(nx.weakly_connected_components(self.graph))
            self.graph_features['connected_components'] = len(comp)
        except:
            self.graph_features['connected_components'] = 0
        
        self.graph_features['density'] = nx.density(self.graph)
        
        try:
            try:
                cycles = list(nx.simple_cycles(self.graph, length_bound=5))
            except TypeError:
                all_cycles = list(nx.simple_cycles(self.graph))
                cycles = [c for c in all_cycles if len(c) <= 5][:200]
            self.graph_features['num_cycles_approx'] = len(cycles)
        except Exception:
            self.graph_features['num_cycles_approx'] = 0
            
        return self.graph_features

if __name__ == "__main__":
    from src.data_generation.generator import DataGenerator
    df = DataGenerator(100, 500).generate()
    builder = GraphBuilder(df)
    g = builder.build_graph()
    eng = FeatureEngineer(g, df)
    nodes_df = eng.compute_node_features()
    graph_f = eng.compute_graph_features()
    print("Graph Features:", graph_f)
    print("Node Features sample:\n", nodes_df.head())
