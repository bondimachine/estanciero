"""Cuadros de la presentacion (64-74 y 297-306) a partir de una tira dibujada aparte.

La tira (assets/gaucho_intro_gemini.jpeg) tiene, sobre fondo crema y a escala ~0.97 de la
tira exportada, un espacio vacio y 19 figuras: 2 mates, 6 cabezas y 11 cuerpos.
Cada figura se separa del fondo, se reescala, se cuantiza a la paleta del juego (piel
tramada naranja/blanco, sombra tramada) y se pega sobre el tablero nuevo.

El EXE fija la esquina superior izquierda de cada cuadro (POS); el tamano sale del dato,
asi que cada cuadro se agranda hacia la derecha/abajo lo que haga falta y, si la figura
asoma por la izquierda o por arriba, se corre lo minimo.
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
STRIP = os.environ.get('INTRO_STRIP', os.path.join(HERE, '..', 'assets', 'gaucho_intro_gemini.jpeg'))
KS = list(range(64, 75)) + list(range(297, 311))
CW, CH, X0, Y0 = 144, 132, 152, 169          # lienzo de la tira exportada (pantalla)
POS = {64: (232, 245), 65: (224, 233), 66: (216, 213), 67: (200, 202), 68: (184, 196), 69: (168, 182),
       70: (160, 169), 71: (160, 169), 72: (160, 169), 73: (160, 174), 74: (160, 177),
       297: (168, 177), 298: (168, 177), 299: (168, 177), 300: (152, 178), 301: (152, 182),
       302: (152, 186), 303: (152, 178), 304: (152, 177), 305: (152, 176), 306: (152, 176),
       307: (168, 176), 308: (176, 177), 309: (192, 178), 310: (192, 188)}
# cuadro -> figura de la tira (None = vacio). 297 repite la 9 para empalmar con 74.
FIG = {64: None, 65: 0, 66: 1, 67: 2, 68: 3, 69: 4, 70: 5, 71: 6, 72: 7, 73: 8, 74: 9,
       **{297 + i: 9 + i for i in range(10)},
       307: None, 308: None, 309: None, 310: None}
# 307-310 (en el original, una reverencia que lo mete y lo vuelve a sacar): copias de la
# pantalla del 306, asi el gaucho se queda quieto con la boina en alto
HOLD = {307: 306, 308: 306, 309: 306, 310: 306}
# secuencia medida en DOSBox (presentacion completa): cada cuadro solo repinta su rectangulo,
# asi que la figura de un cuadro tiene que caber en el rectangulo de los que pueden seguirle
SEQ = [64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 298, 299, 300, 301, 302, 303, 304, 303, 304, 305,
       306, 305, 304, 303, 302, 301, 300, 301, 302, 303, 304, 305, 306, 307, 308, 309, 310, 309, 308,
       307, 306, 305, 304, 300, 299, 298, 74, 73, 72, 71, 70, 69, 68, 67, 66, 65, 64, 99, 64]
EXTRA_POS = {99: (216, 213)}
K8 = np.ones((3, 3), bool)


def figures(pal):
    """-> lista de (q, alpha, cx) por figura, en escala del juego; cx = centro en el lienzo."""
    src = np.array(Image.open(STRIP).convert('RGB')).astype(float)
    sh, sw = src.shape[:2]
    s = CH / sh
    bgc = np.median(np.concatenate([src[:3].reshape(-1, 3), src[-3:].reshape(-1, 3)]), 0)
    col = (np.abs(src - bgc).sum(2) > 55).any(0)
    groups, x = [], 0
    while x < sw:
        if col[x]:
            a = x
            while x < sw and col[x:x + 3].any(): x += 1
            groups.append((a, x))
        x += 1
    cs = [(a + b) / 2 for a, b in groups]
    step = (cs[-1] - cs[0]) / (len(cs) - 1)
    out = []
    for i, (a, b) in enumerate(groups):
        a0, b0 = max(0, a - 3), min(sw, b + 3)
        crop = Image.fromarray(src[:, a0:b0].clip(0, 255).astype(np.uint8))
        im = np.array(crop.resize((int(round((b0 - a0) * s)), CH), Image.LANCZOS)).astype(float)
        q, al = quant(im, bgc, pal)
        slot = cs[0] + i * step                       # centro "ideal" de la celda i
        left = CW / 2 + (a0 - slot) * s               # borde izq. de la figura en el lienzo
        out.append((q, al, left))
    return retouch(out)


def _shift(m, dy, dx):
    return np.roll(np.roll(m, dy, 0), dx, 1)


def retouch(figs):
    """Arreglos sobre el dibujo: la boina nunca desaparece (15 y 17 son la pose de 13 sin
    boina) y el blanco entre la boina levantada y la cabeza (14, 16, 18) es fondo."""
    figs = [list(f) for f in figs]
    q13, a13, _ = figs[13]
    P = a13 & (q13 == 5)
    lab, n = ndimage.label(P, K8)
    hat = lab == (np.argmax(ndimage.sum(P, lab, range(1, n + 1))) + 1)
    hat = ndimage.binary_dilation(hat, K8, iterations=2) & a13 & np.isin(q13, (0, 5, 13))
    hat |= ndimage.binary_fill_holes(hat) & a13 & (q13 == 5)
    hat &= np.arange(q13.shape[0])[:, None] < 45                 # solo la cabeza
    skin13 = a13 & (q13 == 3)
    for i in (15, 17):
        q, a, left = figs[i]
        h = min(q.shape[0], q13.shape[0]); w = min(q.shape[1], q13.shape[1])
        sk = np.zeros_like(a); sk[:h, :w] = (a & (q == 3))[:h, :w]
        S13 = np.zeros_like(a); S13[:h, :w] = skin13[:h, :w]
        best = max(((dy, dx) for dy in range(-8, 9) for dx in range(-12, 13)),
                   key=lambda d: (_shift(S13, *d) & sk).sum())
        H = np.zeros_like(a); H[:h, :w] = hat[:h, :w]; Q = np.zeros_like(q); Q[:h, :w] = q13[:h, :w]
        H = _shift(H, *best); Q = _shift(Q, *best)
        q = q.copy(); a = a.copy(); q[H] = Q[H]; a |= H
        figs[i] = [q, a, left]
    # mano que saluda (izquierda): el blanco del guante se confunde con el fondo en el JPEG;
    # se rellena el interior de su contorno cerrado
    for i in (8, 9, 10, 11, 12, 13, 15, 17):
        q, a, left = figs[i]
        q = q.copy(); a = a.copy()
        h, w = a.shape
        zone = np.zeros_like(a); zone[:h * 2 // 3, :w * 22 // 100] = True
        if i == 8: zone[:] = False; zone[h // 2:h * 3 // 4, :w * 3 // 10] = True
        c = ndimage.binary_fill_holes(ndimage.binary_closing(a & zone, K8, iterations=2)) & zone
        # mano abierta por abajo: rellenar fila por fila la parte de arriba (17 filas)
        z = a & zone
        if i != 8 and z.any():
            ys = np.nonzero(z.any(1))[0]
            for y in range(ys[0], min(ys[0] + 17, a.shape[0])):
                xs = np.nonzero(z[y])[0]
                if len(xs) >= 2: c[y, xs[0]:xs[-1] + 1] = True
        new = c & ~a
        q[new] = 15; a |= new
        figs[i] = [q, a, left]
    return [tuple(f) for f in figs]


def mode3(q, m):
    """Limpia pixeles sueltos (ruido de JPEG): si un color aparece <=2 veces en su 3x3
    y otro >=6, toma el mayoritario."""
    h, w = q.shape
    P = np.pad(q, 1, mode='edge')
    cnt = np.zeros((16, h, w), np.uint8)
    for dy in range(3):
        for dx in range(3):
            v = P[dy:dy + h, dx:dx + w]
            for c in np.unique(v): cnt[c] += (v == c)
    own = np.take_along_axis(cnt, q[None].astype(int), 0)[0]
    best = cnt.argmax(0); bc = cnt.max(0)
    fix = m & (own <= 2) & (bc >= 6)
    return np.where(fix, best, q).astype(np.uint8)


def quant(im, bgc, pal):
    d = np.abs(im - bgc).sum(2)
    # el crema del fondo es verdoso; el blanco del dibujo (guantes, camisa) es neutro
    tint0 = im[..., 1] - (im[..., 0] + im[..., 2]) / 2
    fg = (d > 55) | (tint0 < 8)
    fg = ndimage.binary_opening(fg, K8) | (fg & ndimage.binary_dilation(ndimage.binary_opening(fg, K8), K8))
    filled = ndimage.binary_fill_holes(fg)
    # huecos cerrados con color de fondo (p.ej. entre la boina levantada y la cabeza): fondo
    hl, hn = ndimage.label(filled & ~fg)
    keep = np.zeros(hn + 1, bool)
    if hn:
        idx = range(1, hn + 1)
        bgl = (np.array(ndimage.mean(d, hl, idx)) < 60) & (np.array(ndimage.mean(tint0, hl, idx)) > 12)
        keep[1:] = ~bgl
    fg = fg | (keep[hl] & (hl > 0))
    # guantes: contorno negro abierto; cerrarlo y recuperar el blanco de adentro
    closed = ndimage.binary_fill_holes(ndimage.binary_closing(fg, K8, iterations=2))
    fg = fg | (closed & ~fg & (tint0 < 18))
    lab, n = ndimage.label(fg, K8)
    if n:
        sz = ndimage.sum(fg, lab, range(1, n + 1))
        fg = np.isin(lab, [i + 1 for i, a in enumerate(sz) if a >= 12])
    P = np.array(pal, float).reshape(16, 3)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    mx, mn = im.max(2), im.min(2)
    skin = (r > 170) & (r - b > 45) & (g > 110) & (g < r - 15) & (b > 60)   # piel
    gray = (mx - mn < 28) & (mx > 120) & (mx < 215)                          # sombra
    cand = [0, 1, 3, 5, 8, 9, 11, 13, 15]
    dist = ((im[..., None, :] - P[cand]) ** 2).sum(-1)
    q = np.array(cand, np.uint8)[dist.argmin(-1)]
    purple = ((r + b) / 2 > 45) & (g < 0.6 * np.minimum(r, b)) & (b > 50) & (mx < 170)
    q[purple & (q == 0)] = 5
    SKIN, SHADOW = 14, 12            # marcas temporales (no estan en cand)
    q[skin] = SKIN
    q[gray & fg] = SHADOW
    q = mode3(q, fg)
    # halo claro del antialias contra el fondo (tiene el tinte verdoso del crema): afuera
    tint = g - (r + b) / 2
    L = np.isin(q, (15, 8, SHADOW, SKIN, 11))
    for _ in range(2):
        edge = fg & ndimage.binary_dilation(~fg, np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool))
        Lf = (L & fg).astype(int); Pd = np.pad(Lf, 1)
        nb = sum(Pd[1 + dy:1 + dy + Lf.shape[0], 1 + dx:1 + dx + Lf.shape[1]]
                 for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
        fg = fg & ~(edge & L & ((tint > 4) | (nb <= 2)))
    yy, xx = np.indices(q.shape)
    # piel: 2x2 naranja + 3 blancos ~ (255,232,191)
    pat = np.array([[3, 15], [15, 15]], np.uint8)[yy % 2, xx % 2]
    sk = q == SKIN; q[sk] = pat[sk]
    # sombra: gris tramado sobre el tablero
    sh = q == SHADOW; q[sh] = 8
    fg &= ~(sh & ((yy + xx) % 2 == 1))
    return q, fg


def frames(pal, NB):
    """-> {k: (G, (dx, dy))}: G en indices de paleta sobre el tablero NB (480x640).
    Todos los cuadros llegan al mismo borde inferior derecho: el juego solo repinta el
    rectangulo del cuadro nuevo, asi que cada uno tiene que tapar lo que dejo el anterior."""
    figs = figures(pal)
    place = {}
    for k in KS:
        x, y = POS[k]; f = FIG[k]
        if f is None: place[k] = None; continue
        q, a, left = figs[f]
        ys, xs = np.nonzero(a)
        fx = int(round(X0 + left))
        nxt = {b for a_, b in zip(SEQ, SEQ[1:]) if a_ == k and b not in HOLD} | {k}
        mx = max({**POS, **EXTRA_POS}[j][0] for j in nxt); my = max({**POS, **EXTRA_POS}[j][1] for j in nxt)
        dx = max(0, mx - (fx + xs.min())); dy = max(0, my - (Y0 + ys.min()))
        place[k] = (q, a, fx + dx, Y0 + dy, (dx, dy))
    X1 = max(p[2] + p[1].shape[1] for p in place.values() if p)
    Y1 = max(p[3] + p[1].shape[0] for p in place.values() if p)
    X1 = X0 + -(-(X1 - X0) // 8) * 8
    out = {}
    for k in KS:
        x, y = POS[k]
        W, h = X1 - x, Y1 - y
        G = NB[y:y + h, x:x + W].copy()
        if k in HOLD: continue
        if place[k] is None: out[k] = (G, (0, 0)); continue
        q, a, fx, fy, sh = place[k]
        ox, oy = fx - x, fy - y
        hh, ww = a.shape
        sy0, sx0 = max(0, -oy), max(0, -ox)
        sy1, sx1 = min(hh, h - oy), min(ww, W - ox)
        reg = G[oy + sy0:oy + sy1, ox + sx0:ox + sx1]
        m = a[sy0:sy1, sx0:sx1]
        reg[m] = q[sy0:sy1, sx0:sx1][m]
        out[k] = (G.astype(np.uint8), sh)
    for k, src in HOLD.items():
        S = NB.copy(); G0 = out[src][0]; sx, sy = POS[src]
        S[sy:sy + G0.shape[0], sx:sx + G0.shape[1]] = G0
        x, y = POS[k]
        out[k] = (S[y:Y1, x:X1].copy(), (0, 0))
    return out


if __name__ == '__main__':
    import sys
    sys.path.insert(0, HERE)
    import fpf, scr
    from paths import monopoly_dir
    SRC = monopoly_dir()
    pal = scr.pal(fpf.extract(os.path.join(SRC, 'MPFP.FPF'))[1])
    NB = np.array(Image.open(os.path.join(HERE, '..', 'tablero_estanciero.png')))
    fr = frames(pal, NB)
    PW, PH = 176, 150
    S = np.zeros((PH, PW * len(KS)), np.uint8)
    for n, k in enumerate(KS):
        G, sh = fr[k]
        S[:, n * PW:(n + 1) * PW] = NB[Y0:Y0 + PH, X0:X0 + PW]
        x, y = POS[k]; h, W = G.shape
        S[y - Y0:y - Y0 + h, n * PW + x - X0:n * PW + x - X0 + W] = G
        print(k, 'pos', (x, y), 'tam', (W, h), 'corrido', sh)
    im = Image.fromarray(S, 'P'); im.putpalette(pal)
    im.save(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'intro_preview.png'))
