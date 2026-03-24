from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({
        "project": "Voice AI",
        "status": "running",
        "phase": 0,
        "message": "Environment ready!"
    })

if __name__ == "__main__":
    app.run(debug=True)