# Campus Asistido

Aplicación académica para clasificar consultas de soporte, preparar borradores con fuentes vigentes y registrar una respuesta revisada por un operador. Usa datos sintéticos de acceso a aulas, calendario y certificados.

## Aplicación pública completa

Abrí [Campus Asistido en producción](https://campus-asistido-utn.tobias-utn.workers.dev/). La edición principal funciona en Cloudflare Workers con D1 y Workers AI, y permite generar borradores con Llama 3.3 70B, comprobar las fuentes y confirmar o redactar manualmente. Se verificó el recorrido completo y los controles de sesión, propiedad y aprobación. Consultá el [contrato OpenAPI](https://campus-asistido-utn.tobias-utn.workers.dev/openapi.json) y las [trazas de producción](docs/evidencia-produccion.md).

## Demo pública alternativa

Abrí [Campus Asistido en GitHub Pages](https://tobiascavadore-bit.github.io/campus-asistido-utn/). Esta edición ejecuta recuperación semántica con `multilingual-e5-small` y Transformers.js/WASM en el navegador. El primer borrador descarga aproximadamente 118 MB de pesos y archivos del tokenizador. Los candidatos se restringen por reglas de dominio y vigencia; el modelo los ordena y se propone el texto de hasta tres artículos en orden de relevancia. El diagnóstico muestra las mediciones reales del navegador. Los tickets son ficticios y se guardan en el almacenamiento local. La edición FastAPI documentada debajo ejecuta la generación con Qwen y usa SQLite, HTTP y controles de servidor.

Para recompilar la edición pública, ejecutá `python build_pages.py`. La rama `main`, carpeta `docs/`, sirve los archivos estáticos. La [guía de publicación](docs/publicacion.md) describe las diferencias de alcance.

Consultá las [mediciones observadas en la app y el backend local](docs/evidencia-ejecucion.md) y el [contrato OpenAPI exportado](https://tobiascavadore-bit.github.io/campus-asistido-utn/openapi.json).

La [implementación Workers, D1 y Workers AI](worker/README.md) reutiliza el frontend y las reglas JavaScript. La aplicación principal está publicada y el README de esa carpeta explica cómo reproducir el despliegue.

## Probar en local

Con Python 3.12, desde esta carpeta:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn campus.app:app_factory --factory --host 127.0.0.1 --port 8080
```

Abrí [la bandeja](http://127.0.0.1:8080). Cargá el ejemplo **Acceso al aula**, prepará un borrador, abrí la fuente y marcá la revisión antes de guardar. Repetí con **Sin fuente** para probar la redacción manual. La base SQLite queda en `runtime/`. El operador se identifica mediante la sesión de demostración del navegador. OpenAPI está en [Swagger](http://127.0.0.1:8080/docs).

El modo inicial de demostración muestra borradores de plantilla claramente identificados. Para probar inferencia real local, con Ollama en ejecución y el modelo elegido ya instalado:

```powershell
$env:CAMPUS_MODE = 'ollama'
$env:OLLAMA_MODEL = 'llama3.2:3b'
.\.venv\Scripts\python.exe -m uvicorn campus.app:app_factory --factory --host 127.0.0.1 --port 8080
```

El adaptador usa [el contrato de chat de Ollama](https://docs.ollama.com/api/chat) y valida su respuesta con Pydantic. La cuota y el control de solicitudes en curso están dimensionados para un proceso local. La instalación de un modelo y su latencia se deben comprobar en el equipo elegido.

## Repetir la prueba con llama.cpp

Usá una versión reciente de [llama.cpp](https://github.com/ggml-org/llama.cpp/releases/tag/b13035) y descargá el archivo Q4_K_M de [Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/tree/91cad51170dc346986eccefdc2dd33a9da36ead9). Guardá los pesos fuera del repositorio. En una terminal iniciá el modelo:

```powershell
llama-server -m ruta\qwen2.5-1.5b-instruct-q4_k_m.gguf --alias qwen2.5-1.5b-instruct --host 127.0.0.1 --port 8091 -t 8 -c 4096 -np 2 -ngl 0 --no-ui
```

En otra terminal, con el entorno de Python del proyecto, iniciá la aplicación:

```powershell
$env:CAMPUS_MODE = 'llama.cpp'
python -m uvicorn campus.app:app_factory --factory --host 127.0.0.1 --port 8080
```

Ejecutá `python evaluate_inference.py` para verificar categoría, fuente y derivación manual con cuatro casos. La salida de Uvicorn muestra los tokens y la latencia informados en esa corrida. Consultá [la evaluación local](docs/inferencia-local.md) para ver resultados y límites.

La [comparación entre la consigna y la guía](docs/consigna-y-alcance.md) lista la evidencia pendiente para la publicación y el informe.

Los [diagramas y el guion de prueba](docs/arquitectura-y-verificacion.md) describen el recorrido y la verificación con un usuario. La [preparación de publicación](docs/publicacion.md) explica cómo conservar el historial local y verificar el acceso de la cátedra.

Para el despliegue de demostración se incluye `render.yaml`, con `CAMPUS_MODE=groq` y `GROQ_API_KEY` como secreto de servidor. El modo local sigue disponible para repetir la auditoría sin usar el proveedor remoto.

## Evaluar fuentes

Ejecutá `python evaluate_retrieval.py` desde esta carpeta. El resultado incluye referencias esperadas y devueltas, precisión, recall, abstenciones y vigencia por caso.

La [evaluación adicional de recuperación](docs/evaluacion-recuperacion.md) compara el buscador vigente con embeddings en casos que usan paráfrasis y verifica qué pasa al cambiar la versión de una fuente.
