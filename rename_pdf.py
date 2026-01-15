#!/usr/bin/env python3
"""
Script para renombrar archivos PDF usando el título extraído de los metadatos.
Renombra el archivo al formato: {titulo}.pdf
"""

import argparse
import sys
from pathlib import Path
from pypdf import PdfReader
import re


def sanitize_filename(text: str) -> str:
    """
    Sanitiza el texto para usarlo como nombre de archivo.
    Elimina caracteres no permitidos y espacios múltiples.
    """
    if not text:
        return ""

    # Eliminar caracteres no permitidos en nombres de archivo
    text = re.sub(r'[<>:"/\\|?*]', '', text)
    # Reemplazar múltiples espacios por uno solo
    text = re.sub(r'\s+', ' ', text)
    # Eliminar espacios al inicio y final
    text = text.strip()
    # Reemplazar espacios por guiones
    text = text.replace(' ', '-')

    return text


def extract_from_first_page(pdf_path: Path) -> dict:
    """
    Intenta extraer el título del texto de la primera página del PDF.
    Usa heurísticas para identificar el título real ignorando series, autores, etc.

    Args:
        pdf_path: Ruta al archivo PDF

    Returns:
        Dict con las claves 'author' y 'title'
    """
    try:
        reader = PdfReader(pdf_path)
        first_page = reader.pages[0]
        text = first_page.extract_text()

        lines = [line.strip() for line in text.split('\n') if line.strip()]

        title = None
        author = None

        # Patrones a ignorar (series editoriales, colecciones)
        ignore_patterns = [
            r'^springer\s+texts?\s+in',
            r'^methods\s+in\s+molecular\s+biology',
            r'^lecture\s+notes\s+in',
            r'^apress',
            r'^o\'?reilly',
            r'^packt',
            r'^\d+$',  # Solo números
        ]

        # Patrón de nombre de autor: nombre y apellido (2-4 palabras capitalizadas)
        # Excluimos artículos comunes en inglés que podrían confundirse
        author_pattern = r'^[A-Z][a-z]+(?:\s+[A-Z]\.?)?(?:\s+[A-Z][a-z]+)+$'
        # Palabras que NO son nombres de autor
        non_author_words = ['an', 'the', 'to', 'in', 'of', 'and', 'for', 'with', 'on']

        # Palabras que indican fin del título
        stop_words = ['edition', 'published', 'press', 'foreword', 'preface', 
                      'copyright', 'editor', 'editors', 'author', 'authors']

        # Encontrar el título
        title_lines = []
        found_title_start = False

        for i, line in enumerate(lines[:15]):
            line_lower = line.lower()

            # Ignorar líneas que coincidan con patrones a ignorar
            if any(re.match(pattern, line_lower) for pattern in ignore_patterns):
                continue

            # Si la línea es un nombre de autor (2-4 palabras capitalizadas), saltar
            if re.match(author_pattern, line):
                # Verificar que la primera palabra no sea un artículo/preposición
                first_word = line.split()[0].lower()
                if first_word not in non_author_words:
                    # Si ya tenemos líneas de título, probablemente encontramos al autor
                    if title_lines:
                        break
                    # Si no tenemos título aún, saltar esta línea (es el autor antes del título)
                    continue

            # Detener si encontramos palabras de parada
            if any(keyword in line_lower for keyword in stop_words):
                break

            # Detectar inicio del título: líneas que parecen título
            # (comienzan con artículo, son cortas y descriptivas, etc.)
            is_title_line = (
                len(line.split()) >= 1 and
                not line.endswith(':') and
                len(line) < 100
            )

            if is_title_line:
                title_lines.append(line)
                found_title_start = True
                
                # Si encontramos "with Applications" o similar, incluir y detener
                if 'with applications' in line_lower or 'with examples' in line_lower:
                    break

        # Combinar líneas del título
        if title_lines:
            title = ' '.join(title_lines)
            
            # Limpiar: si tiene "with Applications in X", mantenerlo pero limpiar el resto
            # Patrón para detectar subtítulos que no son parte del título principal
            title = re.sub(r'\s+Second\s+Edition.*$', '', title, flags=re.IGNORECASE)
            title = re.sub(r'\s+Third\s+Edition.*$', '', title, flags=re.IGNORECASE)
            title = re.sub(r'\s+\d+(?:st|nd|rd|th)\s+Edition.*$', '', title, flags=re.IGNORECASE)

        return {
            'author': author,
            'title': title
        }
    except Exception as e:
        print(f"Error al extraer texto de la primera página: {e}", file=sys.stderr)
        return {'author': None, 'title': None}


def extract_pdf_metadata(pdf_path: Path) -> dict:
    """
    Extrae los metadatos (autor y título) de un archivo PDF.
    Si no están en los metadatos, intenta extraerlos de la primera página.

    Args:
        pdf_path: Ruta al archivo PDF

    Returns:
        Dict con las claves 'author' y 'title'
    """
    try:
        reader = PdfReader(pdf_path)
        metadata = reader.metadata

        author = None
        title = None

        # Intentar obtener de metadatos primero
        if metadata is not None:
            author = metadata.get('/Author', None)
            title = metadata.get('/Title', None)

            if author:
                author = author.strip()
            if title:
                title = title.strip()

        # Si no hay metadatos, intentar extraer de la primera página
        if not author or not title:
            print("Intentando extraer información de la primera página...")
            page_data = extract_from_first_page(pdf_path)

            if not author and page_data['author']:
                author = page_data['author']
                print(f"  Autor extraído del texto: {author}")

            if not title and page_data['title']:
                title = page_data['title']
                print(f"  Título extraído del texto: {title}")

        return {
            'author': author,
            'title': title
        }
    except Exception as e:
        print(f"Error al leer el PDF: {e}", file=sys.stderr)
        return {'author': None, 'title': None}


def rename_pdf(pdf_path: Path, dry_run: bool = False) -> bool:
    """
    Renombra un archivo PDF usando el formato {titulo}.pdf

    Args:
        pdf_path: Ruta al archivo PDF
        dry_run: Si es True, solo muestra qué haría sin renombrar

    Returns:
        True si el renombrado fue exitoso, False en caso contrario
    """
    if not pdf_path.exists():
        print(f"Error: El archivo '{pdf_path}' no existe.", file=sys.stderr)
        return False

    if not pdf_path.is_file():
        print(f"Error: '{pdf_path}' no es un archivo.", file=sys.stderr)
        return False

    if pdf_path.suffix.lower() != '.pdf':
        print(f"Error: '{pdf_path}' no es un archivo PDF.", file=sys.stderr)
        return False

    print(f"Procesando: {pdf_path.name}")

    # Extraer metadatos
    metadata = extract_pdf_metadata(pdf_path)
    author = metadata['author']
    title = metadata['title']

    if not title:
        print(f"Advertencia: No se encontró el título en metadatos ni en la primera página")
        print("Error: No se puede renombrar sin título.", file=sys.stderr)
        return False

    # Sanitizar título
    title_clean = sanitize_filename(title)

    # Crear nuevo nombre
    new_name = f"{title_clean}.pdf"
    new_path = pdf_path.parent / new_name

    # Verificar si el archivo ya existe
    if new_path.exists() and new_path != pdf_path:
        print(f"Error: Ya existe un archivo con el nombre '{new_name}'.", file=sys.stderr)
        return False

    if new_path == pdf_path:
        print(f"El archivo ya tiene el nombre correcto: {new_name}")
        return True

    # Renombrar
    if dry_run:
        print(f"[DRY RUN] Se renombraría a: {new_name}")
    else:
        try:
            pdf_path.rename(new_path)
            print(f"✓ Renombrado exitosamente a: {new_name}")
        except Exception as e:
            print(f"Error al renombrar el archivo: {e}", file=sys.stderr)
            return False

    return True


def main():
    parser = argparse.ArgumentParser(
        description='Renombra archivos PDF usando el título extraído de los metadatos.'
    )
    parser.add_argument(
        '--file',
        type=str,
        required=True,
        help='Ruta al archivo PDF a renombrar'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Muestra qué haría sin realizar cambios'
    )

    args = parser.parse_args()

    pdf_path = Path(args.file)
    success = rename_pdf(pdf_path, dry_run=args.dry_run)

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
