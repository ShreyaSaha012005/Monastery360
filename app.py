from flask import Flask, jsonify, send_from_directory
import json
import os

app = Flask(__name__)

# Load monastery data
with open("data/monasteries.json", "r", encoding="utf-8") as f:
    monasteries = json.load(f)

@app.route("/")
def index():
    return jsonify(monasteries)

@app.route("/audio/<filename>")
def audio(filename):
    return send_from_directory("audio_cache", filename)

if __name__ == "__main__":
    app.run(debug=True)
