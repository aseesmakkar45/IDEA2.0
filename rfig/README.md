# R-FIG (Rashtriya Fraud Intelligence Grid) v4.0

![R-FIG Banner](https://img.shields.io/badge/Status-Production%20Ready-success) ![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![React](https://img.shields.io/badge/React-Vite%2FCRA-61dafb) ![XGBoost](https://img.shields.io/badge/Machine%20Learning-XGBoost-orange)

**R-FIG** is a real-time, nationwide financial intelligence zero-trust architecture. It shifts fraud detection from *post-incident investigation* to **instant, pre-transaction interception**.

By combining heavy geographical topology mapping (Node2Vec, Centrality) with blazing fast supervised Machine Learning (XGBoost), R-FIG can process thousands of cross-bank transactions per second and issue `ALLOW`, `FLAG`, or `BLOCK` verdicts in under 20 milliseconds.

---

## 🌟 Key Features

1. **Real-Time Cross-Bank Streaming:** Simulates a live unified banking switch across 5 major virtual banks (SBI, HDFC, ICICI, PNB, AXIS).
2. **Supervised ML (XGBoost):** Trained specifically on real-world `dataset 2`, looking for empirical patterns like velocity spikes, geo-anomalies, and abnormal lognormal amounts.
3. **Graph Intelligence Network:** N-hop ego network mapping. Fraud isn't just an account; it's a web of connected IPs, Devices, and Phone Numbers.
4. **Instant Command Center:** A React-powered Mission Control featuring a live pulsing websocket-style feed of transactions and their instantaneous AI verdicts.

---

## 🏗 System Architecture

The project consists of a Python FastAPI backend acting as the Intelligence API Gateway, and a React Single Page Application (SPA) frontend.

* **Backend:** `FastAPI`, `Uvicorn`, `NetworkX`, `Pandas`, `XGBoost`.
* **Frontend:** `React 18`, `Lucide Icons`, `Tailwind CSS`, `Vis.js` (for Graphing).
* **Streaming Engine:** Python `asyncio` for non-blocking sub-20ms latency tracking.

> **For deep technical details, please refer to [ARCHITECTURE.md](ARCHITECTURE.md)**.

---

## 🚀 Quick Start (Local Deployment)

### 1. Environment Setup

```bash
# Clone the repository
git clone https://github.com/your-org/rfig.git
cd rfig

# Create the Conda environment
conda create -n rfig_env python=3.10
conda activate rfig_env

# Install Backend Dependencies
pip install -r requirements.txt
pip install xgboost scikit-learn
```

### 2. Dataset Preparation (Required for v4.0)

Place your 800MB `financial_fraud_detection_dataset.csv` inside `rfig/dataset 2/`. Then, split the dataset into an 80% offline training cache and a 20% empirical streaming buffer:

```bash
python src/data_generation/dataset_loader.py
```
*(This generates `data/train.csv` and `data/test_stream.csv`)*.

### 3. Running the Intelligence Gateway (Backend)

```bash
uvicorn src.api.main:app --port 8000 --reload
```

### 4. Running the Command Center UI (Frontend)

Open a new terminal:
```bash
cd frontend_cra
npm install
npm run start
```
*Navigate to `http://localhost:3000` (or `http://localhost:8000` if using the Dockerized build).*

---

## 🐳 Docker Deployment (Production)

To deploy the entire stack as a single microservice (using the pre-compiled `frontend_cra/build` folder):

```bash
docker-compose up --build -d
```
The unified portal will be instantly accessible at `http://localhost:8000`.

---

## 📖 API Reference

Looking to integrate your own micro-bank into R-FIG?
See the **[API_REFERENCE.md](API_REFERENCE.md)** for our ingestion scaling rules and WebSocket/REST endpoints.
