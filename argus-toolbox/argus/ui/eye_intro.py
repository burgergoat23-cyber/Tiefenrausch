#!/usr/bin/env python3
"""
Auge-Intro fuer die Terminal-Toolbox.

Ablauf (ca. 14 s):
  1. Ein Auge aus orangen Buchstaben oeffnet sich, schaut herum, blinzelt
  2. Kamera zoomt in die Pupille
  3. In der Pupille: Weltraum, Sterne fliegen vorbei
  4. Ein orange-goldener, gestreifter Planet taucht auf
  5. Der Name des Tools baut sich gross auf

Starten:   python eye_intro.py          (Taste druecken = ueberspringen)
           python eye_intro.py --ende   (Abschied: aus der Pupille heraus, Auge schliesst sich)
Vorschau:  python eye_intro.py --video intro.mp4   (braucht Pillow + ffmpeg)
           python eye_intro.py --video ende.mp4 --ende

In die Toolbox einbauen: vor app.run()  play_intro(),  danach  play_outro().
Benoetigt nur: numpy
"""
import math
import os
import shutil
import sys
import time

import numpy as np

# ------------------------------------------------------------------
# Hier Name und Untertitel aendern
NAME = "ARGUS"
SUBTITLE = "PRIVATE TERMINAL  //  v1.0"

# Farbe des Namens: "amber", "cyan", "green", "red", "ice" oder "purple"
THEME = "amber"
THEMES = {
    #           oben               unten              Schatten            Rauschen            Untertitel
    "purple": ((0.88, 0.74, 1.0), (0.56, 0.30, 1.0), (0.30, 0.14, 0.50), (0.75, 0.55, 1.0), (0.70, 0.62, 0.85)),
    "amber":  ((1.0, 0.86, 0.45), (1.0, 0.50, 0.08), (0.40, 0.18, 0.04), (1.0, 0.70, 0.25), (0.85, 0.70, 0.50)),
    "cyan":   ((0.70, 1.0, 1.0),  (0.05, 0.70, 0.95), (0.03, 0.22, 0.35), (0.40, 0.90, 1.0),  (0.55, 0.80, 0.85)),
    "green":  ((0.75, 1.0, 0.70), (0.10, 0.85, 0.30), (0.03, 0.28, 0.08), (0.45, 1.0, 0.50),  (0.55, 0.85, 0.60)),
    "red":    ((1.0, 0.65, 0.55), (0.90, 0.08, 0.10), (0.35, 0.03, 0.04), (1.0, 0.35, 0.30),  (0.85, 0.55, 0.55)),
    "ice":    ((1.0, 1.0, 1.0),   (0.60, 0.70, 0.85), (0.20, 0.24, 0.32), (0.85, 0.90, 1.0),  (0.70, 0.75, 0.85)),
}
# ------------------------------------------------------------------

DURATION = 14.0
FPS = 30

RAMP = " .`:-=+rxzcvunXYUJCLQ0OZmwqpdbkhao*#MW&8%B@$"
RAMP_CODES = np.array([ord(c) for c in RAMP], dtype=np.uint32)
NR = len(RAMP)
SCRAMBLE = np.array([ord(c) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789#$%&@*+"], dtype=np.uint32)
FULL, SHADE = ord("█"), ord("░")

_F = {
    "A": " ### |#   #|#   #|#####|#   #|#   #|#   #",
    "B": "#### |#   #|#   #|#### |#   #|#   #|#### ",
    "C": " ####|#    |#    |#    |#    |#    | ####",
    "D": "#### |#   #|#   #|#   #|#   #|#   #|#### ",
    "E": "#####|#    |#    |#### |#    |#    |#####",
    "F": "#####|#    |#    |#### |#    |#    |#    ",
    "G": " ####|#    |#    |#  ##|#   #|#   #| ####",
    "H": "#   #|#   #|#   #|#####|#   #|#   #|#   #",
    "I": "#####|  #  |  #  |  #  |  #  |  #  |#####",
    "J": "  ###|   # |   # |   # |   # |#  # | ##  ",
    "K": "#   #|#  # |# #  |##   |# #  |#  # |#   #",
    "L": "#    |#    |#    |#    |#    |#    |#####",
    "M": "#   #|## ##|# # #|# # #|#   #|#   #|#   #",
    "N": "#   #|##  #|# # #|#  ##|#   #|#   #|#   #",
    "O": " ### |#   #|#   #|#   #|#   #|#   #| ### ",
    "P": "#### |#   #|#   #|#### |#    |#    |#    ",
    "Q": " ### |#   #|#   #|#   #|# # #|#  # | ## #",
    "R": "#### |#   #|#   #|#### |# #  |#  # |#   #",
    "S": " ####|#    |#    | ### |    #|    #|#### ",
    "T": "#####|  #  |  #  |  #  |  #  |  #  |  #  ",
    "U": "#   #|#   #|#   #|#   #|#   #|#   #| ### ",
    "V": "#   #|#   #|#   #|#   #|#   #| # # |  #  ",
    "W": "#   #|#   #|#   #|# # #|# # #|## ##|#   #",
    "X": "#   #|#   #| # # |  #  | # # |#   #|#   #",
    "Y": "#   #|#   #| # # |  #  |  #  |  #  |  #  ",
    "Z": "#####|    #|   # |  #  | #   |#    |#####",
    "0": " ### |#   #|#  ##|# # #|##  #|#   #| ### ",
    "1": "  #  | ##  |  #  |  #  |  #  |  #  | ### ",
    "2": " ### |#   #|    #|   # |  #  | #   |#####",
    "3": "#### |    #|    #| ### |    #|    #|#### ",
    "4": "#   #|#   #|#   #|#####|    #|    #|    #",
    "5": "#####|#    |#    |#### |    #|    #|#### ",
    "6": " ### |#    |#    |#### |#   #|#   #| ### ",
    "7": "#####|    #|   # |  #  |  #  |  #  |  #  ",
    "8": " ### |#   #|#   #| ### |#   #|#   #| ### ",
    "9": " ### |#   #|#   #| ####|    #|    #| ### ",
    "-": "     |     |     |#####|     |     |     ",
    " ": "     |     |     |     |     |     |     ",
}


def _hash(a, b, seed=0):
    h = (a.astype(np.uint64) * np.uint64(374761393)
         + b.astype(np.uint64) * np.uint64(668265263)
         + np.uint64(seed) * np.uint64(2246822519)) & np.uint64(0xFFFFFFFF)
    h = ((h ^ (h >> np.uint64(13))) * np.uint64(1274126177)) & np.uint64(0xFFFFFFFF)
    h = h ^ (h >> np.uint64(16))
    return h.astype(np.float64) / 4294967295.0


def _ss(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def _ssf(e0, e1, x):
    return float(_ss(e0, e1, np.float64(x)))


# Blickrichtung: (Zeit, x, y) – das Auge schaut herum und dann in die Kamera
_GAZE = [(0.0, 0, 0), (1.05, 0, 0), (1.22, -0.36, 0.03), (1.75, -0.36, 0.03),
         (1.92, 0.37, 0.0), (2.45, 0.37, 0.0), (2.62, 0.30, -0.15), (2.85, 0.30, -0.15),
         (3.02, -0.24, -0.12), (3.25, -0.24, -0.12), (3.42, 0.0, 0.0), (99, 0, 0)]
_BLINKS = [2.15, 3.62, 3.88]


def _gaze(t):
    for (t0, x0, y0), (t1, x1, y1) in zip(_GAZE, _GAZE[1:]):
        if t0 <= t < t1:
            p = _ssf(t0, t1, t)
            jit = 0.012 * math.sin(t * 23.0) * (1 - _ssf(4.4, 4.6, t))
            return x0 + (x1 - x0) * p + jit, y0 + (y1 - y0) * p
    return 0.0, 0.0


def _blink(t):
    c = 0.0
    for tb in _BLINKS:
        d = abs(t - tb) / 0.12
        if d < 1:
            c = max(c, (1 - d) ** 0.6)
    return c


def _glitch(t):
    for t0, dur in ((1.0, 0.10), (4.35, 0.16), (10.75, 0.12), (11.3, 0.08), (13.0, 0.10)):
        if t0 <= t < t0 + dur:
            return True
    return False


# Sterne (fest, damit jeder Durchlauf gleich aussieht)
_rng = np.random.default_rng(7)
NSTAR = 420
STAR_X = _rng.uniform(-1, 1, NSTAR)
STAR_Y = _rng.uniform(-1, 1, NSTAR)
STAR_Z = _rng.uniform(0, 1, NSTAR)
_TG = np.linspace(0, DURATION + 1, 4000)
_SPEED = 0.04 + 0.02 * _ss(2.5, 3.5, _TG) + 0.85 * _ss(5.2, 6.6, _TG) * (1 - 0.8 * _ss(8.0, 9.6, _TG))
_TRAVEL = np.concatenate([[0], np.cumsum((_SPEED[1:] + _SPEED[:-1]) / 2 * np.diff(_TG))])


class _Grid:
    def __init__(self, W, H):
        self.W, self.H = W, H
        X, Y = np.meshgrid(np.arange(W), np.arange(H))
        self.X, self.Y = X, Y
        self.R = min(W / 2.0, float(H))  # Zellen sind ~2x so hoch wie breit
        self.sx = (X - (W - 1) / 2.0) / self.R
        self.sy = (Y - (H - 1) / 2.0) * 2.0 / self.R
        self.rnd = _hash(X, Y, 1)
        self.name_mask, self.name_shadow, self.name_settle, self.name_rowf, self.sub = self._layout_name()

    def _layout_name(self):
        W, H = self.W, self.H
        text = NAME.upper()
        glyph_w = 6 * len(text) - 1
        sx = max(1, min(4, int(W * 0.84 // glyph_w)))
        sy = max(1, round(sx / 2))
        mask = np.zeros((H, W), bool)
        ox = (W - glyph_w * sx) // 2
        oy = max(0, (H - 7 * sy) // 2 - 1)
        for i, ch in enumerate(text):
            rows = _F.get(ch, _F[" "]).split("|")
            for r, line in enumerate(rows):
                for c, p in enumerate(line):
                    if p == "#":
                        x0 = ox + (i * 6 + c) * sx
                        y0 = oy + r * sy
                        mask[max(0, y0):min(H, y0 + sy), max(0, x0):min(W, x0 + sx)] = True
        shadow = np.zeros_like(mask)
        shadow[1:, 1:] = mask[:-1, :-1]
        shadow &= ~mask
        colf = np.clip((self.X - ox) / max(1, glyph_w * sx), 0, 1)
        settle = 10.7 + 1.1 * colf + 0.25 * self.rnd
        rowf = np.clip((self.Y - oy) / max(1, 7 * sy - 1), 0, 1)
        sub_row = min(H - 1, oy + 7 * sy + 1)
        sub_col = max(0, (W - len(SUBTITLE)) // 2)
        return mask, shadow, settle, rowf, (sub_row, sub_col)


_grid_cache = {}


def render(t, W, H, schliessen=0.0, aus=0.0):
    """Gibt (Zeichen-Codes HxW, Farben HxWx3 von 0..1) fuer Zeitpunkt t zurueck.

    ``schliessen`` (0..1) schliesst das Auge zusaetzlich, ``aus`` (0..1) blendet alles aus.
    """
    key = (W, H)
    if key not in _grid_cache:
        _grid_cache.clear()
        _grid_cache[key] = _Grid(W, H)
    g = _grid_cache[key]
    sx, sy = g.sx, g.sy

    bright = np.zeros((H, W))
    color = np.zeros((H, W, 3))
    forced = np.zeros((H, W), np.uint32)  # 0 = Zeichen aus Helligkeit

    # ---------------- Auge ----------------
    zp = _ssf(4.4, 8.2, t) ** 1.7
    zoom = (1.0 + 0.04 * min(t, 4.4)) * math.exp(math.log(18.0) * zp)
    ex = sx / (1.2 * zoom)
    ey = sy / (1.2 * zoom)
    rowh = 2.0 / (g.R * 1.2 * zoom)          # Hoehe einer Zeile in Augen-Koordinaten
    gx, gy = _gaze(t)
    closure = max(_blink(t), float(schliessen))
    opening = 0.45 * _ssf(0.15, 0.55, t) + 0.55 * _ssf(0.8, 1.05, t)
    o = opening * (1 - closure)

    # Lider (oben + unten, treffen sich beim Blinzeln)
    w = np.clip(1 - ex * ex, 0, None)
    y0 = 0.12 * w
    top = y0 + (-0.72 * w - y0) * o
    bot = y0 + (0.58 * w - y0) * o
    inside = (ey > top) & (ey < bot) & (np.abs(ex) < 1)
    lidd = np.minimum(ey - top, bot - ey)

    # Iris-Koordinaten (Iris wird schmaler, wenn das Auge zur Seite schaut)
    ix = (ex - gx) / (1 - 0.22 * abs(gx))
    iy = (ey - gy) / (1 - 0.30 * abs(gy))
    r = np.hypot(ix, iy)
    ang = np.arctan2(iy, ix)
    rp = (0.13 + 0.010 * math.sin(t * 3.1) + 0.06 * _ssf(3.9, 4.5, t)
          - 0.025 * _ssf(0.9, 1.3, t) * (1 - _ssf(3.4, 3.9, t)) + 0.05 * zp)

    # Hintergrund
    b = 0.06 + 0.06 * g.rnd
    c = np.broadcast_to(np.array([0.55, 0.38, 0.28]), (H, W, 3)).copy()

    # Haut ums Auge (deckt das Auge beim Blinzeln ab)
    skin = (ey > -0.72 * w - 0.12) & (ey < 0.58 * w + 0.07) & (np.abs(ex) < 1.08) & ~inside
    b = np.where(skin, 0.11 + 0.07 * g.rnd, b)
    c[skin] = [0.80, 0.55, 0.42]
    # Lidfalte
    crease = (np.abs(ey - (-0.92 * w * (0.86 + 0.14 * o) - 0.03)) < 0.6 * rowh) & (np.abs(ex) < 0.82)
    b = np.where(crease, 0.32, b)
    c[crease] = [0.85, 0.52, 0.34]

    # Lederhaut mit Adern
    rs = np.hypot(ex, ey * 1.4)
    scl = (0.55 + 0.14 * g.rnd - 0.24 * rs) * (0.30 + 0.70 * _ss(0.0, 0.10, lidd))
    b = np.where(inside, scl, b)
    c[inside] = [0.78, 0.74, 0.70]
    sang = np.arctan2(ey, ex)
    vein = inside & (rs > 0.52) & (np.abs(np.sin(sang * 11 + 7 * rs + 2 * np.sin(sang * 3))) < 0.07)
    b = np.where(vein, 0.42, b)
    c[vein] = [0.95, 0.35, 0.30]

    # Iris
    iris = inside & (r < 0.48)
    fib = 0.5 + 0.5 * np.sin(ang * 38 + 3 * np.sin(ang * 7 + r * 4) + r * 10)
    crypt = _hash(np.floor((ang + 4) * 7).astype(np.int64), np.floor(r * 22).astype(np.int64), 5) > 0.82
    ib = 0.62 + 0.45 * fib * (0.6 + 0.4 * g.rnd)
    ib = np.where(crypt & (r > rp + 0.06), ib * 0.45, ib)
    ib *= 0.72 + 0.55 * np.exp(-((r - rp - 0.10) / 0.09) ** 2)
    ib *= _ss(0.48, 0.38, r) * 0.75 + 0.25      # dunkler Rand (Limbus)
    ib *= _ss(0.0, 0.08, lidd) * 0.6 + 0.4      # Schatten vom Lid
    b = np.where(iris, ib, b)
    mix = np.clip((r - rp) / (0.48 - rp), 0, 1)[..., None]
    icol = (1 - mix) * np.array([1.0, 0.66, 0.12]) + mix * np.array([0.85, 0.34, 0.10])
    c = np.where(iris[..., None], icol, c)

    # Lichtreflexe
    hl = inside & (np.hypot(ex - gx + 0.17, ey - gy + 0.16) < 0.065)
    hl2 = inside & (np.hypot(ex - gx - 0.12, ey - gy - 0.13) < 0.025)
    b = np.where(hl | hl2, 1.0, b)
    c[hl | hl2] = [1.0, 0.97, 0.92]

    # Pupille = Fenster ins All
    pupil = inside & (r < rp)
    if zoom > 12:
        pupil = r < rp
    b = np.where(pupil, 0.0, b)
    ring = inside & (r >= rp) & (r < rp + 0.025)
    b = np.where(ring, b * 0.35, b)

    # Lidraender + Wimpern
    upper = (np.abs(ey - top) < 0.6 * rowh) & (np.abs(ex) < 1)
    lower = (np.abs(ey - bot) < 0.6 * rowh) & (np.abs(ex) < 0.95) & ~upper
    b = np.where(upper, 0.85, b)
    c[upper] = [1.0, 0.60, 0.26]
    b = np.where(lower, 0.42, b)
    c[lower] = [0.92, 0.56, 0.36]
    above = top - ey
    lash = ((above > 0.6 * rowh) & (above < 2.3 * rowh) & (np.abs(ex) < 0.85)
            & (_hash(g.X, g.Y, 9) > 0.35) & ~inside)
    b = np.where(lash, 0.60, b)
    c[lash] = [0.75, 0.42, 0.22]
    forced[lash] = np.where(ex[lash] < -0.28, ord("\\"), np.where(ex[lash] > 0.28, ord("/"), ord("|")))
    forced[upper] = np.where(o < 0.08, ord("="), 0)
    bright, color = b, c

    # ---------------- Weltraum ----------------
    space_vis = 0.4 * _ssf(2.4, 3.4, t) + 0.6 * _ssf(4.8, 6.2, t)
    name_dim = 1 - 0.65 * _ssf(10.3, 11.2, t)
    if space_vis > 0:
        # ruhige Hintergrundsterne
        tw = _hash(g.X, g.Y, 3)
        bg = pupil & (tw > 0.985)
        flick = 0.5 + 0.5 * np.sin(t * 4 + tw * 60)
        bright = np.where(bg, (0.25 + 0.35 * flick) * space_vis * name_dim, bright)
        color[bg] = [0.85, 0.85, 1.0]
        forced[bg] = ord(".")

        travel = float(np.interp(t, _TG, _TRAVEL))
        spd = float(np.interp(t, _TG, _SPEED))
        depth = np.mod(STAR_Z - travel, 1.0) * 0.95 + 0.05
        tail = np.clip(depth + 0.05 * spd / 0.9 + 0.004, None, 1.0)
        for k, f in enumerate(np.linspace(0, 1, 6)):
            d = depth + (tail - depth) * f
            px = STAR_X / d * 0.22
            py = STAR_Y / d * 0.22
            col = np.round(px * g.R + (W - 1) / 2).astype(int)
            row = np.round(py * g.R / 2 + (H - 1) / 2).astype(int)
            ok = (col >= 0) & (col < W) & (row >= 0) & (row < H)
            col, row = col[ok], row[ok]
            sb = ((1 - depth[ok]) ** 1.4) * (1 - 0.8 * f) * space_vis * name_dim
            m = pupil[row, col] & (sb > bright[row, col])
            col, row, sb = col[m], row[m], sb[m]
            bright[row, col] = sb
            color[row, col] = [0.95, 0.95, 1.0]
            if k == 0:
                forced[row, col] = np.where(sb > 0.45, ord("+"), ord("*"))
            else:
                horiz = np.abs(STAR_X[ok][m]) > np.abs(STAR_Y[ok][m]) * 2
                forced[row, col] = np.where(horiz, ord("-"), np.where(np.abs(STAR_Y[ok][m]) > np.abs(STAR_X[ok][m]) * 2, ord("|"), ord("'")))

    # ---------------- Planet ----------------
    grow = _ssf(7.9, 9.9, t)
    if grow > 0:
        pr = 0.62 * grow
        cy = -0.04
        dx = sx / pr
        dy = (sy - cy) / pr
        d = np.hypot(dx, dy)
        pl = d < 1
        nz = np.sqrt(np.clip(1 - d * d, 0, 1))
        L = np.array([-0.55, -0.45, 0.70])
        L = L / np.linalg.norm(L)
        shade = np.clip(0.18 + 0.9 * (dx * L[0] + dy * L[1] + nz * L[2]), 0, 1)
        band = np.sin(dy * 10 + 1.4 * np.sin(dx * 2.2 + t * 0.9) + t * 0.4)
        pb = np.clip(shade * 1.3, 0, 1) * (0.7 + 0.3 * (band > -0.2)) * grow * name_dim
        bright = np.where(pl, pb, bright)
        m2 = (0.5 + 0.5 * band)[..., None]
        pcol = (1 - m2) * np.array([0.95, 0.32, 0.08]) + m2 * np.array([1.0, 0.78, 0.35])
        color = np.where(pl[..., None], pcol, color)
        pch = np.where(band > 0.35, ord("="), np.where(band > -0.35, ord("~"), ord("-")))
        forced = np.where(pl & (pb > 0.06), pch, np.where(pl, 0, forced)).astype(np.uint32)
        rim = (d >= 1) & (d < 1.07) & pupil
        bright = np.where(rim, np.maximum(bright, 0.22 * grow * name_dim), bright)
        color[rim] = [1.0, 0.55, 0.15]
        forced[rim] = ord(".")

    # ---------------- Zeichen waehlen ----------------
    flick = _hash(g.X, g.Y, int(t * 7) + 11)
    jit = np.where(g.rnd < 0.35, flick, g.rnd)
    idx = np.clip(bright * (NR - 1) + (jit - 0.5) * 8, 1, NR - 1).astype(int)
    chars = np.where(bright > 0.04, RAMP_CODES[idx], ord(" ")).astype(np.uint32)
    chars = np.where((forced > 0) & (bright > 0.04), forced, chars)
    out_col = color * (0.30 + 0.70 * np.clip(bright, 0, 1))[..., None]

    # ---------------- Name ----------------
    if t > 10.3:
        nm = g.name_mask
        st = g.name_settle
        scr = nm & (t > st - 0.7) & (t < st)
        done = nm & (t >= st)
        pick = SCRAMBLE[(_hash(g.X, g.Y, int(t * 30)) * len(SCRAMBLE)).astype(int) % len(SCRAMBLE)]
        chars = np.where(scr, pick, chars)
        T = THEMES[THEME]
        out_col[scr] = T[3]
        chars = np.where(done, FULL, chars)
        rf = g.name_rowf[..., None]
        glow = 1 + 0.6 * np.exp(-((t - st) / 0.15) ** 2)[..., None]
        ncol = ((1 - rf) * np.array(T[0]) + rf * np.array(T[1])) * glow
        out_col = np.where(done[..., None], np.clip(ncol, 0, 1), out_col)
        shd = g.name_shadow & (t >= st)
        chars = np.where(shd, SHADE, chars)
        out_col[shd] = T[2]

        # Untertitel tippen
        row, col0 = g.sub
        n = int(np.clip((t - 11.9) / 0.9, 0, 1) * len(SUBTITLE))
        for i, ch in enumerate(SUBTITLE[:n]):
            if col0 + i < W:
                chars[row, col0 + i] = ord(ch)
                out_col[row, col0 + i] = T[4]
        if t > 11.9 and int(t * 3) % 2 == 0 and col0 + n < W:
            chars[row, col0 + n] = ord("_")
            out_col[row, col0 + n] = T[0]

    # Glitch: einzelne Zeilen verrutschen kurz, mit Farbstich
    if _glitch(t):
        seed = int(t * 25)
        rows = np.arange(H)
        hit = _hash(rows, rows * 0 + 3, seed) < 0.22
        for y in rows[hit]:
            sh = int((_hash(np.array([y]), np.array([7]), seed)[0] - 0.5) * 14)
            chars[y] = np.roll(chars[y], sh)
            out_col[y] = np.roll(out_col[y], sh, axis=0) * (np.array([0.5, 1.0, 1.2]) if sh > 0 else np.array([1.2, 0.45, 1.0]))

    # leichter Roehrenmonitor-Look
    out_col[1::2] *= 0.92
    out_col *= 1 + 0.03 * math.sin(t * 47)

    # Ausblenden ganz am Ende
    fade = (1 - _ssf(DURATION - 0.35, DURATION, t)) * (1 - float(aus))
    return chars, np.clip(out_col * fade, 0, 1)


# ------------------------------------------------------------------
# Abschied: rueckwaerts aus der Pupille heraus, dann schliesst sich das Auge
# ------------------------------------------------------------------
OUTRO_DAUER = 4.6


def outro_zustand(u):
    """Abschieds-Zeit u (0..OUTRO_DAUER) -> (Intro-Zeit t, schliessen, aus)."""
    t = 7.5 - (7.5 - 4.45) * _ssf(0.0, 2.5, u)      # Zoom rueckwaerts: aus dem All zurueck zum Auge
    if u > 2.5:                                      # kurz still halten, leichtes Pupillen-Atmen
        t = 4.45 + 0.02 * math.sin((u - 2.5) * 6)
    schliessen = _ssf(3.05, 3.75, u)                 # Lider gehen langsam zu
    aus = _ssf(3.9, OUTRO_DAUER, u)                  # dann wird es dunkel
    return t, schliessen, aus


def render_outro(u, W, H):
    t, schliessen, aus = outro_zustand(u)
    return render(t, W, H, schliessen, aus)


# ------------------------------------------------------------------
# Im Terminal abspielen
# ------------------------------------------------------------------
def _key_pressed():
    try:
        import msvcrt  # Windows
        if msvcrt.kbhit():
            msvcrt.getch()
            return True
        return False
    except ImportError:
        pass
    try:  # Linux/macOS: Terminal muss im cbreak-Modus sein (siehe play_intro)
        import select
        if select.select([sys.stdin], [], [], 0)[0]:
            os.read(sys.stdin.fileno(), 64)
            return True
    except (OSError, ValueError):
        pass
    return False


def play_intro(theme=None):
    """Spielt das Intro ab. ``theme`` = Schluessel aus THEMES (Standard: THEME)."""
    global THEME
    if theme in THEMES:
        THEME = theme
    if not sys.stdout.isatty():
        return
    alt_tty = None
    try:
        import termios
        import tty
        alt_tty = termios.tcgetattr(sys.stdin)
        tty.setcbreak(sys.stdin.fileno())
    except (ImportError, OSError, ValueError):
        alt_tty = None
    try:
        _play()
    finally:
        if alt_tty is not None:
            import termios
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, alt_tty)


def play_outro(theme=None):
    """Abschieds-Animation beim Beenden (Taste = ueberspringen)."""
    global THEME
    if theme in THEMES:
        THEME = theme
    if not sys.stdout.isatty():
        return
    alt_tty = None
    try:
        import termios
        import tty
        alt_tty = termios.tcgetattr(sys.stdin)
        tty.setcbreak(sys.stdin.fileno())
    except (ImportError, OSError, ValueError):
        alt_tty = None
    try:
        _play(render_outro, OUTRO_DAUER)
    finally:
        if alt_tty is not None:
            import termios
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, alt_tty)


def _play(bild=render, dauer=DURATION):
    os.system("")  # schaltet unter Windows die Farbcodes ein
    size = shutil.get_terminal_size((120, 40))
    W, H = size.columns, max(10, size.lines - 1)
    out = sys.stdout
    out.write("\x1b[?25l\x1b[2J")
    start = time.perf_counter()
    try:
        while True:
            t = time.perf_counter() - start
            if t > dauer or _key_pressed():
                break
            chars, col = bild(t, W, H)
            q = (col * 255).astype(int) // 6 * 6
            lines = []
            for y in range(H):
                parts, last = [], None
                for x in range(W):
                    ch = chars[y, x]
                    if ch != 32:
                        rgb = (q[y, x, 0], q[y, x, 1], q[y, x, 2])
                        if rgb != last:
                            parts.append("\x1b[38;2;%d;%d;%dm" % rgb)
                            last = rgb
                    parts.append(chr(ch))
                lines.append("".join(parts))
            out.write("\x1b[H" + "\n".join(lines))
            out.flush()
            wait = 1.0 / FPS - (time.perf_counter() - start - t)
            if wait > 0:
                time.sleep(wait)
    except KeyboardInterrupt:
        pass
    finally:
        out.write("\x1b[0m\x1b[2J\x1b[H\x1b[?25h")
        out.flush()


# ------------------------------------------------------------------
# Vorschau-Video rendern (fuer Handy usw.)
# ------------------------------------------------------------------
def render_video(path, W=140, H=40, font_size=15, ende=False):
    import subprocess
    from PIL import Image, ImageDraw, ImageFont

    font = None
    for f in ("DejaVuSansMono.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "consola.ttf"):
        try:
            font = ImageFont.truetype(f, font_size)
            break
        except OSError:
            continue
    cw = round(font.getlength("M"))
    asc, desc = font.getmetrics()
    ch_h = asc + desc
    alphabet = set(RAMP) | set(".+*-|'=~_ ") | {chr(FULL), chr(SHADE)} | set(chr(c) for c in SCRAMBLE) | set(SUBTITLE)
    alphabet = sorted(alphabet)
    lut = np.zeros(0x2600, np.int32)
    masks = np.zeros((len(alphabet), ch_h, cw), np.float32)
    for i, a in enumerate(alphabet):
        im = Image.new("L", (cw, ch_h), 0)
        d = ImageDraw.Draw(im)
        if a == chr(FULL):
            d.rectangle([0, 0, cw, ch_h], fill=255)
        elif a == chr(SHADE):
            for yy in range(0, ch_h, 2):
                for xx in range((yy // 2) % 2, cw, 2):
                    im.putpixel((xx, yy), 255)
        else:
            d.text((0, 0), a, font=font, fill=255)
        masks[i] = np.asarray(im, np.float32) / 255.0
        lut[ord(a)] = i

    out_w, out_h = W * cw, H * ch_h
    out_w += out_w % 2
    out_h += out_h % 2
    bgc = np.array([12, 9, 18], np.float32)
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{out_w}x{out_h}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    bild, dauer = (render_outro, OUTRO_DAUER) if ende else (render, DURATION)
    n = int(dauer * FPS)
    for f in range(n):
        t = f / FPS
        chars, col = bild(t, W, H)
        m = masks[lut[chars]]                     # H,W,ch,cw
        img = m[..., None] * (col[:, :, None, None, :] * 255) + (1 - m[..., None]) * bgc
        img = img.transpose(0, 2, 1, 3, 4).reshape(H * ch_h, W * cw, 3)
        frame = np.zeros((out_h, out_w, 3), np.float32) + bgc
        frame[:H * ch_h, :W * cw] = img
        p.stdin.write(np.clip(frame, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    p.wait()


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--video":
        render_video(sys.argv[2], ende="--ende" in sys.argv)
    elif "--ende" in sys.argv:
        play_outro()
    else:
        play_intro()
