# 📚 Demo RAG — Consultar documentación con IA

Demo breve pero completa de **RAG (Retrieval-Augmented Generation)**: una
interfaz de chat que responde preguntas sobre un conjunto de documentos
locales usando **Claude Opus 4.8**, con **recuperación por similitud** y
**citas a la fuente exacta**.

Pensada para grabar un video corto que muestre dominio del tema.

## ¿Qué demuestra?

| Concepto | Cómo se ve en la demo |
|---|---|
| **Recuperación (retrieval)** | Indexa los documentos y selecciona los fragmentos más relevantes por similitud coseno (embeddings semánticos o TF-IDF). |
| **Generación aumentada** | Claude responde *solo* con el contexto recuperado, no con conocimiento general. |
| **Citas verificables** | Usa la API nativa de *Citations* de Anthropic: cada respuesta enlaza al texto exacto del documento de origen. |
| **Prompt caching** | Cachea el prefijo estable (instrucciones + documentos) y muestra los tokens servidos desde caché en pantalla. |
| **Anti-alucinación** | Si la respuesta no está en los documentos, el asistente lo dice en vez de inventar. |

## Arquitectura

```
Pregunta → Retriever (similitud) → Top-K fragmentos
                                        │
                        bloques "document" + citations: enabled
                                        │
                              Claude Opus 4.8 (streaming)
                                        │
                        Respuesta + citas + métricas de tokens
```

| Archivo | Rol |
|---|---|
| `docs/` | Documentación de ejemplo (SaaS ficticio "Nimbus Cloud"). |
| `rag/ingest.py` | Carga y trocea los documentos. |
| `rag/retriever.py` | Indexa y recupera por similitud (embeddings → fallback TF-IDF). |
| `rag/answer.py` | Construye la petición a Claude (citations + caching). |
| `app.py` | Interfaz de chat en Streamlit. |

## Puesta en marcha (Windows / PowerShell)

```powershell
# 1. Crear y activar un entorno virtual
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Instalar dependencias (instalación rápida y ligera)
pip install -r requirements.txt

# 3. Configurar la clave de API
copy .env.example .env
#   …y edita .env para poner tu ANTHROPIC_API_KEY

# 4. Lanzar la demo
streamlit run app.py
```

Se abrirá en el navegador (normalmente http://localhost:8501).

### (Opcional) Embeddings semánticos reales

Por defecto el retriever usa **TF-IDF** (sin descargas, arranque instantáneo).
Para usar embeddings semánticos de verdad, descomenta `sentence-transformers`
en `requirements.txt` y reinstala:

```powershell
pip install sentence-transformers
```

El sistema lo detecta solo: la barra lateral mostrará el backend activo. La
primera ejecución descargará el modelo `all-MiniLM-L6-v2` (~80 MB).

## 🎬 Guion sugerido para el video (≈ 90 segundos)

1. **Presenta la pantalla** (5 s): muestra la barra lateral — modelo
   `claude-opus-4-8`, backend de recuperación y los documentos cargados.
2. **Primera pregunta** (20 s): *"¿Cuánto cuesta el plan Enterprise y qué
   incluye?"* — observa la respuesta apareciendo en streaming y abre la
   **fuente citada** para mostrar que sale del documento real.
3. **Pregunta de procedimiento** (20 s): *"¿Cómo roto una clave de API sin
   cortar el servicio?"* — resalta que devuelve los pasos exactos del manual.
4. **Repite una pregunta** (15 s): vuelve a hacer la misma consulta y señala la
   métrica **"Caché leída"** > 0: el prompt caching está funcionando.
5. **Pregunta fuera de alcance** (20 s): *"¿Nimbus tiene una app para iPhone?"*
   — el asistente responde que no está en la documentación. Cierra explicando
   que esto evita alucinaciones, clave en un RAG de producción.

## Notas técnicas

- **Modelo:** `claude-opus-4-8` (ID exacto, sin sufijo de fecha).
- **Citas:** la función *Citations* es incompatible con *structured outputs*;
  aquí no se usan juntas.
- **Caching:** el punto de cacheo se coloca tras el último documento. Para un
  corpus fijo y grande, cachear todos los documentos puede reducir el costo de
  entrada hasta ~90% en consultas repetidas.
- **Escalar a producción:** sustituir el índice en memoria por una base de
  datos vectorial (p. ej. pgvector, Qdrant) y los embeddings locales por un
  proveedor gestionado.
