#!/usr/bin/env python3
import sys
from pypdf import PdfReader
from pathlib import Path

pdf_path = Path(sys.argv[1])
reader = PdfReader(pdf_path)

print("Metadatos del PDF:")
print("=" * 50)
if reader.metadata:
    for key, value in reader.metadata.items():
        print(f"{key}: {value}")
else:
    print("No hay metadatos disponibles")

print("\n" + "=" * 50)
print("Información adicional:")
print(f"Número de páginas: {len(reader.pages)}")

# Intentar extraer texto de la primera página
try:
    first_page = reader.pages[0]
    text = first_page.extract_text()
    print("\nTexto de la primera página (primeros 500 caracteres):")
    print("-" * 50)
    print(text[:500])
except Exception as e:
    print(f"Error al extraer texto: {e}")
