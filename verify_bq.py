from google.cloud import bigquery
from connectors.google_connector import GoogleConnector

PROJECT_ID = "bubbly-stone-369500"
DATASET_ID = "facturas"
TABLE_ID = "gastos"

def verify_data():
    print("--- Verificando Datos en BigQuery ---")
    
    connector = GoogleConnector(project_id=PROJECT_ID)
    creds = connector.authenticate()
    client = bigquery.Client(credentials=creds, project=PROJECT_ID)

    query = f"""
        SELECT 
            invoice_id, 
            provider, 
            date_extracted, 
            amount_total, 
            description 
        FROM `{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}`
        ORDER BY processed_at DESC
        LIMIT 10
    """
    
    try:
        query_job = client.query(query)
        print(f"Ejecutando Query: {query}")
        print("\nRESULTADOS:")
        print("-" * 80)
        print(f"{'PROVEEDOR':<10} | {'FECHA':<12} | {'MONTO':<10} | {'DESCRIPCIÓN'}")
        print("-" * 80)
        
        rows = list(query_job.result())
        if not rows:
            print("No se encontraron filas.")
        
        for row in rows:
            date_str = str(row.date_extracted) if row.date_extracted else "N/A"
            print(f"{row.provider:<10} | {date_str:<12} | ${row.amount_total:<9.2f} | {row.description}")
            
    except Exception as e:
        print(f"Error consultando BigQuery: {e}")

if __name__ == "__main__":
    verify_data()
