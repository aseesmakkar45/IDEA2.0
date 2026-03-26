import networkx as nx
from node2vec import Node2Vec
import pandas as pd

import warnings
warnings.filterwarnings("ignore")

class EmbeddingsModel:
    def __init__(self, graph: nx.DiGraph, dimensions=32, walk_length=8, num_walks=10, workers=1):
        self.graph = graph
        self.dimensions = dimensions
        self.walk_length = walk_length
        self.num_walks = num_walks
        self.workers = workers
        self.model = None

    def generate_embeddings(self):
        print(f"Generating Node2Vec embeddings (dim={self.dimensions}, walks={self.num_walks})...")
        
        try:
            node2vec = Node2Vec(
                self.graph, 
                dimensions=self.dimensions, 
                walk_length=self.walk_length, 
                num_walks=self.num_walks, 
                workers=self.workers,
                quiet=True
            )
            
            self.model = node2vec.fit(window=10, min_count=1, batch_words=4)
            
            embeddings = {}
            for node in self.graph.nodes():
                embeddings[node] = self.model.wv[node]
                
            print("Embeddings generated successfully.")
            return embeddings
        except Exception as e:
            print(f"Node2Vec failed ({e}), using random fallback embeddings.")
            import numpy as np
            self.model = None
            return {node: np.random.randn(self.dimensions) for node in self.graph.nodes()}
        
    def get_embeddings_df(self):
        embeddings = self.generate_embeddings()
            
        embeddings_list = []
        for node in self.graph.nodes():
            emb = embeddings[node]
            row = {'node': node}
            for i in range(self.dimensions):
                row[f'emb_{i}'] = float(emb[i])
            embeddings_list.append(row)
            
        return pd.DataFrame(embeddings_list).set_index('node')

if __name__ == "__main__":
    from src.data_generation.generator import DataGenerator
    from src.graph.builder import GraphBuilder
    
    df = DataGenerator(100, 300).generate()
    g = GraphBuilder(df).build_graph()
    
    emb_model = EmbeddingsModel(g, dimensions=16, workers=1)
    df_embs = emb_model.get_embeddings_df()
    print("Embeddings sample:\n", df_embs.head())
