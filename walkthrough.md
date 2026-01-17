# Guía de Uso: Plataforma de Facturas Unificada

Este documento explica cómo utilizar la plataforma para procesar facturas de Gmail y Microsoft (Outlook/Hotmail), subirlas a Google Cloud Storage e indexarlas en BigQuery.

## 1. Requisitos Previos

*   Entorno Virtual Python activado (`source venv/bin/activate`).
*   Credenciales de Google (`credentials.json`) y Microsoft (Azure App ID).
*   APIs de GCP habilitadas: Cloud Storage, BigQuery.

## 2. Ejecución del Pipeline

Para ejecutar el proceso completo (Busca -> Descarga -> Sube -> Extrae -> Guarda):

```bash
source venv/bin/activate
python main.py
```

### ¿Qué hace `main.py`?
1.  Busca correos en las últimas 24h con asunto "factura".
2.  Descarga los adjuntos PDF a la carpeta `downloads/`.
3.  Sube una copia "cruda" a Google Cloud Storage (`gs://facturas-plataforma-bubbly/raw/`).
### 3. Extracción Inteligente con Vertex AI (Gemini 2.5)

El sistema utiliza **Gemini 2.5 Flash Lite** (vía REST API) para analizar los PDFs.
- **Sin Reglas Fijas**: No usa Regex. La IA "lee" la factura como un humano.
- **Multimodal**: Procesa el archivo PDF real (no solo texto extraído).
- **Datos Extraídos**:
  - Fecha de emisión
  - Monto Total
  - Moneda
  - Descripción semántica (ej: "Limpieza Dental" en lugar de códigos raros)

### 4. Almacenamiento Estructurado

Los datos se guardan en **BigQuery** (`facturas.gastos`):
| Campo | Tipo | Descripción |
| :--- | :--- | :--- |
| `invoice_id` | STRING | ID único de la factura |
| `date_extracted` | DATE | Fecha encontrada en el documento |
| `amount_total` | FLOAT | Total a pagar |
| `currency` | STRING | USD, EUR, etc. |
| `description` | STRING | Resumen generado por la IA |
| `gcs_uri` | STRING | Link al archivo original en la nube |

## ✅ Verificación y Resultados

Para ver los datos procesados, ejecuta el script de verificación:
```bash
python verify_bq.py
```

**Ejemplo de Resultados Reales (Obtenidos en pruebas):**
```text
PROVEEDOR  | FECHA        | MONTO      | DESCRIPCIÓN
--------------------------------------------------------------
Microsoft  | 2026-01-09   | $100.00    | Max plan - 5x
Microsoft  | 2025-07-07   | $40000.00  | Limpieza dental
Google     | 2026-01-06   | $100.00    | Max plan - 5x
```

## 🛠 Solución de Problemas Comunes

1. **Error de Autenticación (401/403)**:
   - Asegúrate de que `token.json` sea válido. Si falla, bórralo y vuelve a ejecutar `main.py` para re-autenticarte en el navegador.

2. **Error de Modelo IA (404)**:
   - El sistema usa `gemini-2.5-flash-lite`. Si este modelo cambia de nombre o región, edita `invoice_parser.py` y actualiza la variable `self.model_id`.

3. **Quota Exceeded**:
   - Si procesas miles de facturas, podrías llegar al límite de la API gratuita. Revisa la consola de Google Cloud.
