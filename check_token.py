"""Verifica que tu ANTHROPIC_API_KEY funcione antes de usar la app.

Hace una llamada mínima a Claude (1 token de salida) e informa el resultado.
Uso:
    python check_token.py
"""

from __future__ import annotations

import os
import sys

import anthropic
from dotenv import load_dotenv

load_dotenv()  # lee la clave desde .env

MODEL = "claude-opus-4-8"


def main() -> int:
    key = os.getenv("ANTHROPIC_API_KEY")
    if not key:
        print("❌ No se encontró ANTHROPIC_API_KEY (revisa tu archivo .env).")
        return 1

    print(f"🔑 Clave detectada: {key[:14]}…{key[-4:]}")
    print(f"📡 Probando contra el modelo {MODEL}…")

    client = anthropic.Anthropic()
    try:
        resp = client.messages.create(
            model=MODEL,
            max_tokens=5,
            messages=[{"role": "user", "content": "Responde solo: ok"}],
        )
    except anthropic.AuthenticationError:
        print("❌ Clave inválida o revocada (HTTP 401).")
        return 1
    except anthropic.PermissionDeniedError:
        print("❌ La clave no tiene permiso para este modelo (HTTP 403).")
        return 1
    except anthropic.NotFoundError:
        print(f"❌ Modelo no encontrado: {MODEL} (HTTP 404).")
        return 1
    except anthropic.APIError as exc:
        print(f"❌ Error de la API: {exc}")
        return 1

    text = next((b.text for b in resp.content if b.type == "text"), "")
    print(f"✅ ¡Clave válida! Respuesta del modelo: {text!r}")
    print(f"   Tokens — entrada: {resp.usage.input_tokens}, salida: {resp.usage.output_tokens}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
