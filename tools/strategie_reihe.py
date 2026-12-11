"""Reihe nativer Strategieproben (Entwicklungswerkzeug, nicht Teil von CI).

Startet `node test_vm.cjs strategy-probe` für mehrere Testpolitiken und Seeds
parallel auf einem festen SB3 und fasst die BALANCE_RESULT-Zeilen zusammen.
Die Testpolitiken sind synthetische Testspieler mit perfekter Aufgabenlösung,
keine Kinder; das Ergebnis ist eine Regressionsgröße, keine Gewinnquote echter
Spielerinnen und Spieler.

Beispiel:
    python3 tools/strategie_reihe.py --politik adaptive defend counter --seeds 8
    python3 tools/strategie_reihe.py --sb3 /pfad/alt.sb3 --politik counter
"""
import argparse, collections, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SEEDS = (431, 1597, 2903, 7, 99, 1234, 5555, 8080, 4242, 31337, 2718, 9001)


def partie(sb3, politik, seed, limit, ausruestung, geister, stufe):
    env = dict(os.environ, GEISTREICHE_SB3=str(sb3), BALANCE_POLICY=politik, BALANCE_SEED=str(seed),
               BALANCE_LIMIT=str(limit), BALANCE_GEAR=ausruestung, BALANCE_GUARD=geister,
               BALANCE_LEVEL=str(stufe))
    try:
        out = subprocess.run(["node", "test_vm.cjs", "strategy-probe"], cwd=ROOT, env=env,
                             capture_output=True, text=True, timeout=1500).stdout
    except subprocess.TimeoutExpired:
        return None
    for zeile in out.splitlines():
        if zeile.startswith("BALANCE_RESULT "):
            return json.loads(zeile[len("BALANCE_RESULT "):])
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sb3", default=str(ROOT / "Geistreiche.sb3"))
    ap.add_argument("--politik", nargs="+", default=["rush", "expand", "adaptive", "defend", "counter"])
    ap.add_argument("--seeds", type=int, default=8)
    ap.add_argument("--limit", type=int, default=16, help="Beobachtete Runden je Testpartie")
    ap.add_argument("--ausruestung", default="none")
    ap.add_argument("--geister", default="none")
    ap.add_argument("--stufe", type=int, default=3, choices=(1, 2, 3))
    ap.add_argument("--parallel", type=int, default=os.cpu_count() or 2)
    a = ap.parse_args()
    jobs = [(p, s) for p in a.politik for s in SEEDS[:a.seeds]]
    with ThreadPoolExecutor(a.parallel) as ex:
        res = list(ex.map(lambda j: (j, partie(a.sb3, j[0], j[1], a.limit, a.ausruestung, a.geister, a.stufe)), jobs))
    print(f"SB3 {a.sb3}, Stufe {a.stufe}, Beobachtung bis Runde {a.limit}, Ausrüstung {a.ausruestung}, Geister {a.geister}")
    print("| Testpolitik | Blau | Rot | Offen | Fehler | Burgende | Duelle Angriff Blau gewonnen | Duelle Angriff Rot gewonnen |")
    print("|---|---:|---:|---:|---:|---:|---|---|")
    for p in a.politik:
        w = collections.Counter(); burg = fehler = 0; duell = collections.Counter()
        for (q, _), d in res:
            if q != p:
                continue
            if d is None:
                fehler += 1
                continue
            w[d["winner"]] += 1
            burg += d["owners"][0] != 1 or d["owners"][1] != 2
            for o in d["duelOutcomes"]:
                duell[(o["attacker"], o["winner"] == o["attacker"])] += 1
        f = lambda s: f"{duell[(s, True)]}/{duell[(s, True)] + duell[(s, False)]}"
        print(f"| {p} | {w[1]} | {w[2]} | {w[0]} | {fehler} | {burg} | {f(1)} | {f(2)} |")
    return 0 if all(d is not None for _, d in res) else 1


if __name__ == "__main__":
    sys.exit(main())
