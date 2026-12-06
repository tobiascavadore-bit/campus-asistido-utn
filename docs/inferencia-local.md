# Evaluación de inferencia local

El 6 de diciembre de 2026 probamos Qwen2.5-1.5B-Instruct Q4_K_M con llama.cpp b13035 en Windows, en CPU con 8 hilos y 2.048 tokens de contexto por solicitud. Los pesos ocupan 1.117.320.736 bytes. La API de la aplicación se conectó al modelo por loopback y ambos procesos usaron consultas y fuentes ficticias.

| Caso | Categoría | Fuente | HTTP app / modelo | Tiempo en backend | Tokens entrada / salida |
| --- | --- | --- | --- | --- | --- |
| Acceso al aula | Acceso | AUL-01@2 | 200 / 200 | 4.322,64 ms | 292 / 109 |
| Fecha de cierre | Calendario | CAL-01@1 | 200 / 200 | 3.448,16 ms | 288 / 90 |
| Certificado | Certificados | CER-01@1 | 200 / 200 | 3.301,94 ms | 284 / 85 |
| Consulta sobre comedor | Derivación manual | Sin fuente | 200 / sin llamada | 7,90 ms | Sin consumo |

Los tiempos se registraron dentro de la ruta de borrador, después de validar la consulta y la cuota. Se trata de una corrida secuencial de cuatro ejemplos que se usaron durante el desarrollo. Sirve para comprobar la conexión y las reglas del flujo. La calidad en casos nuevos, la carga concurrente y la latencia en hosting requieren mediciones adicionales.

La primera pasada mostró dos problemas incluso con JSON válido. El modelo clasificó una duda de calendario como «Certificados» y cerró una respuesta de certificado con una introducción seguida de dos puntos. Se corrigió el contrato de generación para restringir las categorías y referencias a las fuentes recuperadas, y el backend verifica que la categoría coincida con alguna fuente citada. El prompt pide comenzar por una acción concreta y el servidor rechaza finales que indican una respuesta aparentemente incompleta. Estos filtros no verifican que todas las afirmaciones estén sustentadas. Esa comprobación corresponde al operador antes de aprobar. Los cuatro ejemplos se volvieron a ejecutar con el código corregido.

## Sustitución de componentes

La arquitectura propuesta en la Entrega 1 usaba un generador en la nube. La prueba muestra que un modelo de 1,5 mil millones de parámetros puede redactar borradores cortos y clasificar consultas dentro de las categorías sugeridas por el recuperador. El coste facturado por token es cero al correr pesos propios en este equipo. Equipo, energía, mantenimiento y alojamiento siguen teniendo coste. Permisos, cuotas, vigencia y aprobación se resuelven en código.

## Negocio y privacidad

Si la aplicación, la base de fuentes y el generador están en la misma red interna, el sistema puede funcionar sin salir a internet una vez instaladas las dependencias y los pesos. Eso reduce la exposición de consultas a un proveedor externo. Una publicación alojada en la nube conserva el flujo de inferencia dentro de la infraestructura del hosting, pero los datos salen de la red de origen. Para la demo pública se prevén ejemplos sintéticos.

## Hardware y contexto

Q4_K_M reduce el tamaño de los pesos respecto de una versión de 16 bits. El archivo GGUF no mide el total de RAM consumida en ejecución. El proceso también necesita memoria para buffers y para la caché de atención. La memoria crece con el contexto y las solicitudes simultáneas. La ejecución observada fue en CPU, así que el resultado no mide el consumo de VRAM ni el rendimiento de una GPU.

## Limitaciones

Un modelo pequeño puede armar una frase convincente y citar la fuente correcta mientras equivoca una categoría, omite una condición o deja el texto incompleto. El contexto se limita a los fragmentos necesarios y se conserva la revisión humana. La decisión de usar este modelo en el despliegue depende de las pruebas de latencia en el hosting y de una evaluación con consultas nuevas. Una prueba posterior podría comparar el modelo manteniendo fijos el corpus, los criterios y las consultas.

[Ficha del modelo](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) · [API del servidor de inferencia](https://github.com/ggml-org/llama.cpp/blob/b13035/tools/server/README.md)
