import pandas as pd
from typing import Dict, Any

class ExplainabilityEngine:
    """
    Translates raw algorithmic vectors and deterministic pattern matches
    into highly legible forensic reporting outputs for the Intelligence Dashboard.
    """
    def __init__(self, model, features_df: pd.DataFrame, combined_df: pd.DataFrame, patterns: dict):
        self.model = model
        self.features_df = features_df
        self.combined_df = combined_df
        self.patterns = patterns.get('patterns', [])

    def explain_node(self, node_id: str, risk_score: float) -> Dict[str, Any]:
        if node_id not in self.features_df.index:
            return {"error": "Target entity lacks computational vector"}
            
        explanation = {
            "node_id": node_id,
            "risk_score": risk_score,
            "reasons": [],
            "top_features": {},
            "explicit_paths": []
        }
        
        # 1. Structural Pattern Checks (Deterministic)
        for pat in self.patterns:
            if node_id in pat.get("nodes", []):
                explanation["reasons"].append(f"EXPLICIT ALGORITHMIC MATCH: {pat['fraud_type']} (Confidence: {pat['confidence_score']:.2f})")
                explanation["explicit_paths"].extend(pat.get("path", []))

        # 2. Feature Contributions (Statistical Outliers)
        node_features = self.features_df.loc[node_id]
        means = self.features_df.mean()
        stds = self.features_df.std()
        
        z_scores = (node_features - means) / (stds + 1e-9)
        top_anomalous = z_scores[z_scores > 2.0].sort_values(ascending=False).head(3)
        
        for feat, z in top_anomalous.items():
            explanation["top_features"][feat] = z
            explanation["reasons"].append(f"Statistical Threshold Breach: {feat.replace('_', ' ').title()} is +{z:.1f}σ above national average.")
            
        if not explanation["reasons"]:
            explanation["reasons"].append("Flagged by deep structural embeddings (Node2Vec AI).")
            
        return explanation
