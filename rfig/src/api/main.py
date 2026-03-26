from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import os
import networkx as nx
import pandas as pd

from src.data_generation.generator import DataGenerator
from src.graph.builder import GraphBuilder
from src.features.engineer import FeatureEngineer
from src.embeddings.node2vec import EmbeddingsModel
from src.models.xgboost_model import XGBoostFraudEngine
from src.detection.patterns import PatternDetector
from src.detection.simulator import FraudSimulator
from src.explainability.explainer import ExplainabilityEngine
from src.data_generation.loader import ExternalDatasetLoader
from src.api.gateways import NPCIGatewayMock, RBICentralRegistryMock
from src.streaming.banks import BankSimulator
from src.streaming.banks import BankSimulator
from src.streaming.decision_engine import DecisionEngine
from src.streaming.streamer import TransactionStreamer

app = FastAPI(title="R-FIG API", description="Rashtriya Fraud Intelligence Grid")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- STREAMING GLOBALS ---
bank_sim = BankSimulator(accounts_per_bank=300)
xgb_engine_global = XGBoostFraudEngine(model_path="data/xgb_model.pkl")
decision_engine = DecisionEngine(xgb_engine=xgb_engine_global)
streamer = TransactionStreamer(decision_engine, rate_per_sec=20)

class PipelineState:
    data_dict = {}
    graph = None
    features_df = None
    embeddings_df = None
    results_df = None
    combined_df = None
    xgb_engine = None
    patterns = []
    explainer = None
    
    @classmethod
    def reset(cls):
        cls.data_dict = {}
        cls.graph = None
        cls.features_df = None
        cls.embeddings_df = None
        cls.results_df = None
        cls.combined_df = None
        cls.patterns = []
        cls.explainer = None

class GenerateParams(BaseModel):
    num_accounts: int = 1500
    num_transactions: int = 8000

@app.post("/generate-data")
def generate_data(params: GenerateParams):
    generator = DataGenerator(params.num_accounts, params.num_transactions)
    PipelineState.data_dict = generator.generate()
    
    fraud_tx = PipelineState.data_dict["transactions"]
    fraud_count = len(fraud_tx[fraud_tx['label'] == 1])
    
    return {
        "message": "Multi-Database Intelligence Grid generated successfully.",
        "nodes": len(PipelineState.data_dict["accounts"]),
        "transactions": len(fraud_tx),
        "anomalous_flags": fraud_count
    }

@app.post("/build-graph")
def build_graph():
    if not PipelineState.data_dict:
        raise HTTPException(status_code=400, detail="Data not found. Execute generation phase first.")
            
    builder = GraphBuilder(PipelineState.data_dict)
    PipelineState.graph = builder.build_graph()
    
    return {
        "message": "Unified Identity Graph forged.",
        "nodes": PipelineState.graph.number_of_nodes(),
        "edges": PipelineState.graph.number_of_edges()
    }

@app.post("/extract-features")
def extract_features():
    if PipelineState.graph is None:
        raise HTTPException(status_code=400, detail="Graph missing.")
    
    try:
        eng = FeatureEngineer(PipelineState.graph, PipelineState.data_dict.get("transactions", pd.DataFrame()))
        eng.data_dict = PipelineState.data_dict
        PipelineState.features_df = eng.compute_node_features()
        graph_f = eng.compute_graph_features()
        
        emb_model = EmbeddingsModel(PipelineState.graph, dimensions=16)
        PipelineState.embeddings_df = emb_model.get_embeddings_df()
        
        detector = PatternDetector(PipelineState.graph)
        PipelineState.patterns = detector.run_all()
        
        return {
            "message": "Topological Features Extracted.",
            "metrics": graph_f,
            "explicit_patterns": len(PipelineState.patterns)
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {
            "message": f"Feature extraction completed with warnings: {str(e)}",
            "metrics": {},
            "explicit_patterns": 0
        }

@app.post("/train-model")
def train_model():
    """Step 4: Train XGBoost and detect threats."""
    import os
    import pandas as pd
    
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(script_dir))
    train_csv = os.path.join(project_root, 'data', 'train.csv')
    
    if not os.path.exists(train_csv):
        return {"error": "Train dataset not found. Please re-run Ingest Pipeline."}
        
    df = pd.read_csv(train_csv)
    
    PipelineState.xgb_engine = XGBoostFraudEngine(model_path="data/xgb_model.pkl")
    PipelineState.xgb_engine.train(df)
    
    # Update Decision engine state with newly trained xgb_engine
    decision_engine.update_state(xgb_engine=PipelineState.xgb_engine)
    
    threat_count = int(sum(df.get('is_fraud', [0])))
    return {
        "message": "XGBoost Supervised Engine Operational.",
        "accounts_scored": len(df),
        "critical_threats": threat_count
    }

@app.get("/get-graph-data")
def get_graph_data(limit: int = 500):
    if PipelineState.graph is None: return {"nodes": [], "edges": []}
    
    if PipelineState.results_df is not None:
        riskiest = PipelineState.results_df.sort_values(by='risk_score', ascending=False).head(limit).index.tolist()
        # Ensure we add phones/devices connected to these risky accounts
        extended_nodes = set(riskiest)
        for r in riskiest:
            for neighbor in PipelineState.graph.neighbors(r):
                if PipelineState.graph.nodes[neighbor].get('entity_type') != 'account':
                    extended_nodes.add(neighbor)
        subgraph = PipelineState.graph.subgraph(extended_nodes)
    else:
        subgraph = PipelineState.graph
        
    nodes_data, edges_data = [], []
    for n, data in subgraph.nodes(data=True):
        risk = float(PipelineState.results_df.loc[n, 'normalized_risk']) if PipelineState.results_df is not None and n in PipelineState.results_df.index else 0.0
        is_anom = int(PipelineState.results_df.loc[n, 'is_anomaly']) if PipelineState.results_df is not None and n in PipelineState.results_df.index else 0
        nodes_data.append({
            "id": n,
            "entity": data.get('entity_type', 'account'),
            "risk_category": data.get('risk_category', 'UNKNOWN'),
            "risk_score": risk,
            "is_anomaly": is_anom
        })
        
    for u, v, data in subgraph.edges(data=True):
        edges_data.append({
            "source": u, "target": v,
            "edge_type": data.get('edge_type', 'TRANSACTS'),
            "weight": float(data.get('weight', 1.0))
        })
        
    return {"nodes": nodes_data, "edges": edges_data}

@app.get("/simulate-fraud/{case_id}")
def simulate_fraud(case_id: int):
    if PipelineState.graph is None: raise HTTPException(status_code=400, detail="Grid Offline")
    sim = FraudSimulator(PipelineState.graph)
    if case_id == 1: return sim.simulate_case_1()
    elif case_id == 2: return sim.simulate_case_2()
    elif case_id == 3: return sim.simulate_case_3()
    else: raise HTTPException(status_code=404, detail="Scenario Unknown")

@app.get("/detect-patterns")
def detect_patterns():
    return {"patterns": PipelineState.patterns}

@app.get("/explain/{node_id}")
def explain(node_id: str):
    if PipelineState.explainer is None: return {"error": "AI Engine Offline"}
    if node_id not in PipelineState.results_df.index: return {"error": "Target entity not scored"}
    risk = float(PipelineState.results_df.loc[node_id, 'normalized_risk'])
    return PipelineState.explainer.explain_node(node_id, risk)

@app.get("/get-network/{account}")
def get_network(account: str):
    if PipelineState.graph is None or account not in PipelineState.graph: return {"nodes": [], "edges": []}
    
    nodes = set([account])
    for n in PipelineState.graph.neighbors(account):
        nodes.add(n)
        for nn in PipelineState.graph.neighbors(n): nodes.add(nn)
        
    for n in list(PipelineState.graph.predecessors(account)):
        nodes.add(n)
        
    subgraph = PipelineState.graph.subgraph(nodes)
    nodes_data = [{"id": n, "entity": d.get("entity_type", "account")} for n, d in subgraph.nodes(data=True)]
    edges_data = [{"source": u, "target": v, "edge_type": d.get("edge_type", "TRANSACTS")} for u, v, d in subgraph.edges(data=True)]
    
    return {"nodes": nodes_data, "edges": edges_data}

@app.get("/get-db-table/{name}")
def get_db_table(name: str):
    if name not in PipelineState.data_dict: return []
    df = PipelineState.data_dict[name].head(100) # Pagination mock
    return df.to_dict(orient="records")

@app.post("/load-external-data")
def load_external(params: dict):
    path = params.get("path", "dataset 2/financial_fraud_detection_dataset.csv")
    loader = ExternalDatasetLoader(path, sample_size=15000)
    PipelineState.data_dict = loader.load()
    return {"message": "External Real-World CSV Database Synced successfully.", "records": 15000}

@app.post("/gateway/npci/freeze/{account_id}")
async def npci_freeze(account_id: str):
    return await NPCIGatewayMock.freeze_account(account_id, "Algorithmic R-FIG Intercept - Immediate Action")

@app.post("/gateway/rbi/report/{entity_id}")
async def rbi_report(entity_id: str):
    return await RBICentralRegistryMock.report_fraud(entity_id, 0.99, [])

# ============== STREAMING ENDPOINTS ==============

class IngestTx(BaseModel):
    bank_id: str = ""
    sender_account: str
    receiver_account: str
    amount: float
    device_id: str = ""
    phone_number: str = ""

@app.post("/ingest-transaction")
def ingest_transaction(tx: IngestTx):
    """Accept a single transaction from any bank, evaluate, return verdict."""
    import uuid
    from datetime import datetime
    tx_dict = {
        "tx_id": str(uuid.uuid4())[:12],
        "bank_id": tx.bank_id or bank_sim.get_bank_for_account(tx.sender_account),
        "sender_account": tx.sender_account,
        "receiver_account": tx.receiver_account,
        "receiver_bank": bank_sim.get_bank_for_account(tx.receiver_account),
        "amount": tx.amount,
        "timestamp": datetime.now().isoformat(),
        "is_injected_fraud": False
    }
    # Incremental graph update
    if PipelineState.graph is not None:
        PipelineState.graph.add_edge(tx.sender_account, tx.receiver_account, weight=tx.amount, edge_type='TRANSACTS')
    result = decision_engine.evaluate(tx_dict)
    streamer.decisions_log.append(result)
    return result

@app.post("/simulate-stream")
async def simulate_stream():
    """Start the background async transaction stream."""
    return streamer.start()

@app.post("/stop-stream")
def stop_stream():
    """Stop the background stream."""
    return streamer.stop()

@app.get("/live-feed")
def live_feed(limit: int = 50):
    """Return the most recent transactions + decisions for the live ticker."""
    return streamer.get_live_feed(limit)

@app.get("/stream-status")
def stream_status():
    """Return streaming stats: tx count, decisions breakdown, latency."""
    return streamer.get_stats()

@app.get("/banks")
def get_banks():
    """Return information about all connected virtual banks."""
    return bank_sim.get_bank_info()

# --- SERVE FRONTEND ---
app.mount("/static", StaticFiles(directory="frontend_cra/build/static"), name="static")
@app.get("/")
def serve_index(): return FileResponse("frontend_cra/build/index.html")
@app.get("/{full_path:path}")
def serve_spa(full_path: str):
    path = os.path.join("frontend_cra/build", full_path)
    if os.path.isfile(path): return FileResponse(path)
    return FileResponse("frontend_cra/build/index.html")
