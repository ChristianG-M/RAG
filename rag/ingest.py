"""Carga y troceado (chunking) de la documentación local.

Lee los archivos .md / .txt de una carpeta y los parte en fragmentos
manejables, conservando el nombre del archivo de origen para poder citarlo.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

# Tamaño objetivo de cada fragmento (en caracteres) y solape entre fragmentos.
# Valores pequeños y deterministas: suficientes para una demo y reproducibles.
MAX_CHARS = 800
OVERLAP_CHARS = 120


@dataclass
class Chunk:
    """Un fragmento de documento listo para indexar y citar."""

    text: str
    source: str  # nombre del archivo de origen, p. ej. "02-planes-y-precios.md"
    index: int   # posición del fragmento dentro de su documento


def _split_text(text: str) -> list[str]:
    """Divide un texto en ventanas de ~MAX_CHARS respetando los párrafos."""
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: list[str] = []
    buffer = ""

    for para in paragraphs:
        # Si el párrafo cabe en el buffer actual, lo acumulamos.
        if len(buffer) + len(para) + 2 <= MAX_CHARS:
            buffer = f"{buffer}\n\n{para}" if buffer else para
            continue

        # El buffer está lleno: lo cerramos como un fragmento.
        if buffer:
            chunks.append(buffer)
        # Arrancamos un nuevo buffer con solape para no perder contexto.
        tail = buffer[-OVERLAP_CHARS:] if buffer else ""
        buffer = f"{tail}\n\n{para}".strip() if tail else para

        # Un párrafo más largo que MAX_CHARS se parte por la fuerza.
        while len(buffer) > MAX_CHARS:
            chunks.append(buffer[:MAX_CHARS])
            buffer = buffer[MAX_CHARS - OVERLAP_CHARS:]

    if buffer:
        chunks.append(buffer)
    return chunks


def load_chunks(docs_dir: str | Path) -> list[Chunk]:
    """Lee todos los documentos de `docs_dir` y devuelve la lista de fragmentos."""
    docs_path = Path(docs_dir)
    files = sorted(p for p in docs_path.glob("**/*") if p.suffix in {".md", ".txt"})

    chunks: list[Chunk] = []
    for file in files:
        text = file.read_text(encoding="utf-8")
        for i, fragment in enumerate(_split_text(text)):
            chunks.append(Chunk(text=fragment, source=file.name, index=i))
    return chunks
