# R-FIG API Reference

The backend utilizes **FastAPI**, serving lightning-fast streaming and administrative endpoints over `http://localhost:8000`.

---

## Streaming Endpoints (Real-Time Grid)

### `POST /simulate-stream`
Starts the background `asyncio` streamer loop. Converts the server from an idle state into a live intelligence gateway feeding from `test_stream.csv`.
*   **Returns:** `{"status": "STREAMING_STARTED", "rate": 20}`

### `POST /stop-stream`
Halts the async `_stream_loop()`.
*   **Returns:** `{"status": "STREAMING_STOPPED", "total_processed": 1420}`

### `GET /live-feed?limit=50`
Polled by the React UI every 1.5 seconds. Retrieves the latest $N$ fully scored transactions.
*   **Returns:** A list of enriched transaction objects. 
```json
[
  {
    "tx_id": "TX_4921",
    "bank_id": "RFIG_NODE",
    "sender": "ACC_1192",
    "amount": 4200.0,
    "decision": "BLOCK",
    "risk_score": 0.82,
    "latency_ms": 12.4
  }
]
```

### `GET /stream-status`
Retrieves live KPIs.
*   **Returns:** `{"allow": 500, "flag": 12, "block": 3, "total": 515, "avg_latency_ms": 11.2, "is_running": true}`

---

## Admin Engine Endpoints (Batch Pipeline)

### `POST /generate-data`
(Legacy/Initial) Triggers structural generation.
### `POST /build-graph`
Consumes `train.csv` to build the `NetworkX` identity graph topology.
### `POST /extract-features`
Executes spatial Node2Vec and centrality engineering.
### `POST /train-model`
Trains the XGBoost supervised fraud engine using `is_fraud` labels. Replaces the globally loaded model hot-swapped seamlessly. Output returns critical threat counts.
