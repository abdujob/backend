from flask import Flask, request, send_file, jsonify
from flask_cors import CORS
from wave_service import create_wave_checkout_session
import io
import os
import requests

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)

API_KEY = "4d625aa2900044418a6a040358d76a92"  # Remplace par ta clé ApiFlash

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

    # Créer la session de paiement Wave
    checkout_url = create_wave_checkout_session(amount, success_url, error_url)
    if not checkout_url:
        return {"error": "Erreur avec Wave"}, 500

    # Construire l'URL ApiFlash pour la capture
    apiflash_url = "https://api.apiflash.com/v1/urltoimage"
    params = {
        "access_key": API_KEY,
        "url": checkout_url,
        "full_page": "true",
        "format": "png",
        "wait_until": "page_loaded"
    }

    try:
        response = requests.get(apiflash_url, params=params, stream=True, timeout=15)

        if response.status_code == 200:
            # Retourner l’image au client Flutter
            return send_file(
                io.BytesIO(response.content),
                mimetype="image/png",
                as_attachment=False,
                download_name="wave_checkout.png"
            )
        else:
            # Si ApiFlash échoue, renvoyer le lien Wave comme fallback
            return {
                "error": "Impossible de générer la capture",
                "status_code": response.status_code,
                "message": response.text,
                "checkout_url": checkout_url  # fallback pour Flutter
            }, 500

    except requests.exceptions.RequestException as e:
        # Gestion des erreurs réseau ou timeout
        return {
            "error": "Erreur lors de l'appel à ApiFlash",
            "details": str(e),
            "checkout_url": checkout_url  # fallback pour Flutter
        }, 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    app.run(debug=True, host="0.0.0.0", port=port)
