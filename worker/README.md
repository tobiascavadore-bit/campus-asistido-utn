# Edición con backend en Cloudflare Workers

El Worker reutiliza la interfaz y las reglas de dominio de Campus Asistido. Expone las operaciones HTTP de los tickets, valida referencias y confirmación del operador, y guarda cada revisión en D1 (SQLite administrado). Workers AI ejecuta un modelo de lenguaje que recibe solamente consultas de demostración y el corpus sintético. El proveedor se vincula de manera nativa; el navegador nunca recibe una clave de inferencia.

[Aplicación en vivo](https://campus-asistido-utn.tobias-utn.workers.dev/) · [OpenAPI](https://campus-asistido-utn.tobias-utn.workers.dev/openapi.json) · [Evidencia de producción](../docs/evidencia-produccion.md).

## Despliegue reproducible

1. Instalá Wrangler con Node.js y autorizá una cuenta Cloudflare en el plan Free. No habilites facturación para esta demo.
2. Desde la raíz del proyecto ejecutá `python worker/build.py`.
3. Creá una base D1 con `wrangler d1 create campus-asistido-utn`.
4. Copiá `worker/wrangler.example.jsonc` como `worker/wrangler.local.jsonc` y reemplazá el ID de la base por el que devolvió Wrangler.
5. Inicializá la base con `wrangler d1 execute campus-asistido-utn --remote --file worker/schema.sql --config worker/wrangler.local.jsonc`.
6. Guardá un secreto aleatorio de sesión con `wrangler secret put SESSION_SECRET --config worker/wrangler.local.jsonc`. No agregues ningún valor de secreto al repositorio.
7. Publicá con `wrangler deploy --config worker/wrangler.local.jsonc`.

## Controles

El backend firma la sesión de cada visitante, restringe tickets por propietario, comprueba revisiones al actualizar, filtra el corpus vigente y valida la salida estructurada. Limita consultas por sesión e IP (con identificador derivado mediante HMAC), además de una cuota global y una cuota diaria de 40 preparaciones. Si falla el modelo, se deriva a redacción manual. Solo se registran métricas y referencias sintéticas, sin el texto de la consulta.

La configuración de observabilidad permite consultar los eventos con `wrangler tail --config worker/wrangler.local.jsonc`. El panel de cada ticket muestra el resultado, el tiempo medido por el Worker y los tokens informados por el proveedor cuando estén disponibles. La edición local Python sigue documentada en el README raíz.
