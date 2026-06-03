# API y autenticación

## Claves de API

Cada proyecto puede tener hasta 10 claves de API activas. Las claves se crean
desde el panel, en **Configuración → Claves de API**, o mediante la CLI con
`nimbus keys create`.

### Rotación de una clave de API

Para rotar una clave sin interrumpir el servicio:

1. Crea una nueva clave con `nimbus keys create --name "produccion-v2"`.
2. Actualiza tus servicios para usar la nueva clave.
3. Verifica que no haya tráfico sobre la clave anterior en el panel de uso.
4. Revoca la clave antigua con `nimbus keys revoke <key-id>`.

Las claves revocadas dejan de funcionar de inmediato y no pueden reactivarse.

## Límites de tasa (rate limits)

- Plan Starter: 60 solicitudes por minuto.
- Plan Team: 600 solicitudes por minuto.
- Plan Enterprise: límites negociables, por defecto 6,000 solicitudes por minuto.

Cuando se supera el límite, la API responde con el código HTTP 429 e incluye la
cabecera `Retry-After` con los segundos a esperar.

## Autenticación de las solicitudes

Todas las solicitudes a la API deben incluir la cabecera
`Authorization: Bearer <API_KEY>`. Las solicitudes sin clave válida reciben un
HTTP 401. Las claves de API nunca deben incluirse en código del lado del cliente
ni en repositorios públicos.
