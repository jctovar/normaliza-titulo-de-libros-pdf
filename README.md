# Normaliza Título

Script para renombrar archivos PDF usando el título extraído de sus metadatos o del contenido de la primera página.

## Características

- Extrae el título de los metadatos del PDF (`/Title`)
- Si no hay metadatos, analiza la primera página del PDF
- Ignora series editoriales (Springer Texts, Methods in Molecular Biology, etc.)
- Detecta y omite nombres de autores
- Limpia información de ediciones ("Second Edition", etc.)
- Sanitiza el nombre del archivo eliminando caracteres no permitidos
- Formato de salida: `{titulo}.pdf`

## Requisitos

- Python 3.13+
- `pypdf` (instalado automáticamente con `uv`)

## Instalación

```bash
# El proyecto usa uv para gestión de dependencias
uv sync
```

## Uso

### Modo dry-run (ver qué haría sin cambios)

```bash
uv run python rename_pdf.py --file "archivo.pdf" --dry-run
```

### Renombrar archivo

```bash
uv run python rename_pdf.py --file "archivo.pdf"
```

## Ejemplos

```bash
# Ver el nuevo nombre sin renombrar
uv run python rename_pdf.py --file "978-1-0716-1418-1.pdf" --dry-run
# Salida: [DRY RUN] Se renombraría a: An-Introduction-to-Statistical-Learning-with-Applications-in-R.pdf

# Renombrar el archivo
uv run python rename_pdf.py --file "978-1-0716-1418-1.pdf"
# Salida: ✓ Renombrado exitosamente a: An-Introduction-to-Statistical-Learning-with-Applications-in-R.pdf
```

## Utilidades adicionales

### Inspeccionar metadatos de un PDF

```bash
uv run python check_metadata.py "archivo.pdf"
```

Muestra los metadatos del PDF y el texto de la primera página.

## Limitaciones

- Si el PDF no tiene metadatos de título ni texto extraíble en la primera página, el script no podrá renombrarlo
- La extracción de texto funciona mejor con PDFs que tienen texto real (no imágenes escaneadas)
