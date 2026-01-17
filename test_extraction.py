import pdfplumber
import os

DOWNLOAD_DIR = "downloads"

# Tomaremos el primer archivo que encontremos para la prueba
files = [f for f in os.listdir(DOWNLOAD_DIR) if f.endswith('.pdf')]
if not files:
    print("No hay archivos PDF en la carpeta downloads")
    exit()

target_file = os.path.join(DOWNLOAD_DIR, files[0])
print(f"--- Fichero de Prueba: {files[0]} ---")

try:
    with pdfplumber.open(target_file) as pdf:
        full_text = ""
        for page in pdf.pages:
            full_text += page.extract_text() + "\n"
        
        print("\n[CONTENIDO EXTRAÍDO]:")
        print(full_text)
        print("-" * 50)
        
        # Análisis simple (POC)
        lines = full_text.split('\n')
        total_found = False
        
        print("\n[ANÁLISIS PRELIMINAR]:")
        for line in lines:
            lower_line = line.lower()
            if 'fecha' in lower_line or 'date' in lower_line:
                print(f" Posible FECHA: {line.strip()}")
            if 'total' in lower_line or 'monto' in lower_line or 'amount' in lower_line:
                print(f" Posible MONTO: {line.strip()}")
                total_found = True
        
        if not total_found:
             print(" No se encontró palabra clave 'Total' o 'Monto'.")

except Exception as e:
    print(f"Error analizando PDF: {e}")
