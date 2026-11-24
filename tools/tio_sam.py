"""Tio Sam (cuadros 143-150: impuesto) con los colores de Argentina: franjas celestes
(tramado azul/celeste) y blancas, y en la banda de la galera dice ARCA en vez de estrellas
(girado segun la inclinacion de la galera)."""
import numpy as np
from scipy import ndimage

FRAMES = range(143, 151)
TEXT = 'ARCA'
K8 = np.ones((3, 3), bool)


FONT = {   # 4x7
    'A': [".##.", "#..#", "#..#", "####", "#..#", "#..#", "#..#"],
    'R': ["###.", "#..#", "#..#", "###.", "#.#.", "#..#", "#..#"],
    'C': [".###", "#...", "#...", "#...", "#...", "#...", ".###"],
}


def _text_mask():
    rows = ['.'.join(FONT[c][r] for c in TEXT) for r in range(7)]
    return np.array([[ch == '#' for ch in row] for row in rows])


def _stamp(G, band, color):
    """Escribe TEXT sobre la banda, girado segun su eje largo (horizontal si casi lo es)."""
    ys, xs = np.nonzero(band)
    cov = np.cov(np.vstack([xs, ys]))
    w, v = np.linalg.eigh(cov)
    ax = v[:, np.argmax(w)]
    if ax[0] < 0: ax = -ax                      # que se lea de izquierda a derecha
    ang = np.degrees(np.arctan2(ax[1], ax[0]))
    # letras derechas (nitidas), escalonadas segun la inclinacion de la banda
    step = 5                                    # ancho de letra + espacio
    t = np.tan(np.radians(ang)) if abs(ang) >= 8 else 0.0
    n = len(TEXT)
    offs = [int(round((i - (n - 1) / 2) * step * t)) for i in range(n)]
    tw = n * step - 1; th = 7 + max(offs) - min(offs)
    M = np.zeros((th, tw), bool)
    for i, c in enumerate(TEXT):
        g = np.array([[ch == '#' for ch in row] for row in FONT[c]])
        y = offs[i] - min(offs)
        M[y:y + 7, i * step:i * step + 4] |= g
    # centro: el de la caja de la banda (rotada: el centro de lo que se ve)
    cy, cx = (ys.min() + ys.max()) / 2, (xs.min() + xs.max()) / 2
    if abs(ang) >= 8: cy, cx = ys.mean(), xs.mean()
    else:
        col = np.nonzero(band[:, int(round(cx))])[0]
        if len(col): cy = (col.min() + col.max()) / 2
    y0, x0 = int(round(cy - th / 2)), int(round(cx - tw / 2))
    H, W = G.shape
    for (ty, tx) in zip(*np.nonzero(M)):
        y, x = y0 + ty, x0 + tx
        if 0 <= y < H and 0 <= x < W and band[y, x]: G[y, x] = color


def recolor(F):
    G = F.copy()
    yy, xx = np.indices(F.shape); chk = (yy + xx) % 2 == 0
    inner = np.zeros(F.shape, bool); inner[1:-1, 1:-1] = True      # el borde del cuadro queda
    red = (F == 9) & inner; dk = (F == 1) & inner
    G[red] = np.where(chk, 12, 14)[red]          # celeste (tramado)
    G[dk] = 12                                   # sombra
    # banda de la galera: contorno azul marino, relleno azul y estrellas blancas -> azul con ARCA
    navy = (F == 4) & inner
    region = ndimage.binary_fill_holes(ndimage.binary_closing(navy, K8, iterations=2)) & inner
    P = np.pad(navy, 1)
    nb = sum(P[1 + dy:1 + dy + F.shape[0], 1 + dx:1 + dx + F.shape[1]].astype(int)
             for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)
    edge_stars = (F == 15) & (nb >= 3) & ndimage.binary_dilation(region, K8, iterations=2)
    lab, n = ndimage.label(region | edge_stars, K8)
    for i in range(1, n + 1):
        band = lab == i
        st_lab, st_n = ndimage.label((F == 15) & band)
        if st_n < 2 or band.sum() < 60: continue          # solo la banda con estrellas
        # banda lisa: todo azul y el contorno exterior azul marino (no queda rastro de estrellas)
        # banda llena: se cierran las muescas de las estrellas y se pinta toda de azul,
        # con un contorno azul marino por fuera
        band = ndimage.binary_fill_holes(ndimage.binary_closing(band, K8, iterations=4)) & inner
        band &= (F != 0) | ndimage.binary_erosion(band, K8, iterations=2)   # no comer el contorno negro
        G[band] = 12
        G[band & ~ndimage.binary_erosion(band, K8)] = 4
        _stamp(G, ndimage.binary_dilation(band, K8), 15)
    return G
