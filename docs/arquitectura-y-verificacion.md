# Arquitectura y verificación

## Arquitectura en producción

```mermaid
flowchart LR
    O[Operador / navegador] -- HTTPS JSON --> W[Cloudflare Worker]
    W --> D[(D1: tickets, revisiones y cuotas)]
    W --> C[Corpus versionado en memoria]
    W -- Contexto filtrado y esquema --> A[Workers AI / Llama 3.3 70B]
    A -- Respuesta JSON y tokens --> W
    W -- Validación y estado --> O
```

El Worker usa el mismo frontend y las reglas de recuperación compartidas con la demo web. La sesión se firma, la información sensible se filtra por patrones y la transición del ticket se guarda condicionalmente por revisión en D1. El corpus está incorporado al módulo y se reutiliza mientras vive el isolate. La caché interna del proveedor no se instrumentó. Las respuestas de tickets llevan Cache-Control: no-store. Véanse [resultados y logs reales](evidencia-produccion.md).

## Componentes ejecutados en local

```mermaid
flowchart LR
    O[Operador] --> W[Interfaz web]
    W -- JSON y sesión --> A[FastAPI]
    A --> DB[(SQLite: consultas, revisiones y cuotas)]
    A --> R[Recuperador léxico]
    C[(Corpus sintético versionado)] --> R
    R --> M[Fuentes y categorías válidas]
    M --> A
    A -- Consulta con identificadores ocultos y fuentes --> L[llama.cpp + Qwen]
    L --> K[Caché de atención KV del modelo]
    L -- Borrador JSON y uso --> A
    A -- Validación y revisión --> W
```

El recuperador prepara un índice de términos en memoria al iniciar. Filtra vigencia y versión al buscar y al aprobar. El generador puede reutilizar prefijos mediante su caché de atención. La app no guarda respuestas del modelo en una caché. El navegador recibe datos de tickets con `Cache-Control: no-store`. SQLite mantiene transacciones y revisiones en un proceso de aplicación. Un despliegue con réplicas necesitaría coordinar cuotas y almacenamiento entre instancias.

```mermaid
sequenceDiagram
    actor O as Operador
    participant W as Interfaz
    participant A as API
    participant D as SQLite
    participant R as Recuperador
    participant L as Modelo
    O->>W: Cargar consulta ficticia
    W->>A: POST /api/tickets, NewTicket
    A->>A: Validar y ocultar identificadores
    A->>D: Guardar consulta y revisión
    A-->>W: 201, ticket
    O->>W: Preparar borrador
    W->>A: POST draft, Revision
    A->>D: Verificar sesión, revisión y cuota
    A->>R: search(consulta, fecha)
    alt Hay fuentes vigentes
        R-->>A: Fuentes candidatas
        A->>L: JSON de consulta, fuentes y esquema
        alt Respuesta válida
            L-->>A: Categoría, borrador, citas y tokens
            A->>D: Guardar pendiente de revisión
            A-->>W: 200, borrador y fuentes
            O->>W: Verificar, editar y confirmar
            W->>A: POST approve, ReviewedText
            A->>R: Revalidar las versiones citadas
        else Timeout, fallo o salida inválida
            A-->>W: 200, redacción manual
        end
    else Sin fuente
        A-->>W: 200, redacción manual
    end
    opt Redacción manual
        O->>W: Escribir y confirmar
        W->>A: POST manual, ReviewedText
    end
    A->>D: Registrar respuesta si coincide la revisión
    A-->>W: 200, resuelta, o 409 si cambió
```

## Elección del stack

| Componente | Primera versión | Criterio y alternativa |
| --- | --- | --- |
| Interfaz | HTML, CSS y JavaScript | Una bandeja y un flujo acotado permiten servir la interfaz desde la propia API. Un framework de componentes tendría más valor con múltiples vistas y formularios complejos. |
| API | FastAPI y Pydantic | Contratos compartidos con OpenAPI y cliente de inferencia asíncrono con plazo máximo. Una API sin validación tipada requeriría mantener los esquemas por separado. |
| Datos | SQLite y corpus versionado | Transacciones locales, baja complejidad y verificación de revisiones. PostgreSQL y pgvector quedan como alternativa para índices vectoriales y mayor concurrencia. |
| IA | Qwen2.5-1.5B-Instruct con llama.cpp | Borradores breves con esquema y coste de inferencia medible en CPU. Un modelo mayor o remoto se justifica si mejora las respuestas dentro de la latencia y presupuesto acordados. |
| Orquestación | Código de aplicación | El modelo recibe contexto y devuelve texto estructurado. El servidor decide transiciones, permisos y reintentos que el operador inicia. Un framework de agentes agregaría piezas sin una necesidad probada. |
| Hosting | Cloudflare Workers (principal), GitHub Pages (alternativa) | El Worker ejecuta un backend JavaScript con D1 y Workers AI. GitHub Pages sirve la edición semántica en navegador. FastAPI y Qwen se mantienen como implementación local. |

## Arquitectura de la edición pública

```mermaid
flowchart LR
    H[GitHub Pages HTTPS] --> W[Interfaz y adaptador JS]
    H --> C[Corpus JSON versionado]
    C --> W
    M[Pesos E5 / CDN] --> E[Transformers.js y WASM]
    W --> E
    E -- Similitud y fuente --> W
    W --> D[(LocalStorage: tickets)]
    W --> O[Operador confirma]
```

El modelo y sus embeddings se mantienen en memoria de la página; la caché de archivos del navegador puede acelerar nuevas visitas. Los datos son ficticios y existen en el equipo donde se abre la interfaz. El cálculo semántico no necesita una clave de API. Los controles de almacenamiento del navegador tienen alcance de demostración y el backend local aporta validación, transacciones y aislamiento por sesión.

## Prueba de uso con una persona

El día 20/12/2026 se compartió la edición pública con un participante y se le pidió realizar los dos recorridos. Su respuesta directa fue: «Ahí lo hice, para nada difícil». Resultado autoinformado, sin observación independiente ni cronometraje. Las consignas fueron las siguientes.

1. Cargar una consulta de acceso al aula, preparar el borrador y explicar dónde se ve el estado.
2. Encontrar el artículo citado, comprobar la versión y revisar la respuesta antes de confirmarla.
3. Reiniciar el formulario y cargar un caso sin respaldo. Identificar por qué pasó a redacción manual y registrar una respuesta.

| Heurística | Qué observar | Resultado |
| --- | --- | --- |
| Visibilidad | Entiende el aviso durante la preparación y los estados de bandeja. | Verificación técnica. |
| Lenguaje | Comprende «fuente vigente», «para revisar» y «resuelta». | Verificación técnica. |
| Control | Encuentra cómo limpiar el formulario y pasar a respuesta manual. | Verificación técnica; control parcial durante la ejecución. |
| Prevención | Entiende las validaciones y la confirmación antes de guardar. | Verificación técnica. |
| Recuperación | Encuentra cómo continuar cuando el borrador falla o falta respaldo. | Verificación técnica. |

La devolución general del participante favorece la facilidad percibida; no permite atribuir una valoración individual a cada heurística.
