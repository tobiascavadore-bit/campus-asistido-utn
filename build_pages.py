"""Build the publicly hosted browser edition from the shared interface."""
from pathlib import Path
from hashlib import sha256
import shutil

ROOT = Path(__file__).resolve().parent
WEB = ROOT / "campus" / "static"
PAGES = ROOT / "docs"

for file in ("app.js", "styles.css", "browser-api.mjs", "domain.mjs"):
    shutil.copyfile(WEB / file, PAGES / file)
shutil.copyfile(ROOT / "campus" / "corpus.json", PAGES / "corpus.json")

version = sha256(b"".join((WEB / file).read_bytes() for file in ("app.js", "browser-api.mjs", "domain.mjs"))).hexdigest()[:12]
html = (WEB / "index.html").read_text(encoding="utf-8").replace('/static/', './')
html = html.replace('<script src="./app.js" defer></script>', f'<script type="module" src="./browser-entry.mjs?v={version}"></script>')
html = html.replace('<p class="muted">Usá datos ficticios para probar el flujo.</p>', '''<p class="muted">Usá datos ficticios para probar el flujo. La primera preparación descarga el modelo semántico (aprox. 118 MB). Las consultas quedan en este navegador.</p>''')
html = html.replace('<div id="resolution" hidden>', '''<details id="diagnostic" hidden style="margin-top: 16px; overflow-wrap: anywhere">
            <summary>Datos de la inferencia en este navegador</summary>
            <pre id="diagnostic-data" style="white-space: pre-wrap; font-size: .78rem"></pre>
          </details>
          <div id="resolution" hidden>''')
(PAGES / "index.html").write_text(html, encoding="utf-8")
(PAGES / "browser-entry.mjs").write_text(f'import {{browserApi}} from "./browser-api.mjs?v={version}";\nwindow.campusBrowserApi = browserApi;\nawait import("./app.js?v={version}");\n', encoding="utf-8")
(PAGES / ".nojekyll").touch()
