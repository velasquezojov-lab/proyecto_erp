from connectors.microsoft_connector import MicrosoftConnector
import time

AZURE_CLIENT_ID = "75c6bed3-3bcc-4520-bb0d-8958b7a398e8"

def main():
    print("Iniciando autenticación Microsoft...")
    ms = MicrosoftConnector(client_id=AZURE_CLIENT_ID)
    # Esto imprimirá el código y esperará hasta que el usuario se autentique
    token = ms.authenticate()
    
    if token:
        print("¡AUTENTICACIÓN EXITOSA! Token guardado.")
    else:
        print("Falló la autenticación.")

if __name__ == "__main__":
    main()
