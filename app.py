from flask import Flask, render_template, jsonify
from network import get_network_info, validate_network

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/status")
def status():

    network_info = get_network_info()

    if not network_info:
        return jsonify({
            "status": "error",
            "message": "Unable to retrieve network information"
        }), 500

    valid = validate_network(network_info["subnet"])

    return jsonify({
        "status": "online",
        "network_valid": valid,
        "network": network_info
    })


if __name__ == "__main__":
    app.run(debug=True)
