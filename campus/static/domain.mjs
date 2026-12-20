export const categories = {AUL: "Acceso", CAL: "Calendario", CER: "Certificados"};
const signals = {
  "AUL-01": ["contrasena clave credenciales login acceso ingreso sesion", "acceder ingresar entrar iniciar", "aula campus sesion"],
  "AUL-02": ["desaparecio matricula inscripcion figura aparece", "visible listado lista registrado habilitado", "curso cursos materia aula aulas"],
  "CAL-01": ["cronograma calendario vencimiento plazo fecha fechas deadline prorroga", "cuando cierre vence vencen tarde", "entrega actividad parcial examen practico tarea"],
  "CER-01": ["certificado certificados diploma diplomas constancia certificacion", "comprobante acreditar acredite", "cursada curso termine finalice aprobe"],
};

export function redact(text) {
  return text.trim().replace(/\b[A-Z0-9._%+\-]+@[A-Z0-9.\-]+\.[A-Z]{2,}\b/gi, "[correo]")
    .replace(/(?<!\w)(?:\+?\d[ .()\-]*){7,}\d?(?!\w)/g, "[identificador]");
}

export function activeSources(sources, date = new Date().toISOString().slice(0, 10)) {
  const latest = new Map();
  for (const source of [...sources].sort((a, b) => a.version - b.version)) {
    if (source.valid_from <= date && (!source.valid_until || date <= source.valid_until)) {
      latest.set(source.id, {...source, ref: `${source.id}@${source.version}`});
    }
  }
  return [...latest.values()];
}

export function candidates(query, sources) {
  const terms = new Set(query.toLowerCase().normalize("NFKD").replace(/\p{M}/gu, "").match(/[a-z]+/g) || []);
  const has = list => list.split(" ").some(word => terms.has(word));
  if (has("pago pagar tarjeta comedor bicicleta biblioteca factura")) return [];
  return sources.filter(source => {
    const rule = signals[source.id];
    return rule && (has(rule[0]) || (has(rule[1]) && has(rule[2])));
  }).slice(0, 3);
}
