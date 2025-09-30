from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
from wave_service import create_wave_checkout_session
import io
import os
import requests

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

API_KEY = "NZYVGWR-9764NBF-HTEGWX0-B1FMVDW"  # ta clé API

@app.route("/api/ping", methods=["GET"])
def ping():
    return jsonify({"message": "pong"}), 200

@app.route('/api/create-wave-session', methods=['POST'])
def create_wave_session():
    data = request.get_json()
    amount = data.get("amount")

    if not amount:
        return {"error": "Amount is required"}, 400

    success_url = "https://votre-site.com/payment/success"
    error_url = "https://votre-site.com/payment/error"

    checkout_url = create_wave_checkout_session(amount, success_url, error_url)

    if not checkout_url:
        return {"error": "Erreur avec Wave"}, 500

    # Appel à ScreenshotAPI.net pour capturer la page
    api_url = "https://shot.screenshotapi.net/screenshot"
    params = {
        "token": API_KEY,
        "url": checkout_url,
        "output": "image",
        "file_type": "png",
        "full_page": "true"
    }

    response = requests.get(api_url, params=params, stream=True)

    if response.status_code != 200:
        return {"error": "Impossible de générer la capture"}, 500

    # Retourner l’image au client Flutter
    return send_file(
        io.BytesIO(response.content),
        mimetype="image/png",
        as_attachment=False,
        download_name="wave_checkout.png"
    )

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(debug=True, host="0.0.0.0", port=port)
