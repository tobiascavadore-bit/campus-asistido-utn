"""Copy the already-tested frontend into the Worker assets directory."""
from pathlib import Path
import shutil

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
shutil.copyfile(ROOT / "docs" / "openapi.json", DIST / "openapi.json")
