import base64
import os.path
import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

from google.cloud import storage

class GoogleConnector:
    SCOPES = [
        'https://www.googleapis.com/auth/gmail.readonly',
        'https://www.googleapis.com/auth/devstorage.read_write',
        'https://www.googleapis.com/auth/bigquery',
        'https://www.googleapis.com/auth/cloud-platform'
    ]
    CREDENTIALS_FILE = 'credentials.json'
    TOKEN_FILE = 'token.json'

    def __init__(self, project_id=None):
        self.project_id = project_id

    def upload_to_gcs(self, bucket_name, source_file_path, destination_blob_name):
        """Sube un archivo a Google Cloud Storage."""
        creds = self.authenticate()
        if not creds:
            return None
        
        try:
            # Instanciar cliente de Storage con las credenciales
            storage_client = storage.Client(credentials=creds, project=self.project_id)
            bucket = storage_client.bucket(bucket_name)
            blob = bucket.blob(destination_blob_name)
            
            blob.upload_from_filename(source_file_path)
            
            uri = f"gs://{bucket_name}/{destination_blob_name}"
            print(f"[Google] Archivo subido a: {uri}")
            return uri
            
        except Exception as e:
            print(f"[Google] Error subiendo a GCS: {e}")
            return None

    def authenticate(self):
        """Maneja la autenticación OAuth con Google."""
        creds = None
        if os.path.exists(self.TOKEN_FILE):
            creds = Credentials.from_authorized_user_file(self.TOKEN_FILE, self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.CREDENTIALS_FILE):
                    print(f"Error: {self.CREDENTIALS_FILE} no encontrado.")
                    return None
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.CREDENTIALS_FILE, self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            with open(self.TOKEN_FILE, 'w') as token:
                token.write(creds.to_json())
        
        return creds

    def get_messages(self, hours=24, subject_query=None):
        """Obtiene mensajes de las últimas X horas, opcionalmente filtrando por asunto."""
        creds = self.authenticate()
        if not creds:
            return []

        service = build('gmail', 'v1', credentials=creds)
        
        one_day_ago = datetime.datetime.now() - datetime.timedelta(hours=hours)
        timestamp = int(one_day_ago.timestamp())
        
        query = f'after:{timestamp}'
        if subject_query:
            query += f' subject:{subject_query}'
        
        results = []
        try:
            print(f"[Google] Buscando: {query}")
            response = service.users().messages().list(userId='me', q=query).execute()
            messages = response.get('messages', [])

            for message in messages:
                msg = service.users().messages().get(userId='me', id=message['id']).execute()
                payload = msg.get('payload', {})
                headers = payload.get('headers', [])
                
                subject = self._get_header_value(headers, 'Subject')
                sender = self._get_header_value(headers, 'From')
                
                # Procesar adjuntos
                attachments = self._get_attachments(payload)

                results.append({
                    'provider': 'Google',
                    'sender': sender,
                    'subject': subject,
                    'id': message['id'],
                    'attachments': attachments
                })
        except Exception as e:
            print(f"[Google] Error: {e}")

        return results

    def _get_header_value(self, headers, name):
        """Helper para extraer headers."""
        for header in headers:
            if header['name'].lower() == name.lower():
                return header['value']
        return "Unknown"

    def download_attachment(self, message_id, attachment_id):
        """Descarga el contenido de un adjunto dado su ID."""
        creds = self.authenticate()
        if not creds:
            return None
            
        service = build('gmail', 'v1', credentials=creds)
        try:
            attachment = service.users().messages().attachments().get(
                userId='me', messageId=message_id, id=attachment_id).execute()
            
            data = attachment.get('data')
            if data:
                return base64.urlsafe_b64decode(data.encode('UTF-8'))
        except Exception as e:
            print(f"[Google] Error descargando adjunto: {e}")
        return None

    def _get_attachments(self, payload):
        """Recorre recursivamente las partes del mensaje para encontrar adjuntos."""
        attachments = []
        parts = payload.get('parts', [])
        
        def traverse_parts(parts_list):
            for part in parts_list:
                filename = part.get('filename')
                if filename:
                    # Buscar body con attachmentId
                    body = part.get('body', {})
                    attachment_id = body.get('attachmentId')
                    
                    if attachment_id:
                        attachments.append({
                            'filename': filename,
                            'mimeType': part.get('mimeType'),
                            'attachmentId': attachment_id,
                            'size': body.get('size')
                        })
                
                if part.get('parts'):
                    traverse_parts(part.get('parts'))
        
        traverse_parts(parts)
        return attachments
