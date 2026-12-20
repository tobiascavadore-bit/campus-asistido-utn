const MODEL = "Xenova/multilingual-e5-small";
const REVISION = "761b726dd34fb83930e26aab4e9ac3899aa1fa78";

const STORAGE = "campus-asistido-v1";
const categories = {AUL: "Acceso", CAL: "Calendario", CER: "Certificados"};
const signals = {
  "AUL-01": ["contrasena clave credenciales login acceso ingreso sesion", "acceder ingresar entrar iniciar", "aula campus sesion"],
  "AUL-02": ["desaparecio matricula inscripcion figura aparece", "visible listado lista registrado habilitado", "curso cursos materia aula aulas"],
  "CAL-01": ["cronograma calendario vencimiento plazo fecha fechas deadline prorroga", "cuando cierre vence vencen tarde", "entrega actividad parcial examen practico tarea"],
  "CER-01": ["certificado certificados diploma diplomas constancia certificacion", "comprobante acreditar acredite", "cursada curso termine finalice aprobe"],
};
let corpusPromise;
let modelPromise;
const embeddingCache = new Map();

function words(text) {
  return new Set(text.toLowerCase().normalize("NFKD").replace(/\p{M}/gu, "").match(/[a-z]+/g) || []);
}

function redact(text) {
  return text.trim().replace(/\b[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}\b/gi, "[correo]")
    .replace(/(?<!\w)(?:\+?\d[ .()\-]*){7,}\d?(?!\w)/g, "[identificador]");
}

async function activeSources() {
  corpusPromise ??= fetch("./corpus.json").then(async response => {
    if (!response.ok) throw new Error("No se pudo abrir el corpus de demostración.");
    return {sources: await response.json(), http: response.status};
  }).catch(error => { corpusPromise = undefined; throw error; });
  const {sources, http} = await corpusPromise;
  const date = new Date().toISOString().slice(0, 10);
  const latest = new Map();
  for (const source of [...sources].sort((a, b) => a.version - b.version)) {
    if (source.valid_from <= date && (!source.valid_until || date <= source.valid_until)) {
      latest.set(source.id, {...source, ref: `${source.id}@${source.version}`});
    }
  }
  return {sources: [...latest.values()], http};
}

function candidates(query, sources) {
  const terms = words(query);
  const has = list => list.split(" ").some(word => terms.has(word));
  if (has("pago pagar tarjeta comedor bicicleta biblioteca factura")) return [];
  return sources.filter(source => {
    const rule = signals[source.id];
    return rule && (has(rule[0]) || (has(rule[1]) && has(rule[2])));
  });
}

async function getModel(progress) {
  if (!modelPromise) {
    modelPromise = (async () => {
      progress("Cargando modelo semántico (puede tardar en la primera consulta)…");
      const {pipeline, env} = await import("https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.8.1/dist/transformers.min.js");
      env.allowLocalModels = false;
      env.backends.onnx.wasm.numThreads = 1;
      return await pipeline("feature-extraction", MODEL, {
        device: "wasm", dtype: "q8", revision: REVISION,
        progress_callback: event => {
          if (event.status === "progress" && event.file?.endsWith(".onnx")) {
            progress(`Cargando modelo semántico · ${Math.round(event.progress || 0)}%`);
          }
        },
      });
    })().catch(error => { modelPromise = undefined; throw error; });
  }
  return modelPromise;
}

async function embedding(model, text) {
  const result = await model(text, {pooling: "mean", normalize: true});
  return result.data;
}

function cosine(a, b) {
  return a.reduce((sum, value, index) => sum + value * b[index], 0);
}

function readTickets() {
  return JSON.parse(localStorage.getItem(STORAGE) || "[]");
}

function save(ticket) {
  const current = readTickets();
  const previous = current.find(item => item.id === ticket.id);
  if (previous && previous.revision !== ticket.revision - 1) {
    throw new Error("La consulta cambió. Volvé a abrir la aplicación para revisar su estado.");
  }
  localStorage.setItem(STORAGE, JSON.stringify([ticket, ...current.filter(item => item.id !== ticket.id)].slice(0, 40)));
  return ticket;
}

function update(ticket, state, data) {
  return save({...ticket, state, data, revision: ticket.revision + 1});
}

async function draft(ticket, progress) {
  const start = performance.now();
  const {sources, http} = await activeSources();
  const eligible = candidates(ticket.query, sources);
  const metrics = {model: MODEL, revision: REVISION, corpus_http: http, engine: "Transformers.js / WASM"};
  function manual(message, status) {
    return update(ticket, "manual", {message, metrics: {...metrics, status, inference: false, elapsed_ms: Math.round(performance.now() - start)}});
  }
  if (!eligible.length) return manual("No encontramos una fuente vigente para esta consulta. Redactá la respuesta manualmente.", "sin_fuente");
  let ranked;
  try {
    const model = await getModel(progress);
    progress("Comparando la consulta con las fuentes vigentes…");
    const query = `query: ${ticket.query}`;
    const vector = await embedding(model, query);
    const tokens = model.tokenizer(query).input_ids.data.length;
    ranked = [];
    for (const source of eligible) {
      const passage = `passage: ${source.title}. ${source.body}`;
      if (!embeddingCache.has(source.ref)) embeddingCache.set(source.ref, await embedding(model, passage));
      ranked.push({source, score: cosine(vector, embeddingCache.get(source.ref))});
    }
    ranked.sort((a, b) => b.score - a.score);
    metrics.query_tokens = tokens;
    metrics.dimensions = vector.length;
  } catch (error) {
    console.warn("Fallo de inferencia local", error);
    return manual("No pudimos cargar o ejecutar el modelo en este navegador. Podés redactar manualmente.", "modelo_no_disponible");
  }
  const selected = ranked.slice(0, 3);
  const sourcesForReview = selected.map(({source: {ref, title, body}}) => ({ref, title, body}));
  const refs = sourcesForReview.map(source => source.ref);
  return update(ticket, "review", {
    category: categories[selected[0].source.id.slice(0, 3)], reply: sourcesForReview.map(source => source.body).join("\n\n"),
    refs, sources: sourcesForReview, origin: "browser",
    metrics: {...metrics, status: "review", inference: true, elapsed_ms: Math.round(performance.now() - start),
      scores: selected.map(({source, score}) => ({ref: source.ref, cosine: Number(score.toFixed(5))})), refs, output: "extractivo"},
  });
}

export async function browserApi(path, data, progress) {
  if (path === "status") return {mode: "browser", model: MODEL};
  if (path === "tickets") {
    if (!data) return readTickets();
    const query = redact(data.query);
    if (query.length < 15 || query.length > 1200) throw new Error("La consulta debe tener entre 15 y 1.200 caracteres.");
    return save({id: crypto.randomUUID(), query, state: "new", revision: 1, data: {}});
  }
  const [, id, action] = path.split("/");
  const ticket = readTickets().find(item => item.id === id);
  if (!ticket || ticket.revision !== data.revision || ticket.state === "resolved") throw new Error("Revisá el estado actual de la consulta.");
  if (action === "draft") return draft(ticket, progress);
  if (!["approve", "manual"].includes(action) || data.confirmed !== true) throw new Error("Confirmá la revisión de la respuesta.");
  const reply = redact(data.reply);
  if (reply.length < 20 || reply.length > 1800) throw new Error("La respuesta debe tener entre 20 y 1.800 caracteres.");
  if (action === "approve") {
    const {sources} = await activeSources();
    if (ticket.state !== "review" || !ticket.data.refs?.length || !ticket.data.refs.every(ref => sources.some(source => source.ref === ref))) {
      throw new Error("Para aprobar necesitás fuentes vigentes. Usá la redacción manual.");
    }
    return update(ticket, "resolved", {...ticket.data, reply});
  }
  return update(ticket, "resolved", {origin: "manual", reply, metrics: ticket.data.metrics});
}
