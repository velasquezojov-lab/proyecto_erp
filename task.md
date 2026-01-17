# Tareas del Proyecto: Plataforma Unificada de Facturas

Estado Global: [En Progreso]

## Fase 1: Conectividad y Extracción de Metadatos [Completado]
- [x] Configurar autenticación para BigQuery y Vertex AI
- [x] Reemplazar Regex con Vertex AI (Gemini 2.5 Flash Lite)
- [x] Extraer: `date`, `amount`, `currency`, `description` desde PDF
- [x] Definir Schema de BigQuery
- [x] Insertar datos extraídos en `facturas.gastos`
- [x] Verificar que los datos en BQ coincidan con los PDFs
- [x] Implementar descarga de adjuntos (PDFs) localmente
- [x] Prueba de concepto: Extracción de texto con pdfplumber

## Fase 2: Procesamiento y Almacenamiento [Completado]
- [x] **Configuración Cloud Storage (GCS)**:
    - [x] Habilitar API en GCP.
    - [x] Actualizar scopes de autenticación (Google).
    - [x] Implementar subida de archivos (blob upload).
    - [x] Verificar subida exitosa.
- [x] **Configuración BigQuery**:
    - [x] Habilitar API en GCP.
    - [x] Diseñar esquema de tabla (dataset: `facturas`, tabla: `gastos`).
    - [x] Implementar inserción de datos estructurados.
- [x] **Integración Pipeline**:
    - [x] Script único: Descargar -> Subir GCS -> Extraer -> Insertar BQ.

## Fase 3: Automatización y API (Futuro)
- [ ] Crear API (FastAPI) para consulta.
- [ ] Automatizar ejecución diaria (Cron/Cloud Function).
