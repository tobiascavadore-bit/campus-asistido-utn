"use strict";

const el = (id) => document.getElementById(id);
const stateLabels = {new: "Pendiente", review: "Para revisar", manual: "Redacción manual", resolved: "Resuelta"};
let tickets = [];
let selected = null;
let manual = false;
let busy = false;

async function api(path, data) {
  if (window.campusBrowserApi) return window.campusBrowserApi(path, data, notice);
  const options = data === undefined ? {} : {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify(data),
  };
  const response = await fetch("/api/" + path, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(typeof error.detail === "string" ? error.detail : "No pudimos completar la solicitud.");
  }
  return response.json();
}

function notice(message, error = false) {
  el("notice").textContent = message;
  el("notice").hidden = !message;
  el("notice").classList.toggle("error", error);
}

function lock(value) {
  busy = value;
  document.querySelectorAll("main button, main textarea, main input").forEach((control) => {
    control.disabled = value;
  });
}

async function task(message, action) {
  if (busy) return;
  lock(true);
  notice(message);
  try {
    await action();
    notice("");
  } catch (error) {
    notice(error.message, true);
  } finally {
    lock(false);
  }
}

function renderQueue() {
  const items = tickets.map((ticket) => {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.className = "ticket";
    if (selected?.id === ticket.id) button.setAttribute("aria-current", "true");
    const text = document.createElement("span");
    text.textContent = ticket.query;
    const status = document.createElement("small");
    status.textContent = stateLabels[ticket.state];
    button.append(text, status);
    button.addEventListener("click", () => {
      if (!busy) openTicket(ticket, true);
    });
    item.append(button);
    return item;
  });
  el("tickets").replaceChildren(...items);
  el("empty").hidden = items.length > 0;
}

function renderTicket() {
  const ticket = selected;
  el("create").hidden = Boolean(ticket);
  el("detail").hidden = !ticket;
  if (!ticket) return;
  const resolved = ticket.state === "resolved";
  const reviewing = ticket.state === "review" && !manual;
  el("state").textContent = manual ? stateLabels.manual : stateLabels[ticket.state];
  el("ticket-text").textContent = ticket.query;
  el("guidance").textContent = manual
    ? (ticket.data.message || "Redactá una respuesta para esta consulta.")
    : (reviewing ? [
        ticket.data.category,
        ticket.data.origin === "demo" ? "Borrador de ejemplo" :
          (ticket.data.origin === "browser" ? "Borrador basado en fuentes" : "Borrador de IA"),
        "Comprobá las fuentes antes de aprobar",
      ].join(" · ") : "");
  const sources = (ticket.data.sources || []).map((source) => {
    const details = document.createElement("details");
    const title = document.createElement("summary");
    title.textContent = source.title + " · " + source.ref;
    const body = document.createElement("p");
    body.textContent = source.body;
    details.append(title, body);
    return details;
  });
  el("sources").replaceChildren(...sources);
  el("citations").hidden = sources.length === 0 || manual;
  el("draft-actions").hidden = resolved || manual;
  el("draft").hidden = ticket.state !== "new";
  el("review").hidden = resolved || (!reviewing && !manual);
  el("reply").value = reviewing ? ticket.data.reply : "";
  el("confirmed").checked = false;
  el("save").textContent = manual ? "Guardar respuesta manual" : "Aprobar respuesta";
  el("resolution").hidden = !resolved;
  el("resolved-text").textContent = resolved ? ticket.data.reply : "";
  const diagnostic = el("diagnostic");
  if (diagnostic) {
    diagnostic.hidden = !ticket.data.metrics;
    el("diagnostic-data").textContent = ticket.data.metrics ? JSON.stringify(ticket.data.metrics, null, 2) : "";
  }
}

function openTicket(ticket, focus = false) {
  selected = ticket;
  manual = ticket.state === "manual";
  renderQueue();
  renderTicket();
  if (focus) el("detail-title").focus();
}

function applyTicket(ticket) {
  tickets = [ticket, ...tickets.filter((item) => item.id !== ticket.id)].slice(0, 40);
  openTicket(ticket, true);
}

el("new").addEventListener("click", () => {
  selected = null;
  notice("");
  renderQueue();
  renderTicket();
  el("query").focus();
});

document.querySelectorAll(".sample").forEach((button) => {
  button.addEventListener("click", () => {
    el("query").value = button.dataset.query;
    el("query").focus();
  });
});

el("create").addEventListener("submit", (event) => {
  event.preventDefault();
  const query = el("query").value.trim();
  if (query.length < 15) {
    notice("Escribí al menos 15 caracteres para describir la consulta.", true);
    return;
  }
  task("Guardando consulta…", async () => {
    applyTicket(await api("tickets", {query}));
    el("create").reset();
  });
});

el("draft").addEventListener("click", () => {
  task("Buscando fuentes y preparando el borrador…", async () => {
    applyTicket(await api("tickets/" + selected.id + "/draft", {revision: selected.revision}));
  });
});

el("manual").addEventListener("click", () => {
  manual = true;
  renderTicket();
  el("reply").focus();
});

el("review").addEventListener("submit", (event) => {
  event.preventDefault();
  const reply = el("reply").value.trim();
  if (reply.length < 20) {
    notice("Escribí una respuesta de al menos 20 caracteres.", true);
    return;
  }
  task("Registrando respuesta…", async () => {
    const action = manual ? "manual" : "approve";
    applyTicket(await api("tickets/" + selected.id + "/" + action, {
      revision: selected.revision, reply, confirmed: el("confirmed").checked,
    }));
  });
});

task("Abriendo la bandeja…", async () => {
  const [status, stored] = await Promise.all([api("status"), api("tickets")]);
  el("mode").textContent = status.mode === "demo" ? "Demostración · datos ficticios"
    : (status.mode === "browser" ? "IA en el navegador · datos ficticios" :
      (["groq", "cloudflare"].includes(status.mode) ? "IA remota · datos ficticios" : "IA local · " + status.model));
  tickets = stored;
  renderQueue();
});
