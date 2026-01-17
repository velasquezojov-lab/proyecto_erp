import requests
import json
from connectors.google_connector import GoogleConnector

PROJECT_ID = "bubbly-stone-369500"
LOCATION = "us-central1"
# Modelo sugerido por el usuario
MODEL_ID = "gemini-2.5-flash-lite" 

def test_rest_api():
    print(f"--- Probando modelo {MODEL_ID} via REST ---")
    
    # Obtener token OAuth
    connector = GoogleConnector(project_id=PROJECT_ID)
    try:
        creds = connector.authenticate()
        token = creds.token
    except Exception as e:
        print(f"Error Auth: {e}")
        return

    url = f"https://{LOCATION}-aiplatform.googleapis.com/v1/projects/{PROJECT_ID}/locations/{LOCATION}/publishers/google/models/{MODEL_ID}:streamGenerateContent"
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    data = {
        "contents": [{
            "role": "user",
            "parts": [{"text": "Hola, ¿funcionas?"}]
        }]
    }

    try:
        print(f"Enviando request a: {url}")
        response = requests.post(url, headers=headers, json=data)
        
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            print("Response:", response.text[:200] + "...")
            print("✅ ÉXITO: El modelo existe y responde.")
        else:
            print("❌ ERROR:")
            print(response.text)
            
    except Exception as e:
        print(f"Excepción requests: {e}")

if __name__ == "__main__":
    test_rest_api()
