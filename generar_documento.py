"""Genera la documentación de la demo RAG en formato Word (.docx).

Crea 'Documentacion-Demo-RAG.docx' con todo el contenido explicado y
marcadores claros donde insertar capturas de pantalla.

Uso:
    pip install python-docx
    python generar_documento.py
"""

from __future__ import annotations

from datetime import date

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

ACCENT = RGBColor(0x2E, 0x6E, 0x9E)
MUTED = RGBColor(0x66, 0x66, 0x66)


def add_screenshot_placeholder(doc: Document, numero: int, descripcion: str) -> None:
    """Inserta un marcador visible para colocar una captura de pantalla."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"[ 📷 CAPTURA {numero} — {descripcion} ]")
    run.italic = True
    run.font.color.rgb = MUTED
    run.font.size = Pt(10)
    hint = doc.add_paragraph()
    hint.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hr = hint.add_run("(Reemplaza esta línea por la imagen)")
    hr.italic = True
    hr.font.color.rgb = MUTED
    hr.font.size = Pt(8)


def add_caption(doc: Document, texto: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(f"Figura: {texto}")
    run.italic = True
    run.font.size = Pt(9)
    run.font.color.rgb = MUTED


def build() -> None:
    doc = Document()

    # Estilo base
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    # ---------------------------------------------------------------- Portada
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("Demo de RAG con IA")
    r.bold = True
    r.font.size = Pt(28)
    r.font.color.rgb = ACCENT

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rs = sub.add_run("Consulta de documentación en lenguaje natural\n"
                     "con recuperación, citas verificables y Claude Opus 4.8")
    rs.font.size = Pt(14)
    rs.font.color.rgb = MUTED

    doc.add_paragraph()
    meta = doc.add_paragraph()
    meta.alignment = WD_ALIGN_PARAGRAPH.CENTER
    meta.add_run(f"Documento técnico y guía de demostración\n"
                 f"Fecha: {date.today().strftime('%d/%m/%Y')}").font.size = Pt(11)

    doc.add_page_break()

    # ---------------------------------------------------------- 1. Introducción
    doc.add_heading("1. Introducción y objetivo", level=1)
    doc.add_paragraph(
        "Este documento describe una demostración funcional de un sistema de "
        "RAG (Retrieval-Augmented Generation, o generación aumentada por "
        "recuperación). El objetivo es mostrar, de forma breve pero integral, "
        "cómo una aplicación de inteligencia artificial puede responder "
        "preguntas en lenguaje natural sobre un conjunto de documentos internos, "
        "citando siempre la fuente exacta y evitando inventar información."
    )
    doc.add_paragraph(
        "La demo está construida con Python, una interfaz web en Streamlit y el "
        "modelo Claude Opus 4.8 de Anthropic. Utiliza un conjunto de documentos "
        "de ejemplo sobre un producto SaaS ficticio llamado «Nimbus Cloud»."
    )

    # ------------------------------------------------------------ 2. Qué es RAG
    doc.add_heading("2. ¿Qué es RAG?", level=1)
    doc.add_paragraph(
        "RAG combina dos capacidades. Primero, un componente de RECUPERACIÓN "
        "busca, dentro de una base de conocimiento, los fragmentos de texto más "
        "relevantes para la pregunta del usuario. Después, un modelo de lenguaje "
        "GENERA la respuesta usando exclusivamente esos fragmentos como contexto."
    )
    doc.add_paragraph(
        "La ventaja frente a usar un modelo «a secas» es doble: las respuestas se "
        "basan en información propia y actualizada (no solo en el conocimiento de "
        "entrenamiento del modelo), y pueden citar la fuente, lo que las hace "
        "verificables y reduce drásticamente las alucinaciones."
    )

    # -------------------------------------------------------- 3. Arquitectura
    doc.add_heading("3. Arquitectura de la solución", level=1)
    doc.add_paragraph(
        "El flujo de una consulta atraviesa cuatro etapas:"
    )
    for paso, desc in [
        ("Indexación", "al iniciar, los documentos se leen, se trocean en "
         "fragmentos (chunks) y se convierten en vectores que se guardan en un "
         "índice en memoria."),
        ("Recuperación", "la pregunta del usuario se vectoriza y se compara por "
         "similitud coseno con los fragmentos; se seleccionan los más cercanos."),
        ("Generación", "los fragmentos seleccionados se envían a Claude como "
         "contexto, junto con instrucciones para responder solo con ellos y citar."),
        ("Presentación", "se muestra la respuesta en streaming, las fuentes "
         "citadas y las métricas de uso de tokens (incluido el ahorro por caché)."),
    ]:
        p = doc.add_paragraph(style="List Number")
        p.add_run(f"{paso}: ").bold = True
        p.add_run(desc)
    add_screenshot_placeholder(doc, 1, "Pantalla principal con la barra lateral "
                               "(modelo, motor de recuperación y documentos)")
    add_caption(doc, "Vista inicial de la aplicación en localhost:8501")

    # --------------------------------------------------------- 4. Componentes
    doc.add_heading("4. Componentes del proyecto", level=1)
    tabla = doc.add_table(rows=1, cols=2)
    tabla.style = "Light Grid Accent 1"
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = tabla.rows[0].cells
    hdr[0].paragraphs[0].add_run("Archivo / carpeta").bold = True
    hdr[1].paragraphs[0].add_run("Función").bold = True
    for archivo, funcion in [
        ("docs/", "Documentación de ejemplo (5 archivos Markdown)."),
        ("rag/ingest.py", "Carga y troceado de los documentos."),
        ("rag/retriever.py", "Indexación y recuperación por similitud "
         "(embeddings semánticos con fallback a TF-IDF)."),
        ("rag/answer.py", "Construye la petición a Claude con citas y caching."),
        ("app.py", "Interfaz de chat en Streamlit."),
        ("check_token.py", "Verifica que la clave de API funcione."),
        ("requirements.txt", "Dependencias del proyecto."),
    ]:
        row = tabla.add_row().cells
        row[0].paragraphs[0].add_run(archivo).font.name = "Consolas"
        row[1].paragraphs[0].add_run(funcion)

    # ------------------------------------------------------- 5. Requisitos
    doc.add_heading("5. Requisitos e instalación", level=1)
    doc.add_paragraph(
        "Requisitos: Python 3.10 o superior, una clave de API de Anthropic y "
        "conexión a internet. Pasos en Windows (PowerShell):"
    )
    for cmd in [
        "python -m venv .venv",
        ".\\.venv\\Scripts\\Activate.ps1",
        "pip install -r requirements.txt",
        "copy .env.example .env   # luego edita .env con tu clave",
    ]:
        p = doc.add_paragraph(cmd, style="No Spacing")
        p.runs[0].font.name = "Consolas"
        p.runs[0].font.size = Pt(10)
    doc.add_paragraph(
        "Nota: por defecto la recuperación usa TF-IDF (instalación ligera, sin "
        "descargas). Para usar embeddings semánticos reales se puede instalar "
        "«sentence-transformers»; el sistema lo detecta automáticamente."
    )

    # -------------------------------------------------- 6. Validación token
    doc.add_heading("6. Validación de la clave de API", level=1)
    doc.add_paragraph(
        "Antes de usar la aplicación conviene verificar que la clave funcione. "
        "El script check_token.py hace una llamada mínima y reporta el resultado:"
    )
    p = doc.add_paragraph("python check_token.py", style="No Spacing")
    p.runs[0].font.name = "Consolas"
    doc.add_paragraph(
        "Un resultado «✅ ¡Clave válida!» confirma que se puede continuar. "
        "Los errores 401 (clave inválida) o 403 (sin permiso para el modelo) se "
        "informan de forma explícita."
    )
    add_screenshot_placeholder(doc, 2, "Salida de check_token.py mostrando la "
                               "clave válida")

    # -------------------------------------------------- 7. Ejecución
    doc.add_heading("7. Ejecución de la demo", level=1)
    doc.add_paragraph("Con el entorno preparado, se inicia la aplicación con:")
    p = doc.add_paragraph("streamlit run app.py", style="No Spacing")
    p.runs[0].font.name = "Consolas"
    doc.add_paragraph(
        "Se abrirá el navegador en http://localhost:8501. Conviene recargar la "
        "página para iniciar con el chat vacío antes de grabar."
    )

    # -------------------------------------------------- 8. Guion de la prueba
    doc.add_heading("8. Guion de la prueba paso a paso", level=1)
    doc.add_paragraph(
        "A continuación se documenta la secuencia de la demostración. Cada paso "
        "indica la acción realizada y lo que ocurre técnicamente por detrás."
    )

    escenas = [
        ("Paso 1 — Presentación",
         "Se muestra la barra lateral, que resume el modelo en uso "
         "(claude-opus-4-8), el motor de recuperación, el número de fragmentos "
         "indexados y los documentos cargados.",
         "En esta fase los documentos ya están troceados y vectorizados en "
         "memoria; todavía no interviene el modelo de lenguaje.",
         "Barra lateral con la ficha técnica de la demo"),
        ("Paso 2 — Pregunta de un dato concreto",
         "Se escribe: «¿Cuánto cuesta el plan Enterprise y qué incluye?» y se "
         "observa la respuesta apareciendo en streaming. Al terminar, se abre el "
         "bloque «Fuentes citadas».",
         "La pregunta se vectoriza, se recuperan los 4 fragmentos más similares "
         "y se envían a Claude como bloques de documento con citas activadas. La "
         "respuesta incluye citas reales que apuntan a 02-planes-y-precios.md.",
         "Respuesta a la pregunta de precios con el bloque de fuentes citadas abierto"),
        ("Paso 3 — Pregunta de un procedimiento",
         "Se escribe: «¿Cómo roto una clave de API sin cortar el servicio?». La "
         "respuesta es una lista de pasos ordenados.",
         "El sistema recupera el fragmento sobre rotación de claves de "
         "04-api-y-autenticacion.md. Como las instrucciones obligan a responder "
         "solo con los documentos, el modelo reproduce el procedimiento sin improvisar.",
         "Respuesta con los pasos de rotación de clave y su cita"),
        ("Paso 4 — Prompt caching",
         "Se repite la misma pregunta del Paso 2. Se observa que la métrica "
         "«Caché leída» pasa a ser mayor que cero.",
         "La petición coloca un punto de cacheo tras los documentos. Al repetirse "
         "el prefijo (instrucciones + documentos), Anthropic lo sirve desde caché: "
         "esos tokens se cobran a aproximadamente el 10 % del precio y la "
         "respuesta comienza antes.",
         "Panel de métricas mostrando «Caché leída» mayor que cero"),
        ("Paso 5 — Control de alucinaciones",
         "Se escribe una pregunta fuera del alcance: «¿Nimbus tiene una "
         "aplicación para iPhone?». El asistente indica que esa información no "
         "está en la documentación.",
         "La recuperación no encuentra contenido relevante y las instrucciones "
         "prohíben responder fuera de los documentos, de modo que el modelo "
         "reconoce el vacío de información en lugar de fabricar una respuesta.",
         "Respuesta indicando que la información no está documentada"),
    ]

    for idx, (titulo, accion, tecnico, captura) in enumerate(escenas, start=3):
        doc.add_heading(titulo, level=2)
        pa = doc.add_paragraph()
        pa.add_run("Acción: ").bold = True
        pa.add_run(accion)
        pt = doc.add_paragraph()
        pt.add_run("Qué ocurre técnicamente: ").bold = True
        pt.add_run(tecnico)
        add_screenshot_placeholder(doc, idx, captura)

    # -------------------------------------------------- 9. Tabla resumen
    doc.add_heading("9. Tabla resumen de la prueba", level=1)
    resumen = doc.add_table(rows=1, cols=4)
    resumen.style = "Light Grid Accent 1"
    resumen.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = resumen.rows[0].cells
    for i, t in enumerate(["#", "Pregunta", "Documento fuente", "Qué demuestra"]):
        hdr[i].paragraphs[0].add_run(t).bold = True
    filas = [
        ("1", "¿Cuánto cuesta el plan Enterprise y qué incluye?",
         "02-planes-y-precios.md", "Recuperación + cita de un dato"),
        ("2", "¿Cómo roto una clave de API sin cortar el servicio?",
         "04-api-y-autenticacion.md", "Extracción de un procedimiento"),
        ("3", "(repetir la pregunta 1)", "02-planes-y-precios.md",
         "Prompt caching (caché leída > 0)"),
        ("4", "¿Nimbus tiene una aplicación para iPhone?", "— (ninguno)",
         "Control de alucinaciones"),
    ]
    for fila in filas:
        cells = resumen.add_row().cells
        for i, val in enumerate(fila):
            cells[i].paragraphs[0].add_run(val)

    # -------------------------------------------------- 10. Conceptos técnicos
    doc.add_heading("10. Conceptos técnicos demostrados", level=1)
    for concepto, desc in [
        ("Recuperación por similitud", "selección de los fragmentos más "
         "relevantes mediante vectores y similitud coseno."),
        ("Citas verificables", "uso de la función nativa de Citations de "
         "Anthropic; las citas las genera el propio modelo y apuntan al texto fuente."),
        ("Prompt caching", "reutilización del contexto estable para reducir "
         "costo y latencia en consultas repetidas."),
        ("Mitigación de alucinaciones", "instrucciones de sistema que limitan al "
         "modelo a responder solo con la documentación proporcionada."),
        ("Streaming", "la respuesta se muestra token a token para una mejor "
         "experiencia de usuario."),
    ]:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(f"{concepto}: ").bold = True
        p.add_run(desc)

    # -------------------------------------------------- 11. Seguridad
    doc.add_heading("11. Consideraciones de seguridad", level=1)
    doc.add_paragraph(
        "La clave de API debe guardarse en el archivo .env (excluido del control "
        "de versiones mediante .gitignore) y nunca en el archivo de ejemplo "
        ".env.example ni en el código fuente. Si una clave se expone, debe "
        "rotarse de inmediato desde la consola de Anthropic."
    )

    # -------------------------------------------------- 12. Escalar
    doc.add_heading("12. Cómo escalar a producción", level=1)
    doc.add_paragraph(
        "Esta demo usa un índice en memoria y embeddings locales, suficiente "
        "para un conjunto pequeño de documentos. Para producción se recomienda "
        "sustituir el índice por una base de datos vectorial (por ejemplo "
        "pgvector o Qdrant), usar un proveedor de embeddings gestionado y añadir "
        "control de acceso, observabilidad y evaluación continua de la calidad "
        "de las respuestas."
    )

    # -------------------------------------------------- 13. Conclusión
    doc.add_heading("13. Conclusión", level=1)
    doc.add_paragraph(
        "La demostración cubre el ciclo completo de un sistema RAG: indexación "
        "de documentos, recuperación por similitud, generación de respuestas con "
        "citas verificables, optimización mediante caching y control de "
        "alucinaciones. Todo ello con Claude Opus 4.8 y una base de código "
        "compacta y mantenible."
    )

    salida = "Documentacion-Demo-RAG.docx"
    doc.save(salida)
    print(f"Documento generado: {salida}")


if __name__ == "__main__":
    build()
