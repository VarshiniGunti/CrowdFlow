from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from simulation import SimulationEngine
from prediction import PredictionEngine
from routing import RoutingEngine
from schemas import RouteRequest, SetPhaseRequest
from pydantic import ValidationError
import threading
import time
import os
from functools import wraps
from collections import defaultdict
import logging
import json

# Setup Google Cloud Logging
try:
    from google.cloud import logging as cloud_logging
    client = cloud_logging.Client()
    client.setup_logging()
except Exception:
    # Fallback if Google Cloud logging is unavailable
    logging.basicConfig(level=logging.INFO)

# Setup Google Cloud Firestore
try:
    from google.cloud import firestore
    db = firestore.Client()
    FIRESTORE_ENABLED = True
except Exception:
    FIRESTORE_ENABLED = False
    app.logger.warning("Firestore not available")

# Security headers
SECURE_HEADERS = {
    'X-Content-Type-Options': 'nosniff',
    'X-Frame-Options': 'DENY',
    'X-XSS-Protection': '1; mode=block',
    'Strict-Transport-Security': 'max-age=31536000; includeSubDomains'
}

# Simple In-Memory Rate Limiter
class SimpleRateLimiter:
    def __init__(self, requests_per_minute=20):
        self.requests_per_minute = requests_per_minute
        self.requests = defaultdict(list)
        self.lock = threading.Lock()

    def is_allowed(self, client_ip):
        with self.lock:
            now = time.time()
            # Clean up old requests
            self.requests[client_ip] = [t for t in self.requests[client_ip] if now - t < 60]
            if len(self.requests[client_ip]) < self.requests_per_minute:
                self.requests[client_ip].append(now)
                return True
            return False

limiter = SimpleRateLimiter(requests_per_minute=30)

def rate_limit(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        client_ip = request.remote_addr
        if not limiter.is_allowed(client_ip):
            return jsonify({"status": "error", "message": "Too many requests"}), 429
        return f(*args, **kwargs)
    return decorated_function

app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app, resources={r"/api/*": {"origins": "*"}})

@app.after_request
def add_security_headers(response):
    """Add security headers to all responses"""
    for header, value in SECURE_HEADERS.items():
        response.headers[header] = value
    return response

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve(path):
    if path != "" and os.path.exists(os.path.join(app.static_folder, path)):
        return send_from_directory(app.static_folder, path)
    else:
        return send_from_directory(app.static_folder, 'index.html')

sim = SimulationEngine()
pred = PredictionEngine(sim)
route_engine = RoutingEngine(sim)

def run_simulation():
    while True:
        sim.update_densities()
        time.sleep(5)

# Start simulation in a background thread
sim_thread = threading.Thread(target=run_simulation, daemon=True)
sim_thread.start()

@app.route('/api/density', methods=['GET'])
def get_density():
    app.logger.info("API request: /api/density")
    return jsonify({
        "status": "success",
        "data": sim.get_state(),
        "event_phase": sim.event_phase
    })

@app.route('/api/prediction', methods=['GET'])
def get_prediction():
    app.logger.info("API request: /api/prediction")
    predictions = pred.predict_density()
    return jsonify({
        "status": "success",
        "data": predictions
    })

@app.route('/api/route', methods=['POST'])
@rate_limit
def post_route():
    try:
        if not request.json:
            app.logger.warning("Route request with no JSON body")
            return jsonify({"status": "error", "message": "Request body required"}), 400
        
        data = RouteRequest(**request.json)
    except ValidationError as e:
        app.logger.warning(f"Route validation error: {e}")
        return jsonify({"status": "error", "message": "Invalid request parameters"}), 400
    except Exception as e:
        app.logger.error(f"Route request error: {str(e)}")
        return jsonify({"status": "error", "message": "Internal server error"}), 500

    try:
        start_id = data.start_id
        intent = data.intent
        
        # Get predictions for weights
        predictions = {p["id"]: p["predicted_density"] for p in pred.predict_density()}
        
        path = route_engine.find_route(start_id, intent, predictions)
        
        if path:
            app.logger.info(f"Route computed: start={start_id}, intent={intent}, path_length={len(path)}")
            # Log to Firestore for analytics
            if FIRESTORE_ENABLED:
                try:
                    db.collection('routes').add({
                        'start_id': start_id,
                        'intent': intent,
                        'path_length': len(path),
                        'timestamp': firestore.SERVER_TIMESTAMP
                    })
                except Exception as e:
                    app.logger.warning(f"Firestore logging failed: {str(e)}")
            return jsonify({
                "status": "success",
                "data": {
                    "route": path,
                    "destination": path[-1]
                }
            })
        else:
            app.logger.warning(f"No route found: start={start_id}, intent={intent}")
            return jsonify({
                "status": "error",
                "message": "No route found"
            }), 404
    except Exception as e:
        app.logger.error(f"Route computation error: {str(e)}")
        return jsonify({"status": "error", "message": "Route computation failed"}), 500

@app.route('/api/wait-times', methods=['GET'])
def get_wait_times():
    # Wait time = current_density / 2 (simplified)
    wait_times = []
    for zone in sim.get_state():
        if zone["type"] in ["food", "restroom"]:
            wait_times.append({
                "id": zone["id"],
                "name": zone["name"],
                "wait_time": int(zone["current_density"] / 4)
            })
    return jsonify({
        "status": "success",
        "data": wait_times
    })

@app.route('/api/ai-recommendation', methods=['POST'])
def ai_recommendation():
    # Basic logic for AI recommendation
    phase = sim.event_phase
    recommendation = "Everything looks clear! Enjoy the game."
    confidence = "High"
    urgency = "Low"
    
    if phase == "HALFTIME":
        recommendation = "Halftime detected. Concessions in North concourse are currently less crowded. Head there now to beat the peak."
        confidence = "High"
        urgency = "Act within 3 min"
    elif phase == "POST_GAME":
        recommendation = "Game over. Gates 1-5 are experiencing high volume. Use Gate 20 for a 15-minute faster exit."
        confidence = "Medium"
        urgency = "Act within 2 min"

    return jsonify({
        "status": "success",
        "data": {
            "text": recommendation,
            "confidence": confidence,
            "urgency": urgency
        }
    })

@app.route('/api/event-phase', methods=['POST'])
@rate_limit
def set_phase():
    try:
        data = SetPhaseRequest(**request.json)
    except ValidationError as e:
        return jsonify({"status": "error", "message": e.errors()}), 400

    sim.set_phase(data.phase)
    return jsonify({"status": "success"})

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint for Cloud Run"""
    return jsonify({"status": "healthy"}), 200

@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    app.logger.warning(f"404 error: {request.path}")
    return jsonify({"status": "error", "message": "Not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    app.logger.error(f"500 error: {str(error)}")
    return jsonify({"status": "error", "message": "Internal server error"}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
