from google.cloud import bigquery
from connectors.google_connector import GoogleConnector

PROJECT_ID = "bubbly-stone-369500"
DATASET_ID = "facturas"
TABLE_ID = "gastos"

def create_bigquery_infrastructure():
    print("--- Configurando BigQuery ---")
    
    # Reutilizamos el conector para obtener credenciales válidas
    connector = GoogleConnector(project_id=PROJECT_ID)
    creds = connector.authenticate()
    
    if not creds:
        print("Error: No se pudieron obtener credenciales.")
        return

    client = bigquery.Client(credentials=creds, project=PROJECT_ID)

    # 1. Crear Dataset
    dataset_ref = f"{PROJECT_ID}.{DATASET_ID}"
    try:
        client.get_dataset(dataset_ref)
        print(f"Dataset '{DATASET_ID}' ya existe.")
    except Exception:
        print(f"Creando dataset '{DATASET_ID}'...")
        dataset = bigquery.Dataset(dataset_ref)
        dataset.location = "US"
        client.create_dataset(dataset)
        print("Dataset creado exitosamente.")

    # 2. Crear Tabla
    table_ref = f"{PROJECT_ID}.{DATASET_ID}.{TABLE_ID}"
    
    schema = [
        bigquery.SchemaField("invoice_id", "STRING", mode="REQUIRED"),
        bigquery.SchemaField("provider", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("date_extracted", "DATE", mode="NULLABLE"),
        bigquery.SchemaField("amount_total", "FLOAT", mode="NULLABLE"),
        bigquery.SchemaField("currency", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("description", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("sender_email", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("filename", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("gcs_uri", "STRING", mode="NULLABLE"),
        bigquery.SchemaField("processed_at", "TIMESTAMP", mode="NULLABLE", default_value_expression="CURRENT_TIMESTAMP()"),
    ]

    try:
        client.get_table(table_ref)
        print(f"Tabla '{TABLE_ID}' ya existe.")
    except Exception:
        print(f"Creando tabla '{TABLE_ID}'...")
        table = bigquery.Table(table_ref, schema=schema)
        client.create_table(table)
        print("Tabla creada exitosamente.")
        
    print("\nInfraestructura de Datos lista.")

if __name__ == "__main__":
    create_bigquery_infrastructure()
