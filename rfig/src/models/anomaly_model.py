import pandas as pd
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

import warnings
warnings.filterwarnings("ignore")

class AnomalyDetectionModel:
    def __init__(self, contamination=0.05):
        self.model = IsolationForest(
            n_estimators=100, 
            contamination=contamination, 
            random_state=42
        )
        self.scaler = StandardScaler()

    def train_and_predict(self, features_df: pd.DataFrame, embeddings_df: pd.DataFrame):
        print("Training Isolation Forest on graph features and embeddings...")
        
        # Merge features and embeddings
        combined_df = features_df.join(embeddings_df, how='inner')
        combined_df.fillna(0, inplace=True)
        
        # Scale
        X_scaled = self.scaler.fit_transform(combined_df)
        
        # Train
        self.model.fit(X_scaled)
        
        # Predict (-1 is anomaly, 1 is normal)
        preds = self.model.predict(X_scaled)
        
        # Scores (lower is more anomalous, we convert to higher is riskier: -score)
        scores = self.model.decision_function(X_scaled)
        
        results = pd.DataFrame({
            'node': combined_df.index,
            'is_anomaly': [1 if p == -1 else 0 for p in preds],
            'risk_score': -scores  # Inverting so higher means more risk
        }).set_index('node')
        
        # Normalize risk score between 0 and 100 for easier UI interpretation
        min_score = results['risk_score'].min()
        max_score = results['risk_score'].max()
        results['normalized_risk'] = ((results['risk_score'] - min_score) / (max_score - min_score)) * 100
        
        print(f"Detected {results['is_anomaly'].sum()} anomalies out of {len(results)} nodes.")
        return results, combined_df

if __name__ == "__main__":
    from src.data_generation.generator import DataGenerator
    from src.graph.builder import GraphBuilder
    from src.features.engineer import FeatureEngineer
    from src.embeddings.node2vec import EmbeddingsModel
    
    df = DataGenerator(200, 800).generate()
    g = GraphBuilder(df).build_graph()
    eng = FeatureEngineer(g, df)
    nodes_df = eng.compute_node_features()
    
    emb_model = EmbeddingsModel(g, dimensions=16, workers=1)
    emb_df = emb_model.get_embeddings_df()
    
    model = AnomalyDetectionModel()
    results, combined = model.train_and_predict(nodes_df, emb_df)
    print("Anomaly Results sample:\n", results.head())
