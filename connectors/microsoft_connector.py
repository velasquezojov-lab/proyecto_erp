import msal
import requests
import datetime
import os
import json

class MicrosoftConnector:
    # SCOPES requeridos para leer correos
    SCOPES = ['User.Read', 'Mail.Read']
    # Endpoint de Microsoft Graph API
    GRAPH_API_ENDPOINT = 'https://graph.microsoft.com/v1.0'
    TOKEN_CACHE_FILE = 'ms_token_cache.bin'

    def __init__(self, client_id):
        self.client_id = client_id
        # Configuración de MSAL
        self.app = msal.PublicClientApplication(
            self.client_id, 
            authority="https://login.microsoftonline.com/common",
            token_cache=self._load_cache()
        )

    def _load_cache(self):
        cache = msal.SerializableTokenCache()
        if os.path.exists(self.TOKEN_CACHE_FILE):
             with open(self.TOKEN_CACHE_FILE, "r") as f:
                cache.deserialize(f.read())
        return cache

    def _save_cache(self):
        if self.app.token_cache.has_state_changed:
            with open(self.TOKEN_CACHE_FILE, "w") as f:
                f.write(self.app.token_cache.serialize())

    def authenticate(self):
        """Obtiene un token de acceso usando Device Code Flow."""
        
        # 1. Intentar obtener de caché
        accounts = self.app.get_accounts()
        result = None
        if accounts:
            result = self.app.acquire_token_silent(self.SCOPES, account=accounts[0])

        # 2. Si no hay token en caché, iniciar flujo de dispositivo
        if not result:
            flow = self.app.initiate_device_flow(scopes=self.SCOPES)
            if "user_code" not in flow:
                print(f"[Microsoft] Error al iniciar flujo de dispositivo. {flow}")
                return None

            print("\n" + "="*50)
            print("[MICROSOFT] AUTENTICACIÓN REQUERIDA")
            print("Para iniciar sesión, usa un navegador web para abrir la página:")
            print(f"   {flow['verification_uri']}")
            print("Y escribe el código:")
            print(f"   {flow['user_code']}")
            print("="*50 + "\n")
            
            # Bloquea hasta que el usuario complete el flujo
            result = self.app.acquire_token_by_device_flow(flow)

        if "access_token" in result:
            self._save_cache()
            return result["access_token"]
        else:
            print(f"[Microsoft] Error de autenticación: {result.get('error')}")
            pass
            return None

    def download_attachment(self, message_id, attachment_id):
        """Descarga el contenido de un adjunto."""
        token = self.authenticate()
        if not token:
            return None
        
        headers = {'Authorization': 'Bearer ' + token}
        try:
            # Endpoint para obtener contenido raw ($value)
            url = f'{self.GRAPH_API_ENDPOINT}/me/messages/{message_id}/attachments/{attachment_id}/$value'
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                return response.content
            else:
                print(f"[Microsoft] Error descargando adjunto: {response.status_code}")
                return None
        except Exception as e:
            print(f"[Microsoft] Error en descarga: {e}")
            return None

    def get_messages(self, hours=24, subject_query=None):
        """Obtiene correos de las últimas X horas vía Microsoft Graph."""
        token = self.authenticate()
        if not token:
            return []

        # Calcular timestamp ISO 8601
        one_day_ago = datetime.datetime.utcnow() - datetime.timedelta(hours=hours)
        timestamp_str = one_day_ago.strftime('%Y-%m-%dT%H:%M:%SZ')
        
        # Filtro OData
        filter_query = f"receivedDateTime ge {timestamp_str}"
        if subject_query:
            filter_query += f" and contains(subject, '{subject_query}')"
            
        params = {
            '$filter': filter_query,
            '$select': 'sender,subject,receivedDateTime,hasAttachments',
            '$expand': 'attachments($select=id,name,contentType,size)', 
            '$top': 50
        }
        
        headers = {
            'Authorization': 'Bearer ' + token,
            'ConsistencyLevel': 'eventual'
        }

        try:
            print(f"[Microsoft] Buscando correos desde {timestamp_str} con filtro: {subject_query}")
            response = requests.get(
                f'{self.GRAPH_API_ENDPOINT}/me/messages',
                headers=headers,
                params=params
            )
            
            if response.status_code == 200:
                data = response.json()
                messages = data.get('value', [])
                
                results = []
                for msg in messages:
                    sender_email = msg.get('sender', {}).get('emailAddress', {}).get('address', 'Unknown')
                    sender_name = msg.get('sender', {}).get('emailAddress', {}).get('name', 'Unknown')
                    
                    # Procesar adjuntos
                    attachments_data = []
                    if msg.get('hasAttachments') and 'attachments' in msg:
                        for att in msg.get('attachments'):
                            attachments_data.append({
                                'filename': att.get('name'),
                                'mimeType': att.get('contentType'),
                                'attachmentId': att.get('id'), # IMPORTANTE: ID del adjunto
                                'size': att.get('size')
                            })

                    results.append({
                        'provider': 'Microsoft',
                        'sender': f"{sender_name} <{sender_email}>",
                        'subject': msg.get('subject'),
                        'id': msg.get('id'),
                        'attachments': attachments_data
                    })
                return results
            else:
                print(f"[Microsoft] Error API: {response.status_code} - {response.text}")
                return []
                
        except Exception as e:
            print(f"[Microsoft] Excepción: {e}")
            return []
