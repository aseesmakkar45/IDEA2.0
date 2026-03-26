import networkx as nx

class PatternDetector:
    """
    Scans the Identity Graph to extract explicit routing topologies,
    supplying exact node-to-node multi-hop paths and algorithmic confidence scores.
    """
    def __init__(self, graph: nx.DiGraph):
        self.graph = graph

    def detect_circular_loops(self, max_length=6):
        results = []
        try:
            try:
                cycles = list(nx.simple_cycles(self.graph, length_bound=max_length))
            except TypeError:
                # Older NetworkX versions don't support length_bound
                all_cycles = list(nx.simple_cycles(self.graph))
                cycles = [c for c in all_cycles if len(c) <= max_length][:200]
            for c in cycles[:100]:  # Cap at 100 for performance
                if all(self.graph.nodes[n].get('entity_type') == 'account' for n in c):
                    path = c + [c[0]]
                    results.append({
                        "fraud_type": "Circular Layering",
                        "nodes": c,
                        "path": path,
                        "confidence_score": 0.98
                    })
        except Exception as e:
            print(f"Cycle detection skipped: {e}")
        return results

    def detect_funnels_and_stars(self, in_threshold=8, out_threshold=8):
        results = []
        for node, data in self.graph.nodes(data=True):
            if data.get('entity_type') != 'account': continue
            
            in_deg = self.graph.in_degree(node)
            out_deg = self.graph.out_degree(node)
            
            # Mule Hub: Takes money from everywhere, sends it to everywhere
            if in_deg >= in_threshold and out_deg >= out_threshold:
                sources = [u for u, v in self.graph.in_edges(node)][:5]
                dests = [v for u, v in self.graph.out_edges(node)][:5]
                results.append({
                    "fraud_type": "Mule Hub",
                    "nodes": [node] + sources + dests,
                    "path": [f"[{src}] -> {node} -> [{dest}]" for src, dest in zip(sources, dests)],
                    "confidence_score": 0.92
                })
            # Funnel: Many to One
            elif in_deg >= in_threshold and out_deg < 2:
                results.append({
                    "fraud_type": "Funnel (Aggregation)",
                    "nodes": [node],
                    "path": [f"Many -> {node}"],
                    "confidence_score": 0.85
                })
        return results

    def run_all(self):
        cycles = self.detect_circular_loops()
        hubs = self.detect_funnels_and_stars()
        return cycles + hubs
