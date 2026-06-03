"""Generación de respuestas con Claude usando Citations + prompt caching.

Los fragmentos recuperados se envían como bloques `document` con citations
activadas: Claude responde citando el texto exacto de cada fuente. El prompt
se ordena con el contenido estable primero (instrucciones del sistema y
documentos) y la pregunta variable al final, para aprovechar el prompt caching.
"""

from __future__ import annotations

from dataclasses import dataclass

from .ingest import Chunk

# Opus 4.8: el modelo Claude más capaz. ID exacto, sin sufijos de fecha.
MODEL = "claude-opus-4-8"
MAX_TOKENS = 2048

SYSTEM_PROMPT = (
    "Eres el asistente de documentación de Nimbus Cloud. Responde únicamente "
    "con la información contenida en los documentos proporcionados. Si la "
    "respuesta no está en los documentos, dilo con claridad en lugar de "
    "inventarla. Cita siempre la fuente. Responde en español, de forma breve "
    "y concreta."
)


@dataclass
class Citation:
    """Una cita devuelta por Claude, lista para mostrar en la UI."""

    document_title: str
    cited_text: str


def build_request(question: str, chunks: list[tuple[Chunk, float]]) -> dict:
    """Construye los kwargs para client.messages.stream()."""
    document_blocks = []
    for chunk, _score in chunks:
        document_blocks.append(
            {
                "type": "document",
                "source": {
                    "type": "text",
                    "media_type": "text/plain",
                    "data": chunk.text,
                },
                "title": chunk.source,
                "citations": {"enabled": True},
            }
        )

    # Prompt caching: marcamos el último bloque de documento como punto de
    # cacheo. Todo el prefijo estable (system + documentos) queda cacheado;
    # la pregunta, que varía en cada turno, va después y no rompe la caché.
    if document_blocks:
        document_blocks[-1]["cache_control"] = {"type": "ephemeral"}

    content = document_blocks + [{"type": "text", "text": question}]

    return {
        "model": MODEL,
        "max_tokens": MAX_TOKENS,
        "system": [{"type": "text", "text": SYSTEM_PROMPT}],
        "messages": [{"role": "user", "content": content}],
    }


def extract_citations(message) -> list[Citation]:
    """Extrae las citas de la respuesta final de Claude."""
    citations: list[Citation] = []
    seen: set[tuple[str, str]] = set()
    for block in message.content:
        if getattr(block, "type", None) != "text":
            continue
        for cit in getattr(block, "citations", None) or []:
            title = getattr(cit, "document_title", None) or "documento"
            cited = getattr(cit, "cited_text", "") or ""
            key = (title, cited)
            if key in seen:
                continue
            seen.add(key)
            citations.append(Citation(document_title=title, cited_text=cited.strip()))
    return citations
