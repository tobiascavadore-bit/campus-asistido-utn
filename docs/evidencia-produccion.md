# Verificación de producción · 20/12/2026

- [Aplicación en vivo](https://campus-asistido-utn.tobias-utn.workers.dev/)
- [Contrato OpenAPI](https://campus-asistido-utn.tobias-utn.workers.dev/openapi.json)
- [Código del Worker](../worker/index.mjs)

Cloudflare Workers, D1 (dos tablas inicializadas) y Workers AI. Modelo `@cf/meta/llama-3.3-70b-instruct-fp8-fast`. Se verificó el despliegue HTTPS con la versión `0d18c112-0ba0-4847-b04c-4709ba3f0ceb` y se ejercitaron las operaciones HTTP en una sesión sintética independiente. Los resultados son mediciones del Worker y tokens devueltos por el motor.

| Caso | HTTP creación / borrador / registro | Tiempo del Worker (ms) | Tokens entrada / salida | Fuente y estado final |
| --- | --- | ---: | --- | --- |
| Acceso al aula | 201 / 200 / 200 | 2968 | 267 / 91 | AUL-01@2 · resuelta |
| Calendario | 201 / 200 / 200 | 2214 | 263 / 72 | CAL-01@1 · resuelta |
| Certificado | 201 / 200 / 200 | 2004 | 265 / 68 | CER-01@1 · resuelta |
| Sin fuente | 201 / 200 / 200 | 0 (redondeado) | Sin llamada | Resuelta manual |

## Log real del servidor durante la prueba de navegador

Extracto de `wrangler tail` el 20/12, con el ID interno de ticket omitido. La operación aparece como exitosa en la plataforma y el evento de aplicación registra el HTTP 200.

```text
POST /api/tickets/{id}/draft - Ok
(log) draft {"model":"@cf/meta/llama-3.3-70b-instruct-fp8-fast","http":200,"payload":{"revision":1},"state":"review","refs":["AUL-01@2"],"elapsed_ms":2873,"provider_status":"success","prompt_tokens":267,"completion_tokens":91}
POST /api/tickets/{id}/draft - Ok
(log) draft {"model":"@cf/meta/llama-3.3-70b-instruct-fp8-fast","http":200,"payload":{"revision":1},"state":"manual","refs":[],"elapsed_ms":0,"provider_status":"not_called","prompt_tokens":null,"completion_tokens":null}
```

## Verificación de controles

| Prueba | Resultado observado |
| --- | --- |
| Petición de tickets sin cookie | HTTP 401 |
| Aprobar borrador sin referencias | HTTP 422 |
| Registrar respuesta manual | HTTP 200, resuelta |
| Listado con una segunda sesión recién iniciada | HTTP 200, lista vacía |
| Listado con la sesión original después de resolver los cuatro casos | HTTP 200, cuatro registros |

El navegador mostró los estados Pendiente, Para revisar, Resuelta y Redacción manual. Se abrió AUL-01@2 y se confirmó el borrador. Se repitió la derivación manual sin fuente. El participante humano había probado la edición web alternativa y reportó facilidad de uso. El backend generativo en producción es una implementación JavaScript de las reglas y contratos del prototipo original, que se mantiene reproducible en Python.

La demo usa datos sintéticos, sesión firmada y límites de tráfico por sesión, IP, minuto y día. Está limitada a 40 preparaciones diarias a nivel de aplicación. En caso de agotarse la cuota del proveedor se puede redactar manualmente. Los resultados no miden rendimiento institucional a escala.
