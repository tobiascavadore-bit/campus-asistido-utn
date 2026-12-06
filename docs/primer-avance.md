# Primer avance local

El 6 de diciembre se compararon la consigna, la guía y la devolución del profesor. Se conservó la decisión de pasar a respuesta manual cuando falta una fuente vigente, confirmada por el autor durante la primera etapa. Para la primera versión, Codex propuso un corpus sintético en lugar de conectar sistemas o datos institucionales. También propuso una búsqueda léxica para tener una medida de referencia antes de incorporar embeddings.

## Verificación realizada

- En el navegador se cargó una consulta de acceso, se abrió la fuente vigente `AUL-01@2`, se confirmó el texto y se vio la respuesta registrada. Una consulta sobre el comedor pasó a redacción manual y se resolvió desde la misma pantalla.
- La API rechazó una revisión desactualizada, la aprobación sin confirmación y la aprobación sin fuente. También se comprobó que una sesión no puede consultar los tickets de otra, que los datos persisten al reiniciar y que se aplican límites de tamaño y cuota.
- Se comprobó el contrato del adaptador de Ollama con un proveedor simulado. Un resultado con una referencia vigente llegó a revisión. Una referencia a la versión anterior se rechazó y el caso pasó a redacción manual.
- El banco inicial de ocho ejemplos sintéticos recuperó las referencias esperadas en seis casos con respaldo, se abstuvo en dos casos sin respaldo y devolvió cero referencias vencidas. Las mismas palabras se evaluaron antes y después del cambio de versión del artículo. El corpus y las consultas son pequeños y se conocen de antemano. La métrica sirve como control de esta versión, no como estimación de calidad fuera de este conjunto.

## Qué falta para la entrega

Evaluar con un modelo real y un conjunto de recuperación independiente. Comparar contra búsqueda vectorial, decidir el hosting y el control de acceso de la versión pública, y verificar el funcionamiento en internet. Recolectar las capturas y logs de esa versión y hacer la prueba con un usuario real. Completar el registro crítico con las intervenciones humanas que ocurran durante el desarrollo y preparar el PDF con las URLs reales. Los resultados de la demo quedan identificados como pruebas locales.
