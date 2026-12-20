# Trabajo final de UTN: alcance y criterios

**Actualización del 20/12:** la edición generativa de Campus Asistido está publicada en [Cloudflare Workers](https://campus-asistido-utn.tobias-utn.workers.dev/) con D1 y Workers AI. Las [pruebas de producción](evidencia-produccion.md), la [prueba de usuario](arquitectura-y-verificacion.md#prueba-de-uso-con-una-persona) y el repositorio público completan las evidencias previstas en el planteamiento original de esta página.

Cierre en el campus: martes 22 de diciembre de 2026, 23:59 (Buenos Aires).

Fuentes: consigna oficial, guía de desarrollo y devolución de la primera entrega, disponibles en el campus del curso.

| Tema | Qué pide la cátedra | Criterio para este proyecto |
| --- | --- | --- |
| Código | La consigna exige un repositorio público de GitHub o GitLab con avances reales. Un solo commit el día de entrega desaprueba. | El historial comienza con el alcance y sigue con cambios verificables. El código usará datos de demostración. |
| Campus | La consigna prohíbe ZIP y RAR. La guía contempla un ZIP en un servidor UTN, pero la directiva de esta actividad es más estricta. | El PDF irá a la actividad Trabajo Final. Su primera página incluirá enlaces al repo público y a la app en producción, además de la ficha y el resumen de hasta 250 palabras. |
| Extensión | La guía pide 15 a 20 páginas. La consigna organiza el contenido en ocho secciones. | Preparar 15 a 20 páginas con ese orden, una vez que el código y las evidencias estén listos. |
| App y repo (30%) | App en vivo al momento de la corrección. Tres capturas como mínimo: inicio, interacción principal y salida de IA. Logs de producción con JSON, HTTP 200, latencia y tokens. | Mostrar un caso de principio a fin. Registrar campos sintéticos, estado HTTP y métricas medidas en servidor. La demo de video de hasta 3 minutos solo corresponde si hay restricciones insalvables de conectividad o firewall. La tabla también contempla un enlace complementario a OpenAPI o métricas. |
| Arquitectura y stack (20%) | Diagrama con frontend, API, inferencia, caché y base de datos. UML de secuencia o clases. Justificar frontend, backend, datos, modelo, orquestación y hosting. | Dibujar lo ejecutado y marcar qué componentes corresponden a la evolución del diseño original. Justificar caché, consistencia y refresco del corpus. |
| UX (20%) | Cinco heurísticas de Nielsen con evidencia y prueba con un usuario real. | Evaluar estado, lenguaje, control, prevención y recuperación de errores. Pedirle a una persona que clasifique una consulta, verifique una fuente y use la salida manual. Registrar observaciones reales con su consentimiento. |
| Seguridad (10%) | Al menos cuatro riesgos mitigados en código. Separación de instrucciones, secretos fuera de Git con git-secrets antes del push, anonimización, límites por IP y usuario autenticado. | Validar fuentes en el servidor, evitar que el modelo ejecute acciones, redactar identificadores, medir cuotas y preparar verificación de secretos. La demo local y la versión que se publique tienen requisitos de acceso distintos. |
| IA local (20%) | Cuatro respuestas sobre sustitución, negocio, hardware y límites. Captura de Ollama opcional. | Comparar tareas que podrían correr localmente, privacidad y operación offline, RAM/VRAM, cuantización y latencia. Distinguir mediciones de estimaciones. |
| Co-Work | Registro crítico de herramientas y reflexión sobre trabajo acelerado y fallos corregidos. | Registrar decisiones e intervenciones con evidencia y fechas reales. La tabla de herramientas de la consigna ofrece ejemplos. |

## Primera versión

El asistente ayuda a la mesa de ayuda a responder consultas de acceso al aula, calendario y certificados. El proyecto continúa el diseño individual de la primera etapa. La decisión humana ya confirmada es pasar a redacción manual cuando falta respaldo vigente. El operador revisa las citas y aprueba en pantalla.

La primera versión local usa un corpus sintético versionado y una bandeja por sesión. FastAPI valida contratos, SQLite guarda consultas y resoluciones, y la interfaz web sirve un flujo completo con ejemplos. La búsqueda léxica es una línea base reproducible. El modo de demostración usa plantillas identificadas como tales. El adaptador de Ollama permite probar generación real con las mismas reglas cuando haya una instancia y un modelo disponibles. La decisión sobre inferencia en producción queda abierta hasta probar calidad, latencia y costos.

## Evaluación del recuperador

La devolución del profesor pide verificar qué ocurre cuando cambia un reglamento. La primera batería congela consultas y referencias esperadas, con y sin fuente y con una actualización de versión. Para las consultas con respaldo, medimos precisión y recall de los candidatos hasta k=3. Para las demás, medimos las derivaciones correctas a revisión manual. Las versiones vencidas se contabilizan aparte. Una ampliación comparará la línea base con búsqueda vectorial sobre un conjunto mayor que se mantiene separado de la calibración. Los resultados sintéticos describen el banco de prueba y no el rendimiento en la UTN.
