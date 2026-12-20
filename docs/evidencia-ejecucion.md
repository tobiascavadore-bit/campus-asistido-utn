# Evidencia de ejecución · 20 de diciembre de 2026

- [Aplicación pública HTTPS](https://tobiascavadore-bit.github.io/campus-asistido-utn/)
- [Contrato OpenAPI de la edición FastAPI](https://tobiascavadore-bit.github.io/campus-asistido-utn/openapi.json)
- [Historial de despliegues](https://github.com/tobiascavadore-bit/campus-asistido-utn/actions)

## Ejecución en el sitio publicado

Se probó la aplicación mediante su URL de GitHub Pages en Chrome. El modelo `Xenova/multilingual-e5-small` (revisión `761b726dd34fb83930e26aab4e9ac3899aa1fa78`) ejecutó la recuperación semántica mediante Transformers.js 3.8.1 y WASM. Las métricas fueron copiadas del panel de diagnóstico de la aplicación. El HTTP corresponde a la descarga inicial del corpus; el tiempo mide el procesamiento en el navegador, incluida la carga del modelo cuando corresponde. Las demás consultas reutilizan el modelo cargado. Los tokens son los de la entrada de consulta del modelo de embeddings; el borrador es extractivo.

| Consulta | HTTP corpus | Tiempo (ms) | Tokens | Fuente / resultado |
| --- | ---: | ---: | ---: | --- |
| Acceso al aula, primera carga | 200 | 10717 | 20 | AUL-01@2; confirmada |
| Fecha de entrega | 200 | 123 | 19 | CAL-01@1 |
| Certificado | 200 | 113 | 22 | CER-01@1 |
| Sin fuente, comedor | 200 | 0 (redondeado) | Sin inferencia | Redacción manual; confirmada |
| Acceso y vencimiento, tras corregir | 200 | 1674 | 21 | AUL-01@2 y CAL-01@1 |

La primera publicación (commit `02ac725`) se verificó en los cuatro primeros casos. Una quinta consulta, que abarcaba acceso y vencimiento, reveló una omisión: el adaptador mostraba solo el artículo con mayor similitud. Se corrigió para conservar hasta tres artículos vigentes ordenados, y se versionaron los módulos para actualizar la caché del navegador. El caso se repitió desde la edición desplegada por el commit `5108e9d` y devolvió las dos referencias esperadas.

Diagnóstico original del caso compuesto después de la corrección:

```json
{
  "model": "Xenova/multilingual-e5-small",
  "revision": "761b726dd34fb83930e26aab4e9ac3899aa1fa78",
  "corpus_http": 200,
  "engine": "Transformers.js / WASM",
  "query_tokens": 21,
  "dimensions": 384,
  "status": "review",
  "inference": true,
  "elapsed_ms": 1674,
  "scores": [
    {"ref": "AUL-01@2", "cosine": 0.86463},
    {"ref": "CAL-01@1", "cosine": 0.84749}
  ],
  "refs": ["AUL-01@2", "CAL-01@1"],
  "output": "extractivo"
}
```

## Ejecución del backend generativo local

El backend FastAPI con Qwen2.5-1.5B-Instruct a través de llama.cpp produjo tres respuestas válidas con referencias de la versión correcta. En cada fila con fuente, el servidor y el motor respondieron 200. El caso sin fuente pasó a redacción manual sin una llamada al modelo. Las pruebas son sintéticas y controladas.

| Caso | HTTP app / motor | Procesamiento (ms) | Tokens de entrada / salida |
| --- | --- | ---: | --- |
| Acceso | 200 / 200 | 4410.78 | 292 / 109 |
| Calendario | 200 / 200 | 3542.78 | 288 / 90 |
| Certificado | 200 / 200 | 3439.85 | 284 / 85 |
| Sin fuente | 200 / sin llamada | 161.47 | Sin llamada |

Evento original del backend para acceso (se omite el identificador interno de ticket):

```json
{"payload":{"revision":1},"http":200,"state":"review","mode":"llama.cpp","model":"qwen2.5-1.5b-instruct","refs":["AUL-01@2"],"elapsed_ms":4410.78,"provider_http":200,"prompt_tokens":292,"completion_tokens":109}
```

La edición que usa FastAPI y SQLite se verificó en la computadora de desarrollo. GitHub Pages aloja la edición semántica web. Más tarde se publicó un backend generativo equivalente en Cloudflare Workers y D1. Sus [pruebas y logs de producción](evidencia-produccion.md) complementan estas mediciones anteriores.
