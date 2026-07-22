import os
import sys
import json
from flask import Flask, request, jsonify
from flask_cors import CORS

# Add root directory to path to import mentor_engine
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mentor_engine import get_mentor_guidance

app = Flask(__name__)
CORS(app)

@app.route('/api/mentor', methods=['POST'])
def mentor():
    try:
        profile_data = request.json
        if not profile_data:
            return jsonify({"error": "No profile data provided"}), 400
        
        guidance = get_mentor_guidance(profile_data)
        return jsonify(guidance), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({"status": "ok", "message": "LPU Placement Mentor API is healthy"}), 200

# Vercel entrypoint handler
def handler(request, response):
    return app(request, response)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
