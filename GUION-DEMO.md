# 🎬 Guion de grabación — Demo RAG con IA

Documento de referencia para grabar la muestra de la aplicación. Cada escena
incluye **qué hacer**, **qué decir** y **qué ocurre técnicamente** (para
explicar el dominio del tema). Duración objetivo: ~2 minutos.

---

## 0. Preparación (antes de grabar)

- [ ] Entorno virtual activado y `streamlit run app.py` en marcha.
- [ ] Token validado con `python check_token.py` (resultado ✅).
- [ ] Navegador en `localhost:8501`, ventana limpia y a pantalla completa.
- [ ] Recargar la página para empezar con el chat vacío.
- [ ] (Opcional) Activar zoom del navegador al 110–125 % para que el texto se
      lea bien en video.

**Qué mostrar primero:** la barra lateral, que actúa como "ficha técnica" de la
demo — modelo `claude-opus-4-8`, motor de recuperación, número de fragmentos
indexados y la lista de documentos fuente.

---

## Escena 1 — Presentación (≈ 10 s)

**Qué haces:** muestras la pantalla completa y señalas la barra lateral.

**Qué narras:**
> "Esta es una demo de RAG: un asistente que responde preguntas sobre
> documentación interna usando Claude. A la izquierda vemos el modelo, el motor
> de recuperación y los cinco documentos cargados sobre un producto SaaS ficticio
> llamado Nimbus Cloud."

**Qué ocurre técnicamente:**
Al iniciar, la app leyó los `.md` de la carpeta `docs/`, los partió en 10
fragmentos (*chunks*) y construyó un índice vectorial en memoria. Nada de esto
toca todavía a Claude: es la fase de **indexación**.

---

## Escena 2 — Pregunta de datos concretos (≈ 25 s)

**Qué haces:** escribes en el chat:
> ¿Cuánto cuesta el plan Enterprise y qué incluye?

**Qué narras:**
> "Hago una pregunta en lenguaje natural. El sistema primero **recupera** los
> fragmentos más relevantes por similitud, se los pasa a Claude como contexto, y
> el modelo redacta la respuesta. Fíjense que aparece en streaming, palabra por
> palabra."

**Qué señalas:** cuando termine, abre el bloque **"Fuentes citadas"** y muestra
que el texto citado viene literalmente de `02-planes-y-precios.md`.

**Qué ocurre técnicamente:**
1. La pregunta se vectoriza y se compara (similitud coseno) con los 10
   fragmentos; se eligen los 4 más cercanos.
2. Esos fragmentos se envían como bloques `document` con **citations activadas**.
3. Claude responde y devuelve, junto al texto, **citas reales** que apuntan al
   fragmento de origen — no son inventadas, las genera la API de Citations.

---

## Escena 3 — Pregunta de procedimiento (≈ 25 s)

**Qué haces:** escribes:
> ¿Cómo roto una clave de API sin cortar el servicio?

**Qué narras:**
> "Aquí la respuesta no es un dato suelto, sino un procedimiento de varios pasos.
> El modelo los extrae del manual y los ordena, citando de nuevo la fuente."

**Qué señalas:** los pasos numerados en la respuesta y la cita a
`04-api-y-autenticacion.md`.

**Qué ocurre técnicamente:**
El mismo flujo recupera el fragmento que describe la rotación de claves. Como el
*system prompt* instruye a responder **solo** con los documentos, el modelo no
improvisa: reproduce el procedimiento documentado.

---

## Escena 4 — Prompt caching en acción (≈ 20 s)

**Qué haces:** vuelve a hacer **la misma pregunta** de la Escena 2 (o una muy
parecida que recupere los mismos fragmentos).

**Qué narras:**
> "Si repito una consulta, miren la métrica de abajo: 'Caché leída' ahora es
> mayor que cero. Es el **prompt caching** de Anthropic: el contexto estable se
> sirve desde caché, lo que reduce costo y latencia en consultas repetidas."

**Qué señalas:** el panel de métricas de tokens, en especial **"Caché leída"**.

**Qué ocurre técnicamente:**
La petición coloca un punto de cacheo tras los documentos. Cuando el prefijo
(instrucciones + documentos recuperados) se repite, Anthropic lo reutiliza:
esos tokens se cobran a ~10 % del precio normal y la respuesta empieza antes.

---

## Escena 5 — Anti-alucinación (≈ 20 s)

**Qué haces:** escribes una pregunta fuera del alcance de los documentos:
> ¿Nimbus tiene una aplicación para iPhone?

**Qué narras:**
> "Y esto es lo más importante en un RAG de producción: cuando la respuesta no
> está en la documentación, el asistente lo dice claramente en lugar de
> inventar. Eso es lo que evita alucinaciones y hace que el sistema sea confiable."

**Qué ocurre técnicamente:**
La recuperación no encuentra contenido relevante y el *system prompt* prohíbe
responder fuera de los documentos. El modelo reconoce el vacío de información en
vez de fabricar una respuesta plausible pero falsa.

---

## Cierre (≈ 10 s)

**Qué narras:**
> "En resumen: indexación de documentos, recuperación por similitud, generación
> con citas verificables, caching para eficiencia y control de alucinaciones.
> Todo con Claude Opus 4.8 en menos de 300 líneas de código."

---

## Tabla resumen de la prueba (para la documentación)

| # | Pregunta | Documento esperado | Qué demuestra |
|---|----------|--------------------|---------------|
| 1 | ¿Cuánto cuesta el plan Enterprise y qué incluye? | `02-planes-y-precios.md` | Recuperación + cita de un dato concreto |
| 2 | ¿Cómo roto una clave de API sin cortar el servicio? | `04-api-y-autenticacion.md` | Extracción de un procedimiento paso a paso |
| 3 | (repetir la pregunta 1) | `02-planes-y-precios.md` | Prompt caching (métrica "Caché leída" > 0) |
| 4 | ¿Nimbus tiene una aplicación para iPhone? | — (ninguno) | Control de alucinaciones |

## Preguntas extra de respaldo (por si quieres variar)

- ¿Qué certificaciones de seguridad tiene Nimbus? → `03-seguridad-y-cumplimiento.md`
- ¿Cuál es el SLA de disponibilidad y qué créditos da si no se cumple? → `05-sla-y-soporte.md`
- ¿Qué regiones están disponibles? → `01-vision-general.md`
- ¿Cuál es el límite de solicitudes por minuto en el plan Team? → `04-api-y-autenticacion.md`
