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
5. Schwer mit eigener Magie: je Rolle und Zauber eine eigene Gleichgewichtsbank
   über gewöhnliche Routen und Routen mit genau einem Zauber (Spaltengenerierung
   gegen alle 3125 menschlichen Pläne). Sie wird nur übernommen, wenn sie nicht
   ausnutzbarer ist als die gewöhnliche Bank; sonst bleibt die gewöhnliche.
   (Frühere Fassung: eine feste Zauberroute mit Gewicht 1/4. Die war öffentlich
   und deterministisch und hob die Siegchance des besten Menschen von etwa
   1/3 auf etwa 1/2 – Magie schadete Antibald.)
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


def zauber_varianten(plan, art):
    offset = 5 if art == 2 else 9
    return [plan[:i] + (d + offset,) + plan[i + 1:] for i, d in enumerate(plan) if d != 5]


def zauberbank(flueche, rolle_bot, art, basis, slots=24, runden=5, top=60):
    """Gleichgewichtsbank für Antibald mit genau einem verfügbaren Zauber.

    Zeilen: alle gewöhnlichen menschlichen Pläne (Blau). Spalten: Antibalds
    Routen (Rot), schrittweise ergänzt um beste Antworten auf die aktuelle
    menschliche Mischung. Rückgabe: (Bank, Ausnutzbarkeit, Ausnutzbarkeit der Basis).
    """
    magie = ((0, 0), (1, 0) if art == 2 else (0, 1))
    angreifer = 2 if rolle_bot == "angriff" else 1
    menschen = alle_plaene()

    def spalte(route):
        return np.array([sieger(simuliere(m, route, flueche, magie), angreifer) == 1
                         for m in menschen], np.float32)

    def ausnutz(bank):
        return float(np.mean([cache[r] for r in bank], 0).max())

    cache = {}
    kandidaten = list(dict.fromkeys(basis))
    for r in list(kandidaten):
        kandidaten += zauber_varianten(r, art)
    alle = [r for p in menschen for r in [p] + zauber_varianten(p, art)]
    for _ in range(runden):
        for r in kandidaten:
            if r not in cache:
                cache[r] = spalte(r)
        H = np.stack([cache[r] for r in kandidaten], 1)
        lo, hi, prow, pcol = gleichgewicht(H, 3000)
        # beste Antwort Antibalds auf die (gekürzte) menschliche Mischung
        idx = np.argsort(-prow)[:top]
        mix = [(menschen[i], prow[i]) for i in idx]
        g = sum(w for _, w in mix)
        beste, wert = None, 2.0
        for r in alle:
            if r in cache:
                continue
            w = 0.0
            for m, gw in mix:
                if sieger(simuliere(m, r, flueche, magie), angreifer) == 1:
                    w += gw
                    if w >= wert:
                        break
            if w < wert:
                beste, wert = r, w
        if beste is None or wert / g >= lo - 1e-3:
            break
        kandidaten.append(beste)
    bank, ziel = None, None
    for n in (12, 16, 20, 24, 32):
        k = pcol[np.argsort(-pcol)[:n]]
        w = k / k.sum() * n
        cnt = np.floor(w).astype(int)
        for j in np.argsort(-(w - cnt))[: n - cnt.sum()]:
            cnt[j] += 1
        b = []
        for i, c in zip(np.argsort(-pcol)[:n], cnt):
            b += [kandidaten[i]] * int(c)
        e = ausnutz(b)
        if bank is None or e < ziel - 1e-9:
            bank, ziel = b, e
        if e <= hi + 0.03:
            break
    for r in basis:
        if r not in cache:
            cache[r] = spalte(r)
    return bank, ziel, ausnutz(basis), (lo, hi)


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

        zauber = {}
        for rolle, basis in (("verteidigung", verteidigung), ("angriff", angriff)):
            for art in (2, 3):
                bank, e, e0, (zlo, zhi) = zauberbank(flueche, rolle, art, basis)
                nimm = e <= e0 + 1e-9
                zauber[f"{rolle}_{art}"] = tuple(bank) if nimm else tuple(basis)
                bericht.append(f"  Zauberbank Antibald {rolle} {'Schild' if art == 2 else 'Stab'}: "
                               f"bester Mensch gewinnt {e:.2f} (ohne Magie {e0:.2f}, Wert {zlo:.3f}..{zhi:.3f}); "
                               f"{'übernommen' if nimm else 'verworfen, gewöhnliche Bank'}; "
                               f"{sum(any(x > 5 for x in r) for r in bank)}/{len(bank)} Zauberrouten")
                print(bericht[-1], flush=True)
        out[nr] = dict(name=name, flueche=tuple(flueche), wert=(round(lo, 3), round(hi, 3)),
                       leicht=tuple(naive),
                       schwer_verteidigung=tuple(verteidigung), schwer_angriff=tuple(angriff), zauber=zauber)
    text = '"""Generiert von tools/duell_analyse.py – nicht von Hand bearbeiten.\n\n' + "\n".join(bericht) + '\n"""\nBANKEN = ' + repr(out) + "\n"
    (ROOT / "duellbanken.py").write_text(text, encoding="utf-8")


if __name__ == "__main__":
    main()
