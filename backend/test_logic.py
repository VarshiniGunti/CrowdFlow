import pytest
from simulation import SimulationEngine
from prediction import PredictionEngine
from routing import RoutingEngine
from api import app
import json

@pytest.fixture
def client():
    with app.test_client() as client:
        yield client

# ===== Simulation Tests =====
def test_simulation_initialization():
    sim = SimulationEngine()
    state = sim.get_state()
    assert len(state) == 25
    assert state[0]["id"] == "1"
    assert "current_density" in state[0]
    assert all("type" in z for z in state)
    assert all("name" in z for z in state)

def test_simulation_density_update():
    sim = SimulationEngine()
    initial_state = sim.get_state()
    sim.update_densities()
    updated_state = sim.get_state()
    assert len(updated_state) == len(initial_state)

def test_simulation_phase_change():
    sim = SimulationEngine()
    assert sim.event_phase == "PRE_GAME"
    sim.set_phase("HALFTIME")
    assert sim.event_phase == "HALFTIME"
    sim.set_phase("POST_GAME")
    assert sim.event_phase == "POST_GAME"

# ===== Prediction Tests =====
def test_prediction_logic():
    sim = SimulationEngine()
    pred = PredictionEngine(sim)
    
    # Pre-game prediction
    sim.set_phase("PRE_GAME")
    predictions = pred.predict_density()
    assert len(predictions) == 25
    assert all("predicted_density" in p for p in predictions)
    
    # Halftime prediction for food
    sim.set_phase("HALFTIME")
    predictions = pred.predict_density()
    food_zone_id = next(z["id"] for z in sim.get_state() if z["type"] == "food")
    food_prediction = next(z for z in predictions if z["id"] == food_zone_id)
    current_food = next(z for z in sim.get_state() if z["id"] == food_zone_id)
    assert food_prediction["predicted_density"] >= current_food["current_density"]

def test_prediction_post_game():
    sim = SimulationEngine()
    pred = PredictionEngine(sim)
    sim.set_phase("POST_GAME")
    predictions = pred.predict_density()
    exit_zones = [z for z in sim.get_state() if z["type"] == "exit"]
    exit_predictions = [p for p in predictions if p["id"] in [z["id"] for z in exit_zones]]
    assert all(p["predicted_density"] > 0 for p in exit_predictions)

# ===== Routing Tests =====
def test_routing_engine():
    sim = SimulationEngine()
    route_engine = RoutingEngine(sim)
    
    densities = {str(i): 10 for i in range(1, 26)}
    densities["6"] = 100
    
    path = route_engine.find_route("1", "exit", densities)
    assert path is not None
    assert path[0] == "1"
    assert len(path) > 1

def test_routing_no_target():
    sim = SimulationEngine()
    route_engine = RoutingEngine(sim)
    path = route_engine.find_route("1", "non_existent", {})
    assert path is None

def test_routing_different_intents():
    sim = SimulationEngine()
    route_engine = RoutingEngine(sim)
    densities = {str(i): 20 for i in range(1, 26)}
    
    for intent in ["food", "restroom", "exit"]:
        path = route_engine.find_route("1", intent, densities)
        assert path is not None
        assert len(path) > 0

# ===== API Endpoint Tests =====
def test_api_density_endpoint(client):
    response = client.get('/api/density')
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "success"
    assert "data" in data
    assert "event_phase" in data

def test_api_prediction_endpoint(client):
    response = client.get('/api/prediction')
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "success"
    assert len(data["data"]) == 25

def test_api_route_endpoint(client):
    payload = {"start_id": "1", "intent": "food"}
    response = client.post('/api/route', json=payload)
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "success"
    assert "route" in data["data"]
    assert len(data["data"]["route"]) > 0

def test_api_route_invalid_payload(client):
    response = client.post('/api/route', json={"start_id": "1"})
    assert response.status_code == 400
    assert response.get_json()["status"] == "error"

def test_api_route_no_body(client):
    response = client.post('/api/route')
    assert response.status_code == 400

def test_api_wait_times_endpoint(client):
    response = client.get('/api/wait-times')
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "success"
    assert "data" in data

def test_api_ai_recommendation_endpoint(client):
    response = client.post('/api/ai-recommendation')
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "success"
    assert "text" in data["data"]
    assert "confidence" in data["data"]
    assert "urgency" in data["data"]

def test_api_event_phase_endpoint(client):
    payload = {"phase": "HALFTIME"}
    response = client.post('/api/event-phase', json=payload)
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "success"

def test_api_health_check(client):
    response = client.get('/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data["status"] == "healthy"

def test_api_404_error(client):
    response = client.get('/api/nonexistent')
    assert response.status_code == 404

# ===== Security Tests =====
def test_security_headers(client):
    response = client.get('/api/density')
    assert 'X-Content-Type-Options' in response.headers
    assert response.headers['X-Content-Type-Options'] == 'nosniff'
    assert 'X-Frame-Options' in response.headers
    assert response.headers['X-Frame-Options'] == 'DENY'
    assert 'X-XSS-Protection' in response.headers

def test_rate_limiting(client):
    # Make multiple requests to test rate limiting
    for i in range(5):
        response = client.post('/api/route', json={"start_id": "1", "intent": "food"})
        assert response.status_code in [200, 429]

# ===== Integration Tests =====
def test_full_workflow(client):
    # Get initial state
    response = client.get('/api/density')
    assert response.status_code == 200
    
    # Get predictions
    response = client.get('/api/prediction')
    assert response.status_code == 200
    
    # Compute route
    response = client.post('/api/route', json={"start_id": "1", "intent": "food"})
    assert response.status_code == 200
    
    # Get recommendation
    response = client.post('/api/ai-recommendation')
    assert response.status_code == 200
    
    # Change phase
    response = client.post('/api/event-phase', json={"phase": "HALFTIME"})
    assert response.status_code == 200
