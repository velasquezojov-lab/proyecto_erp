import os.path
import datetime
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import base64

# Si modificas estos alcances, elimina el archivo token.json.
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

def get_gmail_service():
    """Muestra el uso básico de la API de Gmail.
    Lista las etiquetas del usuario.
    """
    creds = None
    # El archivo token.json almacena los tokens de acceso y actualización del usuario.
    # Se crea automáticamente cuando el flujo de autorización se completa por primera vez.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    
    # Si no hay credenciales válidas (o no existen), permite que el usuario inicie sesión.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                print("Error: No se encontró el archivo credentials.json. Por favor, añádelo al directorio.")
                return None
            
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        
        # Guarda las credenciales para la próxima ejecución
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    service = build('gmail', 'v1', credentials=creds)
    return service

def get_header_value(headers, name):
    """Obtiene el valor de un header específico."""
    for header in headers:
        if header['name'].lower() == name.lower():
            return header['value']
    return None

def main():
    service = get_gmail_service()
    if not service:
        return

    # Calcular fecha de hace 24 horas (en segundos epoch para mayor precisión o string YYYY/MM/DD)
    # La query de gmail 'after:' acepta timestamps en segundos o fechas YYYY/MM/DD.
    # Usaremos segundos para 24h exactas.
    one_day_ago = datetime.datetime.now() - datetime.timedelta(days=1)
    timestamp = int(one_day_ago.timestamp())
    
    query = f'after:{timestamp}'
    
    print(f"Buscando correos recibidos después de: {one_day_ago} (Timestamp: {timestamp})")
    print("-" * 50)

    try:
        # Llamar a la API de Gmail
        results = service.users().messages().list(userId='me', q=query).execute()
        messages = results.get('messages', [])

        if not messages:
            print('No se encontraron mensajes en las últimas 24 horas.')
        else:
            print(f"Se encontraron {len(messages)} mensajes.")
            for message in messages:
                msg = service.users().messages().get(userId='me', id=message['id']).execute()
                payload = msg.get('payload', {})
                headers = payload.get('headers', [])
                
                subject = get_header_value(headers, 'Subject')
                sender = get_header_value(headers, 'From')
                
                print(f"De: {sender}")
                print(f"Asunto: {subject}")
                print("-" * 30)

    except Exception as e:
        print(f'Ocurrió un error: {e}')

if __name__ == '__main__':
    main()
