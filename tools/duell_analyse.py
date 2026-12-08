"""Erzeugt duellbanken.py: Antibalds öffentliche Routenbanken je Arena.

Entwicklungswerkzeug (benötigt numpy), nicht Teil des Builds. Aufruf:
    python3 tools/duell_analyse.py

Vorgehen je Arena (punktsymmetrisch, Blau startet links, Rot rechts):
1. Vollständige Matrix aller 3125 x 3125 gewöhnlichen Pläne (Angreifer Blau).
2. Gleichgewicht des Nullsummenspiels "Angreifer gewinnt" per
   Multiplicative-Weights; Wertschranken werden ausgegeben.
3. Antibald als Verteidiger nutzt die Spaltenstrategie, als Angreifer die
   punktgespiegelte Zeilenstrategie. Ganzzahlige Gewichte (Wiederholung in der
   Bank) mit begrenzter Ausnutzbarkeit.
4. Leicht: kürzeste Runenwege. Normal (im Build): Gleichgewicht plus doppelt
   gewichtete kürzeste Wege.
5. Schwer mit eigener Magie: je Rolle und Zauber eine beste Antwort auf das
   menschliche Gleichgewicht (Referenzsimulator mit Schild/Stab).
Antibald sieht dabei nie einen menschlichen Plan; alles ist vorab berechnet.
"""
import sys, itertools, json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from duellarenen import (ARENEN, RUNEN, START, alle_plaene, simuliere, sieger,
                         drehe, naive_routen, kandidat)

PLANS = np.array(alle_plaene(), np.int16)
INDEX = {tuple(int(x) for x in p): i for i, p in enumerate(PLANS)}


def move_table(flueche):
    t = np.zeros((16, 6), np.int16)
    for c in range(1, 16):
        for d in range(1, 6):
            t[c, d] = kandidat(c, d, flueche)
    return t


def matrix(flueche):
    move = move_table(flueche)
    n = len(PLANS)
    pa = np.full((n, n), START[0], np.int16)
    pb = np.full((n, n), START[1], np.int16)
    own = np.zeros((n, n, 3), np.int8)
    for s in range(5):
        ca = move[pa, PLANS[:, s][:, None]]
        cb = move[pb, PLANS[:, s][None, :]]
        block = (ca == cb) | ((ca == pb) & (cb == pa))
        pa = np.where(block, pa, ca)
        pb = np.where(block, pb, cb)
        for i, r in enumerate(RUNEN):
            free = own[:, :, i] == 0
            own[:, :, i] = np.where(free & (pa == r), 1, np.where(free & (pb == r), 2, own[:, :, i]))
    a = (own == 1).sum(2)
    b = (own == 2).sum(2)
    return a, b


def gleichgewicht(M, iters=4000):
    M = M.astype(np.float32)
    n, m = M.shape
    eta = np.float32(np.sqrt(8 * np.log(max(n, m)) / iters))
    wr = np.zeros(n, np.float32); wc = np.zeros(m, np.float32)
    ar = np.zeros(n); ac = np.zeros(m)
    for _ in range(iters):
        pr = np.exp(wr - wr.max()); pr /= pr.sum()
        pc = np.exp(wc - wc.max()); pc /= pc.sum()
        ar += pr; ac += pc
        wr += eta * (M @ pc); wc -= eta * (pr @ M)
    ar /= iters; ac /= iters
    return float((ar @ M).min()), float((M @ ac).max()), ar, ac


def quantisiere(p, slots):
    idx = np.argsort(-p)[:slots]
    w = p[idx] / p[idx].sum() * slots
    k = np.floor(w).astype(int)
    for j in np.argsort(-(w - k))[: slots - k.sum()]:
        k[j] += 1
    out = []
    for i, c in zip(idx, k):
        out += [tuple(int(x) for x in PLANS[i])] * int(c)
    return out


def ausnutzbarkeit(win_rows, bank_cols):
    """Bester menschlicher Plan: Anteil gewonnener Bankrouten."""
    cols = [INDEX[r] for r in bank_cols]
    return float(win_rows[:, cols].mean(1).max())


def beste_zauberroute(flueche, rolle_bot, art, menschmix):
    """Rot zaubert genau einmal; beste Antwort auf das menschliche Gleichgewicht."""
    offset = 5 if art == 2 else 9
    magie = ((0, 0), (1, 0) if art == 2 else (0, 1))
    angreifer = 2 if rolle_bot == "angriff" else 1
    beste, wert = None, -1
    for plan in alle_plaene():
        for i, d in enumerate(plan):
            if d == 5:
                continue
            kand = plan[:i] + (d + offset,) + plan[i + 1:]
            w = 0.0
            for mensch, g in menschmix:
                if sieger(simuliere(mensch, kand, flueche, magie), angreifer) == 2:
                    w += g
            if w > wert + 1e-9:
                beste, wert = kand, w
    return beste, wert


def main():
    out, bericht = {}, []
    for nr, (name, flueche) in enumerate(ARENEN, 1):
        a, b = matrix(flueche)
        att = a > b            # Blau greift an und gewinnt
        hold = a >= b          # Blau verteidigt erfolgreich
        lo, hi, prow, pcol = gleichgewicht(att)
        naive = naive_routen(flueche)
        # Antibald verteidigt: Spaltenstrategie (Rot-Sicht direkt).
        for slots in (12, 16, 20, 24):
            verteidigung = quantisiere(pcol, slots)
            angriff = [drehe(r) for r in quantisiere(prow, slots)]
            ea = ausnutzbarkeit(att, verteidigung)
            ed = 1 - ausnutzbarkeit(hold, angriff)
            if ea <= hi + 0.04 and ed >= lo - 0.04:
                break
        # Normal: Gleichgewicht plus doppelt gewichtete kürzeste Wege (wird im Build
        # aus schwer + leicht zusammengesetzt, hier nur zur Auswertung).
        normal_v = verteidigung + naive * 2
        normal_a = angriff + naive * 2
        e = lambda bank: ausnutzbarkeit(att, bank)
        h = lambda bank: ausnutzbarkeit(hold, bank)
        zeile = (f"Arena {nr} {name} Flüche {flueche}: Angriffswert {lo:.3f}..{hi:.3f}; "
                 f"bester Mensch als Angreifer gegen leicht/normal/schwer: {e(naive):.2f}/{e(normal_v):.2f}/{e(verteidigung):.2f}; "
                 f"als Verteidiger: {h(naive):.2f}/{h(normal_a):.2f}/{h(angriff):.2f}; Bankgröße {len(verteidigung)}")
        print(zeile, flush=True)
        bericht.append(zeile)

        # Gegnermischung der Zauberrouten: dieselbe quantisierte, kaum ausnutzbare
        # Gleichgewichtsbank, aus menschlicher Sicht (Blau).
        def gleich(bank):
            return [(r, bank.count(r) / len(bank)) for r in dict.fromkeys(bank)]
        mensch = {"verteidigung": gleich([drehe(r) for r in angriff]),
                  "angriff": gleich([drehe(r) for r in verteidigung])}
        zauber = {}
        for rolle, mm in mensch.items():
            for art in (2, 3):
                route, w = beste_zauberroute(flueche, rolle, art, mm)
                zauber[f"{rolle}_{art}"] = route
                bericht.append(f"  Zauberroute Antibald {rolle} {'Schild' if art == 2 else 'Stab'}: {route}, gewinnt {w:.2f} gegen die Gleichgewichtsbank")
                print(bericht[-1], flush=True)
        out[nr] = dict(name=name, flueche=tuple(flueche), wert=(round(lo, 3), round(hi, 3)),
                       leicht=tuple(naive),
                       schwer_verteidigung=tuple(verteidigung), schwer_angriff=tuple(angriff), zauber=zauber)
    text = '"""Generiert von tools/duell_analyse.py – nicht von Hand bearbeiten.\n\n' + "\n".join(bericht) + '\n"""\nBANKEN = ' + repr(out) + "\n"
    (ROOT / "duellbanken.py").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
