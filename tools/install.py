#!/usr/bin/env python3
"""Install the canonical native Scratch game and desktop entry, atomically."""
from pathlib import Path
import argparse, hashlib, os, shutil, subprocess, tempfile, zipfile, json
ROOT=Path(__file__).resolve().parent.parent
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def atomic_write(path,data,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False,suffix=path.suffix) as f:
        tmp=Path(f.name);f.write(data)
    try:
        os.chmod(tmp,mode)
        if path.suffix==".desktop" and (validator:=shutil.which("desktop-file-validate")):
            subprocess.run([validator,str(tmp)],check=True)
        os.replace(tmp,path)
    finally:
        if tmp.exists():tmp.unlink()
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--editor",type=Path)
    parser.add_argument("--home",type=Path,default=Path.home())
    args=parser.parse_args()
    home=args.home.resolve()
    editor=args.editor or (Path(found) if (found:=shutil.which("turbowarp-desktop")) else home/".nix-profile/bin/turbowarp-desktop")
    editor=editor.absolute()
    if not editor.is_file() or not os.access(editor,os.X_OK):raise SystemExit("Install TurboWarp Desktop or pass --editor")
    src=ROOT/"Geistreiche.sb3"
    with zipfile.ZipFile(src) as z:
        if z.testzip() is not None:raise SystemExit("Corrupt SB3")
        p=json.loads(z.read("project.json"))
        if p["targets"][0]["name"]!="Stage":raise SystemExit("Invalid Scratch stage")
    target=home/".local/share/geistreiche/Geistreiche.sb3"
    entry=home/".local/share/applications/geistreiche.desktop"
    data=f"""[Desktop Entry]
Type=Application
Name=Geistreiche – Bekämpft die Entgeisterung
GenericName=Scratch-Strategiespiel
Comment=Rundenbasierte Kartenstrategie mit Leselernen und Scratch-Programmierung
Exec="{editor}" "{target}"
TryExec={editor}
Icon=applications-games
Terminal=false
Categories=Game;StrategyGame;
Keywords=Geistreiche;Scratch;TurboWarp;Lernspiel;Lesen;
StartupNotify=true
"""
    atomic_write(target,src.read_bytes())
    atomic_write(entry,data.encode())
    assert digest(src)==digest(target) and entry.read_text()==data
    print(json.dumps({"installed":str(target),"launcher":str(entry),"sha256":digest(target)},ensure_ascii=False))
if __name__=="__main__":main()
