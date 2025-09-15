from flask import Flask, request, jsonify
import hashlib
import json
import os
from datetime import datetime

app = Flask(__name__)

DATA_FILE = "secure_bank_data.json"
ADMIN_KEY = "SUPERSECRETADMINKEY"

# Helper functions
def hash_pin(pin):
    return hashlib.sha256(pin.encode()).hexdigest()

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return {}
    return {}

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

def current_time():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# Routes
@app.route('/register', methods=['POST'])
def register():
    payload = request.json
    username = payload['username']
    pin = payload['pin']

    all_data = load_data()
    if username in all_data:
        return jsonify({"success": False, "message": "User already exists."}), 400

    all_data[username] = {
        "pin": hash_pin(pin),
        "balance": 0.0,
        "records": [],
        "registered_at": current_time()
    }

    save_data(all_data)
    return jsonify({"success": True, "message": "User registered successfully."})

@app.route('/deposit', methods=['POST'])
def deposit():
    payload = request.json
    username = payload['username']
    pin = payload['pin']
    amount = float(payload['amount'])

    all_data = load_data()
    user = all_data.get(username)

    if not user or user['pin'] != hash_pin(pin):
        return jsonify({"success": False, "message": "Authentication failed."}), 401

    user['balance'] += amount
    user['records'].append({"action": "Deposit", "amount": amount, "timestamp": current_time()})

    save_data(all_data)
    return jsonify({"success": True, "balance": user['balance']})

@app.route('/withdraw', methods=['POST'])
def withdraw():
    payload = request.json
    username = payload['username']
    pin = payload['pin']
    amount = float(payload['amount'])

    all_data = load_data()
    user = all_data.get(username)

    if not user or user['pin'] != hash_pin(pin):
        return jsonify({"success": False, "message": "Authentication failed."}), 401

    if user['balance'] < amount:
        return jsonify({"success": False, "message": "Insufficient balance."}), 400

    user['balance'] -= amount
    user['records'].append({"action": "Withdraw", "amount": amount, "timestamp": current_time()})

    save_data(all_data)
    return jsonify({"success": True, "balance": user['balance']})

@app.route('/statement', methods=['GET'])
def statement():
    username = request.args.get('username')
    pin = request.args.get('pin')

    all_data = load_data()
    user = all_data.get(username)

    if not user or user['pin'] != hash_pin(pin):
        return jsonify({"success": False, "message": "Authentication failed."}), 401

    return jsonify({"success": True, "records": user['records'], "balance": user['balance']})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)  # Accessible in local network
