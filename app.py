"""Demo RAG: consulta documentación con IA (Streamlit + Claude).

Flujo:
  1. Carga y trocea los documentos de ./docs
  2. Recupera los fragmentos más relevantes para la pregunta (embeddings/TF-IDF)
  3. Claude Opus 4.8 responde citando la fuente exacta (API de Citations)
  4. Se muestra el uso de tokens, incluido el ahorro por prompt caching
"""

from __future__ import annotations

import os
from pathlib import Path

import anthropic
import streamlit as st
from dotenv import load_dotenv

from rag.answer import build_request, extract_citations
from rag.ingest import load_chunks
from rag.retriever import Retriever

load_dotenv()

DOCS_DIR = Path(__file__).parent / "docs"
TOP_K = 4

st.set_page_config(page_title="Nimbus Docs · RAG con IA", page_icon="📚", layout="wide")


@st.cache_resource(show_spinner="Indexando documentación…")
def get_retriever() -> Retriever:
    """Carga e indexa los documentos una sola vez por sesión del servidor."""
    chunks = load_chunks(DOCS_DIR)
    return Retriever(chunks)


@st.cache_resource
def get_client() -> anthropic.Anthropic:
    return anthropic.Anthropic()


def stream_answer(client, request_kwargs, sink):
    """Genera el texto token a token y guarda el mensaje final en `sink`."""
    with client.messages.stream(**request_kwargs) as stream:
        for text in stream.text_stream:
            yield text
        sink["message"] = stream.get_final_message()


# --- Barra lateral -----------------------------------------------------------
retriever = get_retriever()

with st.sidebar:
    st.header("⚙️ Demo RAG")
    st.caption("Recuperación + generación con citas sobre documentación local.")
    st.markdown(f"**Modelo:** `claude-opus-4-8`")
    st.markdown(f"**Recuperación:** {retriever.backend}")
    st.markdown(f"**Fragmentos indexados:** {len(retriever.chunks)}")
    st.divider()
    st.markdown("**Documentos cargados**")
    for name in sorted({c.source for c in retriever.chunks}):
        st.markdown(f"- {name}")
    st.divider()
    st.markdown("**Preguntas de ejemplo**")
    st.markdown(
        "- ¿Cuánto cuesta el plan Enterprise y qué incluye?\n"
        "- ¿Qué certificaciones de seguridad tiene Nimbus?\n"
        "- ¿Cuál es el SLA de disponibilidad?\n"
        "- ¿Cómo roto una clave de API sin cortar el servicio?"
    )

# --- Encabezado --------------------------------------------------------------
st.title("📚 Asistente de documentación Nimbus")
st.caption(
    "Pregunta en lenguaje natural. La respuesta se genera solo a partir de los "
    "documentos y cita la fuente exacta."
)

if not os.getenv("ANTHROPIC_API_KEY"):
    st.warning(
        "Falta la variable de entorno **ANTHROPIC_API_KEY**. "
        "Copia `.env.example` a `.env` y agrega tu clave para usar la demo."
    )

# --- Historial de chat -------------------------------------------------------
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        for cit in msg.get("citations", []):
            with st.expander(f"📄 {cit.document_title}"):
                st.markdown(f"> {cit.cited_text}")

# --- Entrada del usuario -----------------------------------------------------
if question := st.chat_input("Escribe tu pregunta sobre Nimbus Cloud…"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    # 1) Recuperación
    results = retriever.search(question, top_k=TOP_K)

    # 2) + 3) Generación con citas
    with st.chat_message("assistant"):
        client = get_client()
        request_kwargs = build_request(question, results)
        sink: dict = {}
        try:
            answer_text = st.write_stream(
                stream_answer(client, request_kwargs, sink)
            )
        except anthropic.AuthenticationError:
            st.error("Clave de API inválida. Revisa tu ANTHROPIC_API_KEY.")
            st.stop()
        except anthropic.APIError as exc:
            st.error(f"Error de la API: {exc}")
            st.stop()

        message = sink["message"]
        citations = extract_citations(message)

        # Citas reales devueltas por Claude
        if citations:
            st.markdown("**Fuentes citadas**")
            for cit in citations:
                with st.expander(f"📄 {cit.document_title}"):
                    st.markdown(f"> {cit.cited_text}")

        # 4) Métricas de uso (incluye prompt caching)
        usage = message.usage
        cache_read = getattr(usage, "cache_read_input_tokens", 0) or 0
        cache_write = getattr(usage, "cache_creation_input_tokens", 0) or 0
        cols = st.columns(4)
        cols[0].metric("Tokens entrada", usage.input_tokens)
        cols[1].metric("Tokens salida", usage.output_tokens)
        cols[2].metric("Caché escrita", cache_write)
        cols[3].metric("Caché leída", cache_read, help="Tokens servidos desde caché (~0.1x de costo)")

    st.session_state.messages.append(
        {"role": "assistant", "content": answer_text, "citations": citations}
    )
