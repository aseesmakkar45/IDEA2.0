# R-FIG Pipeline Architecture

The R-FIG system utilizes a highly modular, decoupled architecture separating heavy batch learning from sub-millisecond stream processing.

## 1. The Supervised Pipeline (Admin Engine)

When an analyst accesses the **Admin Engine** and clicks through the initialization pipeline, they are instructing the backend to digest the 80% data split (`data/train.csv`).

### A. Graph Topology Forging (`src/graph/builder.py`)
R-FIG parses millions of tabular rows and converts them into an $N$-Dimensional Multi-Partite Graph using `NetworkX`.  
**Nodes Include:** `Account`, `IP_Address`, `Device_Hash`, `Merchant`.  
**Edges Include:** `Transacted_With`, `Logged_In_From`, `Owns_Device`.

### B. Feature Engine (`src/features/engineer.py`)
From the forged graph, empirical scalars are isolated:
*   **Degree Centrality:** Is this account suddenly acting as a funnel/mule for 50 other accounts?
*   **PageRank / Eigenvector:** How "close" is this account to known bad actors in the graph geometry?

### C. The XGBoost Core (`src/models/xgboost_model.py`)
The pipeline loads empirical fraud labels (`is_fraud`). We balance the extreme class imbalance using `scale_pos_weight`. The XGBoost Classifier trains on:
*   Standard transaction metrics (`amount`, `geo_anomaly_score`, `velocity_score`).
*   Graph metrics derived from the topology map.

The resulting artifact is saved offline (`xgb_model.pkl`) to avoid retraining.

---

## 2. The Real-Time Streaming Gateway (Command Center)

The true power of R-FIG is its streaming engine which processes transactions instantly without database locks.

### A. Empirical Streamer (`src/streaming/streamer.py`)
Running on an `asyncio` background loop, this engine reads the 20% holdout (`test_stream.csv`). It yields transactions sequentially (simulating a live API gateway ingestion of 20 tx/sec).

### B. Hybrid Decision Engine (`src/streaming/decision_engine.py`)
For every $T_x$ evaluated:
1.  **Tabular Conversion:** The $T_x$ JSON is mapped to a fast Pandas Dataframe.
2.  **Inference:** `xgboost.predict_proba()` is called.
3.  **Heuristic Overrides:** Extremely high transaction velocity instantly defaults to `BLOCK` regardless of the ML confidence, ensuring a "circuit breaker" fail-safe.
4.  **Instant Verdict:** The system returns `ALLOW`, `FLAG`, or `BLOCK` enriched with mathematical latency profiling and SHAP-like feature importances.
