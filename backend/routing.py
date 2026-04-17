import heapq
from typing import Dict, List, Any, Optional

class RoutingEngine:
    def __init__(self, simulation_engine):
        self.sim = simulation_engine
        self.graph = self._build_graph()

    def _build_graph(self) -> Dict[str, List[str]]:
        # For simplicity, assume a grid-like connection for 25 zones
        # 5x5 grid
        graph = {}
        for i in range(1, 26):
            neighbors = []
            if i > 5: neighbors.append(str(i - 5)) # Up
            if i <= 20: neighbors.append(str(i + 5)) # Down
            if i % 5 != 1: neighbors.append(str(i - 1)) # Left
            if i % 5 != 0: neighbors.append(str(i + 1)) # Right
            graph[str(i)] = neighbors
        return graph

    def find_route(self, start_id: str, intent: str, predicted_densities: Dict[str, float]) -> Optional[List[str]]:
        """Find the least-congested path to a destination matching the intent."""
        # Find all target zones
        targets = [z["id"] for z in self.sim.get_state() if z["type"] == intent.lower()]
        if not targets:
            return None

        # Dijkstra calculation
        # Weight = predicted density of the neighbor zone
        distances = {str(i): float('inf') for i in range(1, 26)}
        distances[start_id] = 0
        pq = [(0, start_id, [start_id])]
        
        best_path = None
        min_total_density = float('inf')

        while pq:
            current_dist, u, path = heapq.heappop(pq)

            if u in targets:
                if current_dist < min_total_density:
                    min_total_density = current_dist
                    best_path = path

            if current_dist > distances[u]:
                continue

            for v in self.graph.get(u, []):
                weight = predicted_densities.get(v, 50) # Default to 50 if unknown
                distance = current_dist + weight
                
                if distance < distances[v]:
                    distances[v] = distance
                    heapq.heappush(pq, (distance, v, path + [v]))

        return best_path
