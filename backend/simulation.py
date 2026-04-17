import random
import time
from typing import Dict, List, Any

class SimulationEngine:
    def __init__(self):
        self.zones = self._initialize_zones()
        self.event_phase = "PRE_GAME" # Initial phase

    def _initialize_zones(self) -> List[Dict[str, Any]]:
        zones = []
        types = ["food", "restroom", "exit", "concourse"]
        for i in range(25):
            z_type = types[i % len(types)]
            zones.append({
                "id": str(i + 1),
                "name": f"Zone {i + 1}",
                "type": z_type,
                "current_density": random.uniform(10, 40)
            })
        return zones

    def update_densities(self):
        """Update densities based on event phase."""
        for zone in self.zones:
            change = random.uniform(-5, 5)
            
            # Phase behaviors
            if self.event_phase == "HALFTIME" and zone["type"] == "food":
                change += random.uniform(2, 8)
            elif self.event_phase == "POST_GAME" and zone["type"] == "exit":
                change += random.uniform(5, 15)
            elif self.event_phase == "IN_GAME":
                change -= random.uniform(1, 3) # People go to seats

            zone["current_density"] = max(0, min(100, zone["current_density"] + change))

    def get_state(self) -> List[Dict[str, Any]]:
        return self.zones

    def set_phase(self, phase: str):
        self.event_phase = phase
