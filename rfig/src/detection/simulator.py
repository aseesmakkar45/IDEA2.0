import networkx as nx
import random

class FraudSimulator:
    """
    Dedicated engine to orchestrate and export step-by-step visual simulations
    of distinct fraud typologies operating within the live Identity Graph.
    """
    def __init__(self, graph: nx.DiGraph):
        self.graph = graph
        self.accounts = [n for n, d in self.graph.nodes(data=True) if d.get('entity_type') == 'account']

    def simulate_case_1(self):
        # Case 1: Layering (Split -> Route -> Merge)
        # Simulate Rs 100000 flow
        if len(self.accounts) < 5: return []
        
        src = random.choice(self.accounts)
        dest = random.choice(self.accounts)
        layers = random.sample([a for a in self.accounts if a not in [src, dest]], 3)
        
        steps = []
        # Step 1: Split
        for l in layers:
            steps.append({"source": src, "target": l, "amount": 333333, "action": "SPLIT"})
        # Step 2: Route & Merge
        for l in layers:
            steps.append({"source": l, "target": dest, "amount": 320000, "action": "MERGE"})
            
        return {"case": "Layering", "description": "₹1,000,000 enters system, splits 3 ways, routes, and merges.", "steps": steps}

    def simulate_case_2(self):
        # Case 2: Mule Account Hub (Funneling)
        if len(self.accounts) < 6: return []
        
        mule = random.choice(self.accounts)
        sources = random.sample([a for a in self.accounts if a != mule], 4)
        dest = random.choice([a for a in self.accounts if a not in sources + [mule]])
        
        steps = []
        # Funnel in
        for s in sources:
            steps.append({"source": s, "target": mule, "amount": random.randint(5000, 20000), "action": "FUNNEL_IN"})
        # Aggregate out
        steps.append({"source": mule, "target": dest, "amount": 60000, "action": "AGGREGATE_OUT"})
            
        return {"case": "Mule Hub", "description": "Multiple sources funnel funds into a mule account, which cascades entirely to a foreign destination.", "steps": steps}

    def simulate_case_3(self):
        # Case 3: Circular Laundering
        if len(self.accounts) < 5: return []
        
        loop = random.sample(self.accounts, 4)
        steps = []
        amount = 500000
        for i in range(len(loop)):
            s = loop[i]
            t = loop[(i + 1) % len(loop)]
            amount = int(amount * 0.98) # Slight shaving for fees
            steps.append({"source": s, "target": t, "amount": amount, "action": "CIRCULAR_TRANSFER"})
            
        return {"case": "Circular Loop", "description": "High-value funds routed through a continuous chain to obfuscate the origin.", "steps": steps}
