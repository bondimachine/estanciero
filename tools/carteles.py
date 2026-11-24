"""Carteles "FOR SALE" del cuadro de compra (MPFP 0, 4 variantes segun el precio) -> "SE VENDE"
(el inclinado, el mas chico, se redibuja menos inclinado).

Los sprites se modifican en el lugar, con el mismo tamano de registro (la forma puede cambiar
si entra en la misma caja). Las letras viejas se tapan con el fondo de alrededor y se escriben
las nuevas en el color de las originales.
"""
import struct
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import spr
from gaucho import inpaint

HDR = spr.HDR
# fuente de pixeles 4x6 (para los carteles chicos)
F46 = {
    'S': [".###", "#...", ".##.", "...#", "...#", "###."],
    'E': ["####", "#...", "###.", "#...", "#...", "####"],
    'V': ["#..#", "#..#", "#..#", "#..#", ".##.", ".##."],
    'N': ["#..#", "##.#", "#.##", "#..#", "#..#", "#..#"],
    'D': ["###.", "#..#", "#..#", "#..#", "#..#", "###."],
}
# 3x5 (para el cartel inclinado, el mas chico)
F35 = {
    'E': ["###", "#..", "##.", "#..", "###"], 'V': ["#.#", "#.#", "#.#", "#.#", ".#."],
    'N': ["#.#", "###", "###", "#.#", "#.#"], 'T': ["###", ".#.", ".#.", ".#.", ".#."],
    'A': [".#.", "#.#", "###", "#.#", "#.#"], 'S': [".##", "#..", ".#.", "..#", "##."],
    'D': ["##.", "#.#", "#.#", "#.#", "##."],
}
# 3x4 (para el cartel de madera, que tiene muy poco lugar)
F34 = {
    'S': [".##", "#..", "..#", "##."],
    'E': ["###", "##.", "#..", "###"],
    'V': ["#.#", "#.#", "#.#", ".#."],
    'N': ["#.#", "###", "###", "#.#"],
    'D': ["##.", "#.#", "#.#", "##."],
}


def text_mask(txt, font, gap=1):
    rows = len(next(iter(font.values()))); w = len(next(iter(font.values()))[0])
    M = np.zeros((rows, len(txt) * (w + gap) - gap), bool)
    for i, c in enumerate(txt):
        M[:, i * (w + gap):i * (w + gap) + w] = np.array([[ch == '#' for ch in r] for r in font[c]])
    return M


def ttf_mask(txt, size, font='/System/Library/Fonts/Supplemental/SnellRoundhand.ttc', index=2):
    f = ImageFont.truetype(font, size, index=index)
    bb = f.getbbox(txt)
    im = Image.new('1', (bb[2] - bb[0] + 2, bb[3] - bb[1] + 2), 0)
    d = ImageDraw.Draw(im); d.fontmode = '1'; d.text((1 - bb[0], 1 - bb[1]), txt, font=f, fill=1)
    return np.array(im, bool)


def put(Q, A, M, x, y, color):
    h, w = M.shape
    sub = Q[y:y + h, x:x + w]; m = M[:sub.shape[0], :sub.shape[1]] & A[y:y + h, x:x + w]
    sub[m] = color


# offset en BDAT -> (zona de texto x0,y0,x1,y1 ; colores de letra a borrar)
SIGNS = {
    28577: ((20, 35, 46, 51), (0,)),            # madera
    31240: ((16, 33, 43, 49), (0,)),            # metal
    34008: ((9, 12, 56, 52), (0, 1, 2, 9, 10)), # el grande (letra gotica)
    25494: ((14, 40, 44, 64), (0,)),            # el inclinado
}


def _decode(rec):
    f = struct.unpack_from('<9H', rec, 0)
    w, h, xoff, bpr, y0, nr = f[1], f[2], f[5], f[6], f[7], f[8]
    g = np.frombuffer(rec[HDR:HDR + nr * bpr * 5], np.uint8).reshape(nr, bpr, 5)
    bits = np.unpackbits(g, axis=2).reshape(nr, bpr, 5, 8).transpose(0, 1, 3, 2).reshape(nr, bpr * 8, 5)
    Q = np.zeros((h, w), np.uint8); A = np.zeros((h, w), bool)
    x1 = min(w, xoff + bpr * 8)
    Q[y0:y0 + nr, xoff:x1] = (bits[..., 0] | bits[..., 1] << 1 | bits[..., 2] << 2 | bits[..., 3] << 3)[:, :x1 - xoff]
    A[y0:y0 + nr, xoff:x1] = bits[..., 4].astype(bool)[:, :x1 - xoff]
    return Q, A, (w, h, xoff, bpr, y0, nr)


def _encode_into(rec, Q, geo, A=None):
    """Reescribe los 4 planos (y la mascara si se pasa A; tiene que caber en la misma caja)."""
    w, h, xoff, bpr, y0, nr = geo
    rec = bytearray(rec)
    g = np.frombuffer(bytes(rec[HDR:HDR + nr * bpr * 5]), np.uint8).reshape(nr, bpr, 5).copy()
    q = np.zeros((nr, bpr * 8), np.uint8)
    x1 = min(w, xoff + bpr * 8)
    q[:, :x1 - xoff] = Q[y0:y0 + nr, xoff:x1]
    for p in range(4):
        b = ((q >> p) & 1).astype(np.uint8).reshape(nr, bpr, 8)
        g[:, :, p] = np.packbits(b, axis=2).reshape(nr, bpr)
    if A is not None:
        assert not A[:y0].any() and not A[y0 + nr:].any() and not A[:, x1:].any(), 'se sale de la caja'
        a = np.zeros((nr, bpr * 8), np.uint8); a[:, :x1 - xoff] = A[y0:y0 + nr, xoff:x1]
        g[:, :, 4] = np.packbits(a.reshape(nr, bpr, 8), axis=2).reshape(nr, bpr)
    rec[HDR:HDR + nr * bpr * 5] = g.tobytes()
    return bytes(rec)


def relabel(Q, A, off):
    (x0, y0, x1, y1), ink = SIGNS[off]
    zone = np.zeros_like(A); zone[y0:y1, x0:x1] = True
    letters = zone & A & np.isin(Q, ink)
    if off == 28577:
        # tres tablas blancas con vetas grises en las filas 41 y 47
        Q[letters] = 15
        for yv in (41, 47):
            row = A[yv, x0:x1] & (Q[yv, x0:x1] == 15); Q[yv, x0:x1][row] = 7
        put(Q, A, text_mask('SE', F46), 29, 35, 0)
        put(Q, A, text_mask('VENDE', F46), 21, 44, 0)
    elif off == 31240:
        Q[:] = inpaint(Q, letters)
        put(Q, A, text_mask('SE', F46), 26, 34, 0)
        put(Q, A, text_mask('VENDE', F46), 17, 42, 0)
    elif off == 34008:
        Q[:] = inpaint(Q, letters)
        se, ve = ttf_mask('Se', 20), ttf_mask('Vende', 15)
        cx = (x0 + x1) // 2
        put(Q, A, se, cx - se.shape[1] // 2, 14, 0)
        put(Q, A, ve, cx - ve.shape[1] // 2, 33, 0)
    elif off == 25494:
        # cartel inclinado (campos baratos): es muy chico para el texto, asi que se redibuja la
        # tabla menos inclinada (15 grados) y mas grande, con SE / VENDE en letras derechas
        # ubicadas siguiendo el giro (rotadas pixel a pixel no se leen). El palo y el pasto quedan.
        from scipy import ndimage
        K = np.ones((3, 3), bool)
        old = ndimage.binary_fill_holes(ndimage.binary_closing(A & np.isin(Q, (0, 1, 3, 11)), K, iterations=2))
        old[61:] = False
        A[old] = False
        cx, cy, BW, BH, t = 28.0, 51.0, 28, 20, np.radians(15)
        ca, sa = np.cos(t), np.sin(t)
        yy, xx = np.indices(A.shape)
        u = (xx - cx) * ca - (yy - cy) * sa; v = (xx - cx) * sa + (yy - cy) * ca
        inb = (abs(u) <= BW / 2) & (abs(v) <= BH / 2)
        X4 = np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]], bool)
        r1 = inb & ndimage.binary_dilation(~inb, X4)          # contorno de un pixel, bordo
        inner = inb & ~r1
        Q[inb] = np.where((yy + xx) % 2 == 0, 11, 3)[inb]; Q[r1] = 1; A[inb] = True
        rest = np.zeros_like(A); rest[60:68, :28] = True                  # esquina del cartel viejo
        A[rest & ~inb & np.isin(Q, (0, 1, 3, 11))] = False
        for txt, vl in (('SE', -3.5), ('VENDE', 3.5)):
            n = len(txt)
            for i, c in enumerate(txt):
                g = np.array([[ch == '#' for ch in r] for r in F35[c]])
                uc = (i - (n - 1) / 2) * 4
                X = cx + uc * ca + vl * sa; Y = cy - uc * sa + vl * ca
                x0, y0 = int(round(X - 1.5)), int(round(Y - 2.5))
                sub = Q[y0:y0 + 5, x0:x0 + 3]
                m = g[:sub.shape[0], :sub.shape[1]] & inner[y0:y0 + 5, x0:x0 + 3]; sub[m] = 0
    return Q


def patch(bdat):
    """bdat (bytearray de MPFP 0 'BDAT') -> se modifican los 4 carteles en el lugar."""
    for off in SIGNS:
        f = struct.unpack_from('<9H', bdat, off)
        n = HDR + f[8] * f[6] * 5
        rec = bytes(bdat[off:off + n])
        Q, A, geo = _decode(rec)
        A0 = A.copy()
        Q = relabel(Q, A, off)
        bdat[off:off + n] = _encode_into(rec, Q, geo, A if (A != A0).any() else None)
    return bdat


def patch_entry(ent):
    """Entrada 0 de MPFP (chunks HEAD/BATT/BINF/BDAT) -> la misma con los carteles cambiados."""
    out = b''
    for tag, data in spr.chunks(ent):
        if tag == 'BDAT': data = bytes(patch(bytearray(data)))
        out += tag.encode() + struct.pack('<I', len(data)) + data
    assert len(out) == len(ent)
    return out
