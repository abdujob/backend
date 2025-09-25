import os
import requests
from dotenv import load_dotenv

load_dotenv()

WAVE_API_KEY = os.getenv("WAVE_API_KEY")
WAVE_API_URL = "https://api.wave.com/v1/checkout/sessions"

def create_wave_checkout_session(amount, success_url, error_url):
    headers = {
        "Authorization": f"Bearer {WAVE_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {
        "amount": int(amount),
        "currency": "XOF",
        "success_url": success_url,
        "error_url": error_url
    }

    response = requests.post(WAVE_API_URL, json=payload, headers=headers)

    if response.status_code == 200:
        return response.json().get("wave_launch_url")
    else:
        print("Wave error:", response.status_code, response.text)
        return None
