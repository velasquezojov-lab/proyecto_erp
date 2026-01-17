# Arquitectura de Procesamiento de Facturas

Para cumplir con el objetivo de almacenar y procesar facturas, recomiendo la siguiente arquitectura usando **Google Cloud Platform (GCP)** como núcleo, aprovechando que ya tenemos configurada la autenticación.

## Diagrama de Flujo

1.  **Ingesta**: Python Script (Local/Nube) -> Conecta a Gmail/Outlook -> Descarga PDFs.
2.  **Almacenamiento (Raw)**: Guardar PDFs originales en **Google Cloud Storage (Buckets)**.
3.  **Procesamiento (ETL)**:
    *   Extraer texto de PDFs.
    *   Usar LLM (Gemini 1.5 Flash) para estructurar datos (Fecha, Descripción, Monto).
4.  **Almacenamiento (Estructurado)**: Guardar metadatos en **BigQuery**.

---

## Recomendación Paso a Paso

### 1. Descarga de Archivos (Paso Inmediato)
Actualmente solo leemos *metadata*. Necesitamos modificar el script para descargar físicamente los bytes del archivo `.pdf` a una carpeta temporal local.

### 2. Almacenamiento en Nube
Recomiendo **Google Cloud Storage (GCS)** por simplicidad.
*   **Por qué**: Integración nativa con las librerías que ya usamos.
*   **Acción**:
    1.  Habilitar API de Cloud Storage en tu proyecto GCP.
    2.  Crear un "Bucket" (ej: `facturas-plataforma-usuario`).
    3.  Subir los PDFs descargados ahí.

### 3. Extracción de Información (La parte "Inteligente")
Las facturas tienen formatos muy distintos. Usar expresiones regulares (Regex) es frágil.
**Recomendación**: Usar **Gemini 1.5 Flash** (vía API).
*   Es muy barato y rápido.
*   Le pasamos el PDF (o imagen) y le pedimos: *"Devuelve un JSON con {fecha, descripción, monto}"*.
*   Es mucho más robusto que configurar un OCR tradicional.

### 4. Base de Datos
*   **Fase Inicial**: Guardar los resultados en un archivo `NDJSON` (Newline Delimited JSON) en GCS o local.
*   **Fase Final**: Cargar ese JSON en **BigQuery** para hacer consultas SQL (`SELECT sum(monto) FROM facturas WHERE fecha...`).

## Plan de Acción Propuesto

1.  **Modificar `main.py`** para que descargue los archivos PDF a una carpeta `downloads/`.
2.  **Prueba de Concepto de Extracción**: Tomar uno de esos PDFs y usar una librería simple de Python (`pdfplumber`) para ver si podemos extraer el texto fácilmente.
    *   *Nota*: Si el PDF es una imagen (escaneado), necesitaremos sí o sí OCR/IA.
3.  **Conexión con GCS**: Crear el bucket y subir los archivos.

¿Te parece bien comenzar por el paso 1 (Descargar archivos) y 2 (Prueba de extracción local)?
