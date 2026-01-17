# Plan de Implementación: Extracción Inteligente con Gemini

## Contexto
La extracción actual basada en RegEx es frágil y falla con formatos no estándar (ej: montos con separadores de miles europeos, formatos complejos). Además, la descripción es genérica.

## Objetivo
Reemplazar la lógica de `InvoiceParser` para usar **Vertex AI (Gemini 1.5 Flash)**.

## Pasos

1.  **Habilitar API**: Necesitamos habilitar `aiplatform.googleapis.com` en el proyecto GCP.
2.  **Actualizar Dependencias**: (Ya instalamos `google-cloud-aiplatform`).
3.  **Refactorizar `InvoiceParser`**:
    *   Mantener `pdfplumber` para extraer el texto crudo (es más rápido y barato que enviar la imagen, si el PDF es de texto).
    *   Enviar el texto a Gemini con un Prompt estructurado.
    *   Solicitar respuesta en JSON.
4.  **Prompt Design**:
    *   "Eres un experto contable. Analiza el siguiente texto de una factura."
    *   "Extrae: fecha (YYYY-MM-DD), monto_total (float), moneda."
    *   "Genera una descripción corta pero específica (ej: 'Factura de Servicios Cloud - Enero')."
    *   "Si no encuentras el dato, devuelve null."

## Validación
*   Re-procesar las facturas descargadas.
*   Verificar que la factura de "40mil" se lea correctamente.
