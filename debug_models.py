from google.cloud import aiplatform
from connectors.google_connector import GoogleConnector

PROJECT_ID = "bubbly-stone-369500"
LOCATION = "us-central1"

def list_foundation_models():
    print(f"Listando modelos en {PROJECT_ID} / {LOCATION}...")
    
    connector = GoogleConnector(project_id=PROJECT_ID)
    creds = connector.authenticate() # Usa token.json existente
    
    aiplatform.init(project=PROJECT_ID, location=LOCATION, credentials=creds)
    
    try:
        from vertexai.preview.generative_models import GenerativeModel
        # Intentar instanciar para ver si falla aqui
        print("Probando instanciación y llamada...")
        try:
             m = GenerativeModel("gemini-1.5-flash-001")
             print("SUCCESS: Instancia creada. Enviando 'Hola'...")
             response = m.generate_content("Hola")
             print(f"RESPONSE: {response.text}")
        except Exception as e:
             print(f"FAIL llamada: {e}")

    except Exception as e:
        print(f"Error importando/iniciando: {e}")

if __name__ == "__main__":
    list_foundation_models()
