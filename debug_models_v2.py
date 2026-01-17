from google.cloud import aiplatform
import vertexai
from vertexai.preview.generative_models import GenerativeModel
from vertexai.language_models import TextGenerationModel
from connectors.google_connector import GoogleConnector

PROJECT_ID = "bubbly-stone-369500"
LOCATION = "us-central1"

def check_models():
    print(f"--- Diagnóstico de Modelos en {PROJECT_ID} ---")
    
    connector = GoogleConnector(project_id=PROJECT_ID)
    try:
        creds = connector.authenticate()
        vertexai.init(project=PROJECT_ID, location=LOCATION, credentials=creds)
    except Exception as e:
        print(f"Error Auth: {e}")
        return

    # Lista de candidatos
    gemini_candidates = [
        "gemini-1.5-flash-001",
        "gemini-1.5-flash",
        "gemini-1.0-pro-001",
        "gemini-1.0-pro",
        "gemini-pro"
    ]
    
    palm_candidates = [
        "text-bison@001",
        "text-bison"
    ]

    print("\n--- Probando GEMINI ---")
    for model_id in gemini_candidates:
        print(f"Probando {model_id}...", end=" ")
        try:
            model = GenerativeModel(model_id)
            resp = model.generate_content("Hola")
            print(f"✅ OK")
            return # Encontramos uno!
        except Exception as e:
            if "404" in str(e):
                print("❌ 404 Not Found")
            else:
                print(f"❌ Error: {str(e)[:50]}...")

    print("\n--- Probando PaLM 2 (Legacy) ---")
    for model_id in palm_candidates:
        print(f"Probando {model_id}...", end=" ")
        try:
            model = TextGenerationModel.from_pretrained(model_id)
            resp = model.predict("Hola")
            print(f"✅ OK")
            return
        except Exception as e:
             if "404" in str(e):
                print("❌ 404 Not Found")
             else:
                print(f"❌ Error: {str(e)[:50]}...")

if __name__ == "__main__":
    check_models()
