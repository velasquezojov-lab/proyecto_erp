import sys
import json
import os
from google.cloud import bigquery
from connectors.google_connector import GoogleConnector
from connectors.microsoft_connector import MicrosoftConnector
from invoice_parser import InvoiceParser

AZURE_CLIENT_ID = "75c6bed3-3bcc-4520-bb0d-8958b7a398e8"
GCP_PROJECT_ID = "bubbly-stone-369500"
GCP_BUCKET_NAME = "facturas-plataforma-bubbly"
BQ_DATASET = "facturas"
BQ_TABLE = "gastos"

def main():
    print("="*60)
    print("      PLATAFORMA INTEGRADA DE FACTURACIÓN")
    print("      (Gmail + Outlook -> GCS -> BigQuery)")
    print("="*60)
    
    all_invoices = []
    
    # Inicializar conectores
    gmail = GoogleConnector(project_id=GCP_PROJECT_ID)
    creds = gmail.authenticate()
    parser = InvoiceParser(project_id=GCP_PROJECT_ID, credentials=creds)
    
    try:
        # Autenticar explícitamente para BigQuery también
        creds = gmail.authenticate()
        bq_client = bigquery.Client(credentials=creds, project=GCP_PROJECT_ID)
        table_ref = f"{GCP_PROJECT_ID}.{BQ_DATASET}.{BQ_TABLE}"
    except Exception as e:
        print(f"Error inicializando BigQuery: {e}")
        return

    # 1. Buscar en GMAIL
    print("\n--- 1. Buscando en GMAIL ---")
    try:
        g_msgs = gmail.get_messages(hours=24, subject_query="factura")
        if g_msgs:
            print(f"   Encontrados: {len(g_msgs)}")
            all_invoices.extend(g_msgs)
        else:
            print("   No se encontraron facturas recientes.")
    except Exception as e:
        print(f"Error en Gmail: {e}")

    # 2. Buscar en MICROSOFT
    print("\n--- 2. Buscando en MICROSOFT ---")
    try:
        ms = MicrosoftConnector(client_id=AZURE_CLIENT_ID)
        m_msgs = ms.get_messages(hours=24, subject_query="factura")
        if m_msgs:
             print(f"   Encontrados: {len(m_msgs)}")
             all_invoices.extend(m_msgs)
        else:
            print("   No se encontraron facturas recientes.")
    except Exception as e:
        print(f"Error en Microsoft: {e}")

    # 3. Procesar Pipeline Completo
    print("\n" + "="*60)
    print("--- 3. Ejecutando Pipeline ETL ---")
    
    success_count = 0
    DOWNLOAD_DIR = "downloads"
    if not os.path.exists(DOWNLOAD_DIR):
        os.makedirs(DOWNLOAD_DIR)
    
    for invoice in all_invoices:
        provider = invoice['provider']
        attachments = invoice.get('attachments', [])
        sender = invoice.get('sender', 'Unknown')
        
        # Seleccionar conector
        connector = gmail if provider == 'Google' else ms

        for att in attachments:
            filename = att['filename']
            att_id = att.get('attachmentId')
            
            # Filtro PDF
            if 'pdf' not in att['mimeType'].lower() and not filename.lower().endswith('.pdf'):
                continue

            print(f"\nProcesando: {filename} ({provider})")
            
            try:
                # A. Descargar
                safe_name = f"{provider}_{invoice['id']}_{filename}"
                file_path = f"{DOWNLOAD_DIR}/{safe_name}"
                
                # Evitar redescargar si ya existe para ahorrar tiempo en pruebas
                if not os.path.exists(file_path):
                    content = connector.download_attachment(invoice['id'], att_id)
                    if content:
                        with open(file_path, "wb") as f:
                            f.write(content)
                        print("   [x] Descargado localmente")
                    else:
                        print("   [!] Error descarga local")
                        continue
                else:
                    print("   [x] Archivo local ya existe")

                # B. Subir a GCS
                gcs_uri = gmail.upload_to_gcs(
                    bucket_name=GCP_BUCKET_NAME,
                    source_file_path=file_path,
                    destination_blob_name=f"raw/{safe_name}"
                )
                if not gcs_uri:
                     print("   [!] Fallo subida GCS")
                     continue

                # C. Extraer Información (Parsing)
                print("   [...] Analizando documento...")
                data = parser.parse(file_path)
                
                if data:
                    print(f"   [x] Datos extraídos: Fecha={data['date_extracted']}, Monto={data['amount_total']}")
                    
                    # D. Insertar en BigQuery
                    row_to_insert = {
                        "invoice_id": invoice['id'],
                        "provider": provider,
                        "date_extracted": data['date_extracted'],
                        "amount_total": data['amount_total'],
                        "currency": data['currency'],
                        "description": data['description'],
                        "sender_email": str(sender),
                        "filename": filename,
                        "gcs_uri": gcs_uri
                    }
                    
                    errors = bq_client.insert_rows_json(table_ref, [row_to_insert])
                    if errors == []:
                        print("   [x] Registro insertado en BigQuery")
                        success_count += 1
                    else:
                        print(f"   [!] Error insertando en BQ: {errors}")

            except Exception as e:
                print(f"   [!] Excepción: {e}")

    print("\n" + "="*60)
    print(f"PROCESAMIENTO FINALIZADO. Facturas insertadas: {success_count}")

if __name__ == "__main__":
    main()
