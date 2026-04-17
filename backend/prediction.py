from typing import Dict, List, Any

class PredictionEngine:
    def __init__(self, simulation_engine):
        self.sim = simulation_engine

    def predict_density(self, horizon_minutes: int = 5) -> List[Dict[str, Any]]:
        """Predict density for the next X minutes."""
        predictions = []
        phase = self.sim.event_phase
        
        for zone in self.sim.get_state():
            trend_factor = 0
            if phase == "HALFTIME" and zone["type"] == "food":
                trend_factor = 15
            elif phase == "POST_GAME" and zone["type"] == "exit":
                trend_factor = 25
            elif phase == "HALFTIME" and zone["type"] == "restroom":
                trend_factor = 10
            
            # Simple linear prediction for demo purposes
            predicted_density = min(100, zone["current_density"] + trend_factor)
            
            predictions.append({
                "id": zone["id"],
                "name": zone["name"],
                "predicted_density": predicted_density
            })
            
        return predictions
