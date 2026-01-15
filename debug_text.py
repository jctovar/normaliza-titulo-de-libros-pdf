#!/usr/bin/env python3
import sys
from pypdf import PdfReader
from pathlib import Path

pdf_path = Path(sys.argv[1])
reader = PdfReader(pdf_path)
first_page = reader.pages[0]
text = first_page.extract_text()

lines = [line.strip() for line in text.split('\n') if line.strip()]

print("Primeras 20 líneas del PDF:")
print("=" * 60)
for i, line in enumerate(lines[:20], 1):
    print(f"{i:2d}. [{len(line.split()):2d} palabras] {line}")
