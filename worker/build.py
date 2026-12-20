"""Copy the already-tested frontend into the Worker assets directory."""
from pathlib import Path
import shutil
import json

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "campus" / "static"
DIST = ROOT / "worker" / "dist"
(DIST / "static").mkdir(parents=True, exist_ok=True)
for file in ("app.js", "styles.css"):
    shutil.copyfile(WEB / file, DIST / "static" / file)
html = (WEB / "index.html").read_text(encoding="utf-8")
html = html.replace('<div id="resolution" hidden>', '''<details id="diagnostic" hidden class="diagnostics">
            <summary>Datos de ejecución en el servidor</summary>
            <pre id="diagnostic-data"></pre>
          </details>
          <div id="resolution" hidden>''')
(DIST / "index.html").write_text(html, encoding="utf-8")
with (DIST / "static" / "styles.css").open("a", encoding="utf-8") as output:
    output.write("\n.diagnostics {margin-top: 16px; overflow-wrap: anywhere;}\n.diagnostics pre {white-space: pre-wrap; font-size: .8rem;}\n")
contract = json.loads((ROOT / "docs" / "openapi.json").read_text(encoding="utf-8"))
contract["info"] = {"title": "Campus Asistido · API del Worker", "version": "1.0.0",
                    "description": "Abrir la bandeja (GET /) para iniciar una sesión de demostración firmada. Datos ficticios."}
contract["paths"]["/"] = {"get": {"summary": "Inicializar sesión", "responses": {"200": {"description": "Bandeja HTML y cookie de sesión"}}}}
contract["components"]["securitySchemes"] = {"session": {"type": "apiKey", "in": "cookie", "name": "campus_demo"}}
for path, methods in contract["paths"].items():
    if path.startswith("/api/tickets"):
        for method, operation in methods.items():
            operation["security"] = [{"session": []}]
            for code, description in (("401", "Sesión inválida"), ("429", "Cuota alcanzada"), ("409", "Revisión desactualizada")):
                operation["responses"][code] = {"description": description}
(DIST / "openapi.json").write_text(json.dumps(contract, ensure_ascii=False, indent=2), encoding="utf-8")
