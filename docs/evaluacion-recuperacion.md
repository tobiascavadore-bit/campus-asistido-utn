# Recuperación de fuentes antes y después de un cambio

Esta prueba amplía los ocho casos básicos con consultas que usan palabras distintas de las del corpus. Compara el buscador léxico actual con los vectores de multilingual-e5-small de 384 dimensiones, ejecutados en CPU mediante ONNX Runtime. El mismo corpus sintético se usa para ambos métodos.

Los cuatro casos de calibración se usan para elegir el corte del buscador vectorial. Para cada corte entre 0,70 y 0,88 se contabiliza cuántos conjuntos de resultados coinciden exactamente con sus referencias esperadas. En caso de empate se elige el corte más alto. Los nueve casos de evaluación se califican aparte. Se ordenan como máximo tres candidatos y se filtran las versiones vigentes antes de ordenar. Los seis casos con fuente se usan para precisión y recall macro. En los otros tres se cuenta la abstención.

| Método | Precisión media | Recall medio | Abstenciones correctas | Referencias inválidas |
| --- | ---: | ---: | ---: | ---: |
| Coincidencia por palabras | 16,7% | 16,7% | 3/3 | 0 |
| E5 con corte de 0,88 | 0% | 0% | 3/3 | 0 |

La prueba por palabras encontró las dos referencias de la consulta mixta, pero no respondió las cinco paráfrasis restantes. Antes del corte, E5 puso una referencia esperada primera en cuatro de los seis casos con fuentes. Con el corte elegido se abstuvo en los nueve. El resultado separa dos problemas. La vigencia se aplica al seleccionar candidatos. La capacidad de encontrar una fuente pertinente depende del recuperador y del corte.

El cambio de versión se verifica con la misma consulta antes y después de la entrada en vigor de AUL-01@2. Los ocho casos básicos confirman que al encontrar el artículo se usa la versión correspondiente a la fecha. Los casos de paráfrasis muestran que respetar la vigencia puede coexistir con una tasa baja de recuperación. No hay datos suficientes para adoptar este corte vectorial. El siguiente ajuste requiere ampliar la calibración con consultas cercanas y ambiguas y conservar un nuevo conjunto de evaluación separado. Las cifras no describen el rendimiento de un sistema institucional.

## Repetición

Instalá `requirements-evaluation.txt`. Descargá `tokenizer.json` y `onnx/model_int8.onnx` de [la revisión ONNX usada](https://huggingface.co/Xenova/multilingual-e5-small/tree/761b726dd34fb83930e26aab4e9ac3899aa1fa78) en un directorio fuera del repositorio. Guardá ambos archivos en el mismo directorio y ejecutá `python compare_retrieval.py ruta/al/directorio`. El programa emite las referencias esperadas, devueltas y vigentes por consulta. [Ficha del modelo base](https://huggingface.co/intfloat/multilingual-e5-small)

## Revisión del 20 de diciembre

Se incorporaron expresiones de dominio y condiciones conjuntas para reconocer intenciones formuladas con variantes de vocabulario. Las consultas sobre pagos, comedor y otros temas fuera del alcance se derivan a revisión manual. Se mantiene la selección por vigencia antes de devolver los artículos. Al repetir los nueve casos del 6 de diciembre, las seis consultas respaldadas recuperaron exactamente los documentos esperados, las tres no respaldadas se abstuvieron y no hubo referencias inválidas. Como los ejemplos ya estaban disponibles al ajustar las reglas, esta es una prueba de regresión, no un conjunto de evaluación independiente. El resultado confirma la corrección de los errores observados, y la calidad en consultas inéditas sigue pendiente de una evaluación más amplia. Ejecutar `python evaluate_revised_retrieval.py` para reproducir el control.
