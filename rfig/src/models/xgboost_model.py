import pandas as pd
import xgboost as xgb
import os
import json
import joblib

class XGBoostFraudEngine:
    def __init__(self, model_path=None):
        self.features = ['amount', 'velocity_score', 'geo_anomaly_score', 'spending_deviation_score', 'time_since_last_transaction']
        self.model = None
        self.model_path = model_path
        
        if model_path and os.path.exists(model_path):
            self.load_model()
            
    def train(self, df_train):
        print(f"Training XGBoost Model on {len(df_train)} rows...")
        
        X = df_train[self.features]
        y = df_train['is_fraud']
        
        # XGBoost parameters for binary classification (optimized for precision)
        params = {
            'objective': 'binary:logistic',
            'eval_metric': 'auc',
            'max_depth': 6,
            'learning_rate': 0.1,
            'scale_pos_weight': max(1, (len(y) - sum(y)) / max(sum(y), 1)) # handle extreme imbalance
        }
        
        dtrain = xgb.DMatrix(X, label=y)
        self.model = xgb.train(params, dtrain, num_boost_round=100)
        
        print("Model trained successfully.")
        
        if self.model_path:
            self.save_model()
            
    def predict(self, df_eval):
        if not self.model:
            raise Exception("Model not trained or loaded.")
            
        X = df_eval[self.features]
        dtest = xgb.DMatrix(X)
        probs = self.model.predict(dtest)
        return probs
        
    def save_model(self):
        if self.model and self.model_path:
            # We can use joblib for full object or booster.save_model for raw model
            joblib.dump(self.model, self.model_path)
            print(f"XGBoost model saved to {self.model_path}")
            
    def load_model(self):
        if self.model_path and os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
            print(f"XGBoost loaded from {self.model_path}")

if __name__ == '__main__':
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(script_dir))
    
    train_csv = os.path.join(project_root, 'data', 'train.csv')
    model_out = os.path.join(project_root, 'data', 'xgb_model.pkl')
    
    if os.path.exists(train_csv):
        engine = XGBoostFraudEngine(model_path=model_out)
        
        # Load sample just to train (to save memory)
        df = pd.read_csv(train_csv)
        engine.train(df)
    else:
        print("train.csv not found! Run dataset_loader.py first.")
