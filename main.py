# -*- coding: utf-8 -*-
import os
from flask import Flask, jsonify
from config import SECRET_KEY
from routes import register_routes

app = Flask(__name__, static_folder='static', static_url_path='/static')
app.secret_key = SECRET_KEY

register_routes(app)

@app.route('/api/health')
def api_health():
    return jsonify({"status": "ok"}), 200

@app.route('/api/echo', methods=['GET', 'POST'])
def api_echo():
    return jsonify({"status": "ok"}), 200

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)
