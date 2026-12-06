# Campus Asistido

Aplicación académica para clasificar consultas de soporte, preparar borradores con fuentes vigentes y registrar una respuesta revisada por un operador. Usa datos sintéticos de acceso a aulas, calendario y certificados.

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

La [comparación entre la consigna y la guía](docs/consigna-y-alcance.md) lista la evidencia pendiente para la publicación y el informe.

## Evaluar fuentes

Ejecutá `python evaluate_retrieval.py` desde esta carpeta. El resultado incluye referencias esperadas y devueltas, precisión, recall, abstenciones y vigencia por caso.
