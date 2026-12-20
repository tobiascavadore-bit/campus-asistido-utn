# Publicación y verificación

## Edición generativa en producción, 20 de diciembre

La [aplicación principal](https://campus-asistido-utn.tobias-utn.workers.dev/) está desplegada en Cloudflare Workers. Utiliza el modelo `@cf/meta/llama-3.3-70b-instruct-fp8-fast` mediante Workers AI, y D1 para persistir tickets, revisiones y cuotas. Se verificaron solicitudes HTTPS reales, tres borradores respaldados, la resolución manual sin fuente, el aislamiento entre sesiones y el contrato OpenAPI. La cuenta se autorizó expresamente para la publicación sin activar un plan pago. Véanse las [mediciones de producción](evidencia-produccion.md). La edición local en Python y la demo en GitHub Pages siguen disponibles para reproducción y comparación.

## Edición pública del 20 de diciembre

- [Código e historial público](https://github.com/tobiascavadore-bit/campus-asistido-utn)
- [Aplicación de demostración HTTPS](https://tobiascavadore-bit.github.io/campus-asistido-utn/)

GitHub Pages sirve la bandeja y el corpus versionado. El adaptador de navegador ejecuta el modelo multilingüe E5 mediante Transformers.js 3.8.1 y WASM, con pesos INT8 fijados a una revisión. Las reglas de dominio y vigencia acotan los candidatos y el modelo los ordena por similitud coseno. Se prepara un borrador extractivo a partir de hasta tres artículos seleccionados, con aprobación humana o salida manual. El diagnóstico informa el HTTP del corpus, dimensiones, tokens de consulta, latencia y referencias. La descarga inicial del modelo puede demorar. La aplicación guarda las consultas en el almacenamiento local del navegador. Los pesos se descargan de Hugging Face y se calculan los embeddings en el equipo del usuario. Usar solamente datos ficticios.

Esta arquitectura permite probar el flujo sin cuentas adicionales ni un equipo anfitrión conectado. GitHub Pages no ejecuta Python. FastAPI, SQLite y generación Qwen se verificaron en local, y la edición generativa pública implementa las operaciones equivalentes sobre Workers, D1 y Workers AI. La configuración opcional de Render/Groq que se describe debajo se conserva como alternativa de despliegue.

La entrega pide dos direcciones distintas. El repositorio público de GitHub muestra los archivos y sus commits. La dirección de la app permite que el docente use el sistema que corre en un servidor.

## GitHub

En la cuenta del alumno, crear `campus-asistido-utn` como repositorio público vacío. Dejar las opciones de README, licencia y .gitignore sin seleccionar para importar el historial local que ya contiene los archivos iniciales. Git Credential Manager permite autenticar la subida mediante el navegador. El titular inicia sesión y autoriza la cuenta directamente en GitHub.

Una vez autorizado el destino, verificar el árbol y el historial con git-secrets. Subir la rama `main` conservando sus commits y comprobar desde una sesión sin iniciar que se puedan abrir el README, el código y el historial. El archivo `.env.example` describe variables sin valores privados. Los pesos del modelo, los documentos de la cátedra y la base de ejecución están fuera del historial.

[Instrucciones de GitHub para importar un repo local](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github)

## Aplicación

El despliegue debe ser verificable desde fuera del equipo y mantenerse accesible durante la corrección. Comparar opciones por disponibilidad, cuota de CPU y memoria, almacenamiento y logs. En un servicio que se apaga por inactividad, medir el arranque desde frío y comprobar qué ocurre con la base local. El enlace de evaluación debe abrir una demo con datos sintéticos y permitir probar la secuencia completa.

Antes de cerrar el PDF, capturar el inicio, la interacción y la salida desde el entorno publicado. Registrar HTTP, latencia y conteos del modelo de esa instalación. Mantener identificadas por separado las mediciones de la computadora local.

## Opción gratuita preparada el 20 de diciembre

La configuración `render.yaml` define un servicio Python en Render con FastAPI y SQLite y el modo Groq. Para activarla, crear un servicio de tipo Blueprint desde el repositorio y cargar `GROQ_API_KEY` como secreto de Render. El modelo previsto es `openai/gpt-oss-20b`; su integración usa salida JSON con esquema, plazo de 24 segundos y validación posterior. La clave permanece en el backend. La sesión se firma con una clave generada en el servidor. El plan gratuito de Render puede hibernar y perder los datos de SQLite al reiniciar: la demo debe usar únicamente consultas sintéticas. El tráfico a Groq consume las cuotas del plan de la cuenta. Esta configuración debe probarse en un despliegue real antes de afirmar que funciona.

Referencias: [Render Free](https://render.com/docs/free), [Groq Structured Outputs](https://console.groq.com/docs/structured-outputs), [Groq Rate Limits](https://console.groq.com/docs/rate-limits).
