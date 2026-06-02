# Marcador PDF IESS

Herramienta para marcar/resaltar nombres en PDFs consolidados del IESS.

## Comandos

```bash
pip install PyMuPDF customtkinter
python marcar_pdf.py
```

## Dependencias

- `PyMuPDF` (importado como `fitz`) — motor de PDF.
- `customtkinter` — interfaz gráfica moderna (cross-platform).
- No hay `requirements.txt` — instalar manualmente.

## Arquitectura

- `marcar_pdf.py` — **único archivo**. No acepta argumentos CLI; solo funciona con interfaz gráfica (customtkinter).
- `MarcadorPDF` (clase interna) — motor que busca nombres en el PDF y aplica resaltado amarillo (`add_highlight_annot`). Búsqueda flexible: fallback a los dos primeros apellidos si el nombre completo no aparece.
- `MarcadorPDFApp` (clase interna) — GUI moderna: área de texto para pegar nombres, botones para seleccionar PDF de entrada/salida, resultados en vivo vía hilo (`threading.Thread`).
- `.claude/settings.local.json` contiene referencias Windows obsoletas (no funcionales).

## Flujo de uso

1. Pegar nombres en el área de texto (formato: `APELLIDO1 APELLIDO2 NOMBRE1 NOMBRE2`, una por línea, `#` para comentarios).
2. Seleccionar PDF de entrada.
3. Seleccionar destino del PDF marcado.
4. Presionar "Procesar PDF" — la interfaz muestra progreso en vivo.
5. Al finalizar, se genera `{nombre}_marcado_reporte.txt` junto al PDF de salida.

## Formato de nombres

- `APELLIDO1 APELLIDO2 NOMBRE1 NOMBRE2`
- Una línea por nombre.
- Líneas con `#` al inicio se ignoran.
- UTF-8.

## Salida

- PDF con resaltes amarillos.
- Reporte `{nombre}_marcado_reporte.txt` en el mismo directorio que el PDF de salida.
