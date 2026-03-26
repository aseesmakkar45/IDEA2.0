import asyncio
import random
from datetime import datetime

class NPCIGatewayMock:
    """
    Mock SDK for National Payments Corporation of India (NPCI) UPI/IMPS Switch.
    In a real environment, this connects via ISO 8583 or secure REST over a VPN.
    """
    @staticmethod
    async def verify_vpa(vpa_id: str):
        # Simulate network latency
        await asyncio.sleep(random.uniform(0.1, 0.4))
        is_valid = random.random() > 0.05
        return {
            "status": "SUCCESS" if is_valid else "FAILED",
            "vpa": vpa_id,
            "merchant_verified": random.random() > 0.5,
            "risk_score": random.randint(1, 100),
            "timestamp": datetime.now().isoformat()
        }

    @staticmethod
    async def freeze_account(account_id: str, reason: str):
        await asyncio.sleep(random.uniform(0.2, 0.6))
        return {
            "action": "ACCOUNT_FROZEN",
            "target": account_id,
            "npci_reference": f"NPCI_FRZ_{random.randint(100000, 999999)}",
            "reason": reason,
            "status": "EXECUTED"
        }

class RBICentralRegistryMock:
    """
    Mock SDK for Reserve Bank of India (RBI) Central Fraud Registry (CFR).
    """
    @staticmethod
    async def report_fraud(entity_id: str, confidence: float, evidence: list):
        await asyncio.sleep(random.uniform(0.3, 0.8))
        return {
            "rbi_ack_number": f"CFR_{datetime.now().strftime('%Y%m%d')}_{random.randint(1000,9999)}",
            "entity_id": entity_id,
            "recorded_confidence": confidence,
            "status": "LOGGED_IN_REGISTRY",
            "disseminated_to_banks": True
        }
        
    @staticmethod
    async def check_aml_watchlist(entity_id: str):
        await asyncio.sleep(random.uniform(0.1, 0.3))
        is_flagged = random.random() > 0.85
        return {
            "entity": entity_id,
            "aml_flag": is_flagged,
            "watchlist_tier": "HIGH" if is_flagged else "NONE"
        }
