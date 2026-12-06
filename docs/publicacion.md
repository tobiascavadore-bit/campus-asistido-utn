# Preparar la publicación

La entrega pide dos direcciones distintas. El repositorio público de GitHub muestra los archivos y sus commits. La dirección de la app permite que el docente use el sistema que corre en un servidor.

## GitHub

En la cuenta del alumno, crear `campus-asistido-utn` como repositorio público vacío. Dejar las opciones de README, licencia y .gitignore sin seleccionar para importar el historial local que ya contiene los archivos iniciales. Git Credential Manager permite autenticar la subida mediante el navegador. El titular inicia sesión y autoriza la cuenta directamente en GitHub.

Una vez autorizado el destino, verificar el árbol y el historial con git-secrets. Subir la rama `main` conservando sus commits y comprobar desde una sesión sin iniciar que se puedan abrir el README, el código y el historial. El archivo `.env.example` describe variables sin valores privados. Los pesos del modelo, los documentos de la cátedra y la base de ejecución están fuera del historial.

[Instrucciones de GitHub para importar un repo local](https://docs.github.com/en/migrations/importing-source-code/using-the-command-line-to-import-source-code/adding-locally-hosted-code-to-github)

## Aplicación

El despliegue debe ser verificable desde fuera del equipo y mantenerse accesible durante la corrección. Comparar opciones por disponibilidad, cuota de CPU y memoria, almacenamiento y logs. En un servicio que se apaga por inactividad, medir el arranque desde frío y comprobar qué ocurre con la base local. El enlace de evaluación debe abrir una demo con datos sintéticos y permitir probar la secuencia completa.

Antes de cerrar el PDF, capturar el inicio, la interacción y la salida desde el entorno publicado. Registrar HTTP, latencia y conteos del modelo de esa instalación. Mantener identificadas por separado las mediciones de la computadora local.
