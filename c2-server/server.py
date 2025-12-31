from flask import Flask, render_template, request, jsonify
import base64
import threading

app = Flask(__name__)

# Data store for GUI
agents = {}  # { 'AG-001': {'last_seen': '...', 'last_output': '...', 'next_command': None} }

@app.route('/')
def dashboard():
    return render_template('index.html')

@app.route('/checkin', methods=['POST'])
def checkin():
    data = request.json
    agent_id = data.get("agent_id")
    
    # Initialize agent in dashboard if new
    if agent_id not in agents:
        agents[agent_id] = {"last_output": "Waiting for data...", "next_command": None}

    # If there is a command waiting in GUI, send it
    command = agents[agent_id]["next_command"]
    if command:
        agents[agent_id]["next_command"] = None # Clear after sending
        return jsonify({"id": "101", "payload": command}), 200

    return '', 204

@app.route('/results', methods=['POST'])
def results():
    data = request.json
    agent_id = data.get("agent_id")
    encoded_output = data.get("output") # This arrives as scrambled text
    
    if agent_id in agents:
        try:
            # This decodes the scrambled text back into readable English
            decoded_output = base64.b64decode(encoded_output).decode(errors='ignore')
            agents[agent_id]["last_output"] = decoded_output
            print(f"[*] Results decoded from {agent_id}")
        except Exception as e:
            print(f"[!] Decode error: {e}")
            agents[agent_id]["last_output"] = encoded_output # Show raw if decode fails
            
    return '', 200
@app.route('/api/agents')
def get_agents():
    return jsonify(agents)

@app.route('/api/commands', methods=['POST'])
def add_command():
    data = request.json
    agent_id = data.get('agent_id')
    payload = data.get('payload') # This is the plain text 'whoami'

    if agent_id in agents:
        # This encodes the command so it's hidden during travel
        encoded_payload = base64.b64encode(payload.encode()).decode()
        agents[agent_id]["next_command"] = encoded_payload
        print(f"[*] Command queued for {agent_id}: {payload} (Encoded: {encoded_payload})")
        return jsonify({"status": "success"}), 200
    
    return jsonify({"status": "error", "message": "Agent not found"}), 404
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)