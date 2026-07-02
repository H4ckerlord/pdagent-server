# ============================================
# server.py
# This is your Central Server.
# It runs on Render and manages all devices.
# ============================================

import os
from flask import Flask, request, jsonify
import requests
import json
from datetime import datetime

# ============================================
# CONFIGURATION - REPLACE WITH YOUR VALUES
# ============================================

MASTER_BOT_TOKEN = "YOUR_MASTER_BOT_TOKEN"  # Replace with your Bot A token
ADMIN_TELEGRAM_ID = "YOUR_TELEGRAM_USER_ID"  # Replace with your User ID

# ============================================
# Create the Flask app
# ============================================

app = Flask(__name__)

# This dictionary stores all devices
devices = {}

# ============================================
# Function to send messages to Telegram
# ============================================

def send_telegram_message(chat_id, text):
    url = f"https://api.telegram.org/bot{MASTER_BOT_TOKEN}/sendMessage"
    try:
        requests.post(url, json={"chat_id": chat_id, "text": text})
    except:
        pass

# ============================================
# HOME PAGE: Shows the list of devices
# ============================================

@app.route('/')
def home():
    if not devices:
        return "No devices connected yet. ⏳"
    
    html = "<h1>📋 Connected Devices</h1><ul>"
    for device_id, info in devices.items():
        html += f"<li><b>{info['name']}</b> | User: {info['user']} | Tool: {info['exe']} | Last seen: {info['last_seen']}</li>"
    html += "</ul>"
    return html

# ============================================
# REGISTER DEVICE: When a laptop installs the tool
# ============================================

@app.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    device_id = data.get('device_id')
    device_name = data.get('device_name')
    username = data.get('username')
    exe_name = data.get('exe_name')
    
    if not device_id:
        return jsonify({"status": "error", "message": "Device ID required"}), 400
    
    # Store or update the device
    devices[device_id] = {
        'name': device_name,
        'user': username,
        'exe': exe_name,
        'last_seen': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    # Send notification to the admin
    send_telegram_message(
        ADMIN_TELEGRAM_ID,
        f"✅ NEW DEVICE: {device_name} | User: {username} | Tool: {exe_name}"
    )
    
    return jsonify({"status": "registered"}), 200

# ============================================
# GET DEVICES: Returns the list of all devices
# ============================================

@app.route('/devices')
def get_devices():
    return jsonify(devices)

# ============================================
# ROUTE COMMAND: Sends a command to a specific device
# ============================================

@app.route('/command', methods=['POST'])
def route_command():
    data = request.get_json()
    device_id = data.get('device_id')
    command = data.get('command')
    
    if not device_id or not command:
        return jsonify({"status": "error", "message": "Device ID and command required"}), 400
    
    if device_id not in devices:
        return jsonify({"status": "error", "message": "Device not found"}), 404
    
    # Store the command for the device
    devices[device_id]['pending_command'] = command
    
    return jsonify({"status": "ok", "message": "Command queued"}), 200

# ============================================
# POLL: Devices ask for commands
# ============================================

@app.route('/poll', methods=['POST'])
def poll():
    data = request.get_json()
    device_id = data.get('device_id')
    
    if not device_id or device_id not in devices:
        return jsonify({"status": "error"}), 404
    
    # Update last seen
    devices[device_id]['last_seen'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # Check if there is a pending command
    command = devices[device_id].pop('pending_command', None)
    
    if command:
        return jsonify({"status": "ok", "command": command}), 200
    else:
        return jsonify({"status": "ok", "command": None}), 200

# ============================================
# START THE SERVER
# ============================================

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)