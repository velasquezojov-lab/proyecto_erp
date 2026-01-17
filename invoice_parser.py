import requests
import json
import base64
from connectors.google_connector import GoogleConnector

class InvoiceParser:
    def __init__(self, project_id, credentials, location="us-central1"):
        self.project_id = project_id
        self.location = location
        self.credentials = credentials
        # USAMOS EL MODELO SUGERIDO POR EL USUARIO QUE SÍ FUNCIONA VIA REST
        self.model_id = "gemini-2.5-flash-lite" 
        self.api_endpoint = f"https://{location}-aiplatform.googleapis.com/v1/projects/{project_id}/locations/{location}/publishers/google/models/{self.model_id}:generateContent"

    def parse(self, file_path):
        """Analiza el PDF usando la REST API directa de Vertex AI (Gemini 2.5)."""
        print(f"[...] Usando modelo: {self.model_id}")

        # 1. Leer archivo y codificar a Base64
        try:
            with open(file_path, "rb") as f:
                pdf_content = base64.b64encode(f.read()).decode("utf-8")
        except Exception as e:
            print(f"Error leyendo archivo local: {e}")
            return None

        # 2. Construir Payload Multimodal (PDF + Prompt)
        prompt_text = """
        Eres un experto contable. Extrae información de la siguiente factura adjunta.
        
        INSTRUCCIONES:
        Genera un JSON con los siguientes campos exactos:
        - "date_extracted": Fecha de factura (YYYY-MM-DD). Si hay varias, la de emisión.
        - "amount_total": Monto total de la factura (número flotante, ej: 150.50).
        - "currency": Código de moneda ISO (USD, EUR, MXN, COP, etc).
        - "description": Breve descripción del servicio o productos principales (ej: "Servicios de Nube", "Licencia Software").
        - "sender_email": Correo electrónico del emisor si aparece en el documento, sino null.

        Si no encuentras algún dato, usa null.
        IMPORTANTE: Responde ÚNICAMENTE con el objeto JSON válido. Sin markdown, sin ```json```.
        """

        payload = {
            "contents": [{
                "role": "user",
                "parts": [
                    {"text": prompt_text},
                    {"inlineData": {
                        "mimeType": "application/pdf",
                        "data": pdf_content
                    }}
                ]
            }],
            "generationConfig": {
                "temperature": 0.0,
                "responseMimeType": "application/json"
            }
        }

        # 3. Headers con Token Auth
        headers = {
            "Authorization": f"Bearer {self.credentials.token}",
            "Content-Type": "application/json"
        }

        # 4. Enviar Request
        try:
            response = requests.post(self.api_endpoint, headers=headers, json=payload)
            
            if response.status_code != 200:
                print(f"Error API Vertex: {response.status_code} - {response.text}")
                return None

            # 5. Procesar Respuesta
            result_json = response.json()
            # Navegar la estructura de respuesta de Gemini
            # { "candidates": [ { "content": { "parts": [ { "text": "..." } ] } } ] }
            try:
                raw_text = result_json["candidates"][0]["content"]["parts"][0]["text"]
                # Limpieza extra por seguridad
                cleaned_text = raw_text.strip()
                if cleaned_text.startswith("```json"):
                    cleaned_text = cleaned_text[7:]
                if cleaned_text.endswith("```"):
                    cleaned_text = cleaned_text[:-3]
                
                return json.loads(cleaned_text)

            except (KeyError, IndexError, json.JSONDecodeError) as e:
                print(f"Error parseando respuesta JSON de IA: {e}")
                print(f"Raw response: {result_json}")
                return None

        except Exception as e:
            print(f"Excepción de conexión IA: {e}")
            return None
