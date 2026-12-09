"""Messvarianten für tools/editor_load_time.cjs (nur zur Ursachenanalyse).

python3 tools/ladevarianten.py <eingabe.sb3> <ausgabeordner>
erzeugt
  ohne_rueckmeldebilder.sb3 – Bühne ohne „Richtig/Falsch/Aufloesung N“
  ein_kostuem.sb3           – jede Figur nur mit ihrem ersten Kostüm (Untergrenze)
Die Varianten sind nicht spielbar; sie zeigen nur, welcher Anteil der
Editor-Ladezeit an welchen Kostümen hängt.
"""
import json, re, sys, zipfile
from pathlib import Path

def write(src, dst, keep):
    project = json.loads(src.read("project.json"))
    used = set()
    for t in project["targets"]:
        t["costumes"] = [c for i, c in enumerate(t["costumes"]) if keep(t, i, c)]
        t["currentCostume"] = 0
        used.update(c["md5ext"] for c in t["costumes"])
        used.update(s["md5ext"] for s in t["sounds"])
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as out:
        out.writestr("project.json", json.dumps(project, ensure_ascii=False))
        for name in sorted(used):
            out.writestr(name, src.read(name))

src = zipfile.ZipFile(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(exist_ok=True)
feedback = re.compile(r"^(Richtig|Falsch|Aufloesung) \d+$")
write(src, out / "ohne_rueckmeldebilder.sb3", lambda t, i, c: not (t["isStage"] and feedback.match(c["name"])))
write(src, out / "ein_kostuem.sb3", lambda t, i, c: i == 0)
