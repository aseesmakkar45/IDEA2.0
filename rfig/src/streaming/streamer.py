"""
Real-Time Transaction Streamer for R-FIG v3.0
Generates transactions continuously in a background async task,
pushes them through the Decision Engine, and stores results for the live feed.
"""
import asyncio
import time
import os
import pandas as pd
from datetime import datetime
from src.streaming.decision_engine import DecisionEngine

class TransactionStreamer:
    def __init__(self, decision_engine: DecisionEngine, test_csv_path=None, rate_per_sec=20):
        self.engine = decision_engine
        self.rate = rate_per_sec
        self.running = False
        self.tx_count = 0
        self.decisions_log = []
        self.max_log = 200
        self.stats = {"allow": 0, "flag": 0, "block": 0, "total": 0, "avg_latency_ms": 0}
        self._latencies = []
        
        if test_csv_path is None:
            script_dir = os.path.dirname(os.path.abspath(__file__))
            test_csv_path = os.path.join(os.path.dirname(os.path.dirname(script_dir)), 'data', 'test_stream.csv')
        self.test_csv_path = test_csv_path
        self._stream_generator = None
    
    def _load_stream(self):
        """Generator that reads test_stream.csv in chunks to avoid memory issues."""
        while self.running:
            try:
                for chunk in pd.read_csv(self.test_csv_path, chunksize=5000):
                    if not self.running: break
                    for _, row in chunk.iterrows():
                        if not self.running: break
                        tx = row.to_dict()
                        # Map keys to what decision engine expects if necessary
                        tx["tx_id"] = tx.get("transaction_id", f"TX_{self.tx_count}")
                        tx["bank_id"] = "RFIG_NODE" # Placeholder
                        tx["receiver_bank"] = "RFIG_NODE"
                        tx["is_injected_fraud"] = bool(tx.get("is_fraud", 0) == 1)
                        yield tx
            except FileNotFoundError:
                print("test_stream.csv not found! Stream will hang.")
                yield {}

    async def _stream_loop(self):
        """Background async loop pulling real transactions from dataset 2."""
        self._stream_generator = self._load_stream()
        
        while self.running:
            try:
                tx = next(self._stream_generator)
                if not tx:
                    await asyncio.sleep(1)
                    continue
            except StopIteration:
                self._stream_generator = self._load_stream() # Loop back if we run out
                continue
                
            # Run decision engine
            t0 = time.perf_counter()
            result = self.engine.evaluate(tx)
            latency = (time.perf_counter() - t0) * 1000  # ms
            
            result["latency_ms"] = round(latency, 2)
            self._latencies.append(latency)
            if len(self._latencies) > 100:
                self._latencies = self._latencies[-100:]
            
            # Update stats
            self.tx_count += 1
            self.stats["total"] = self.tx_count
            self.stats[result["decision"].lower()] += 1
            self.stats["avg_latency_ms"] = round(sum(self._latencies) / len(self._latencies), 2)
            
            # Append to log
            self.decisions_log.append(result)
            if len(self.decisions_log) > self.max_log:
                self.decisions_log = self.decisions_log[-self.max_log:]
            
            # Rate control
            await asyncio.sleep(1.0 / self.rate)
    
    def start(self):
        if not self.running:
            self.running = True
            asyncio.create_task(self._stream_loop())
            return {"status": "STREAMING_STARTED", "rate": self.rate}
        return {"status": "ALREADY_RUNNING"}
    
    def stop(self):
        self.running = False
        return {"status": "STREAMING_STOPPED", "total_processed": self.tx_count}
    
    def get_live_feed(self, limit=50):
        return list(reversed(self.decisions_log[-limit:]))
    
    def get_stats(self):
        return {**self.stats, "is_running": self.running, "rate_per_sec": self.rate}
