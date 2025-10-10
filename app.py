from flask import Flask, request, jsonify
from flask_cors import CORS
from wave_service import create_wave_checkout_session
import os

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

@app.route("/api/ping", methods=["GET"])
def ping():
    return jsonify({"message": "pong"}), 200

@app.route("/api/ping/test", methods=["GET"])
def ping():
    return jsonify({"message": "test"}), 200

@app.route('/api/create-wave-session', methods=['POST'])
def create_wave_session_route():
    data = request.get_json()
    amount = data.get("amount")

    if not amount:
        return {"error": "Amount is required"}, 400

    success_url = "https://votre-site.com/payment/success"
    error_url = "https://votre-site.com/payment/error"

    checkout_url = create_wave_checkout_session(amount, success_url, error_url)

    if not checkout_url:
        return {"error": "Erreur avec Wave"}, 500

    # 🔹 On renvoie simplement le lien du paiement
    return jsonify({"checkout_url": checkout_url}), 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(debug=True, host="0.0.0.0", port=port)
