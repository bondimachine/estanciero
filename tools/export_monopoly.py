"""Exporta los cuadros del senor Monopoly del MPANIMFP.FPF original como PNG con fondo transparente."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image
from scipy import ndimage
import fpf, anim, scr, fix_anim

from paths import monopoly_dir
SRC = monopoly_dir()
OUT = sys.argv[1] if len(sys.argv) > 1 else 'sprites_monopoly'
ents = fpf.extract(os.path.join(SRC, 'MPANIMFP.FPF'))
board = fpf.extract(os.path.join(SRC, 'MPFP.FPF'))[1]
pal = np.array(scr.pal(board), np.uint8).reshape(16, 3)
B = np.frombuffer(bytes(scr.decode(board, 'planar')), np.uint8).reshape(480, 640)

def frame(k):
    wb, h, data, _ = anim.decode(ents[k]); W, px = anim.to_pixels(wb, h, data, 'planar')
    return np.frombuffer(bytes(px), np.uint8).reshape(h, W)

LOGO = list(range(64, 75)) + list(range(97, 123)) + list(range(131, 143)) + list(range(297, 311))
SCENE = list(range(0, 8)) + list(range(9, 27)) + list(range(54, 64)) + list(range(75, 86)) + \
        list(range(88, 97)) + list(range(151, 156)) + list(range(156, 297))
# posiciones sobre el tablero (como en build.py)
EXTRA = {108: (160, 199), 109: (168, 195), 110: (168, 195), 111: (168, 213), 112: (168, 213),
         113: (168, 235), 115: (176, 194), 100: (200, 202)}
HOLEPOS = {66: (216, 213), 99: (216, 213), 140: (216, 213), 65: (224, 233), 98: (224, 233),
           141: (224, 233), 64: (232, 245), 97: (232, 245), 142: (228, 245)}

def fill_small_holes(fg, maxarea=300):
    holes = ndimage.binary_fill_holes(fg) & ~fg
    lab, n = ndimage.label(holes)
    if n:
        sizes = ndimage.sum(holes, lab, range(1, n + 1))
        small = np.isin(lab, [i + 1 for i, a in enumerate(sizes) if a <= maxarea])
        fg = fg | small
    return fg

def fill_holes_by_border(fg, F, bad=(2, 10), r=3, maxarea=1500):
    """Rellena huecos (cerrando el contorno con radio r) salvo los rodeados de colores 'bad'."""
    st = np.ones((2 * r + 1, 2 * r + 1), bool)
    closed = ndimage.binary_closing(np.pad(fg, 2 * r), st)[2 * r:-2 * r, 2 * r:-2 * r]
    holes = ndimage.binary_fill_holes(closed) & ~fg
    lab, n = ndimage.label(holes)
    out = fg.copy()
    for i in range(1, n + 1):
        h = lab == i
        if h.sum() > maxarea: continue
        ring = ndimage.binary_dilation(h, iterations=2) & ~h & fg
        if ring.sum() and np.isin(F[ring], bad).mean() < 0.2: out |= h
    return out

KEEPRED = set()   # el rojo siempre es logo (tambien la tapa de la O)

def logo_alpha(F, x, y, keepred=False):
    ob = B[y:y + F.shape[0], x:x + F.shape[1]]
    fg = F != ob
    fg = ndimage.binary_opening(fg, np.ones((2, 2), bool)) | (fg & ndimage.binary_dilation(
        ndimage.binary_opening(fg, np.ones((2, 2), bool))))
    fg = fill_small_holes(fg)
    # el personaje no tiene rojo ni bordo: es logo o sombra sobre el logo
    if not keepred:
        fg &= ~np.isin(F, (9, 1))
    # sombra tramada: gris suelto
    g = np.isin(F, (7, 8)) & fg
    P = np.pad(g, 1)
    nb = P[:-2, 1:-1].astype(int) + P[2:, 1:-1] + P[1:-1, :-2] + P[1:-1, 2:]
    fg &= ~(g & (nb <= 1))
    # pedacitos sueltos que quedaron del logo
    lab, n = ndimage.label(fg, np.ones((3, 3), bool))
    if n:
        sizes = ndimage.sum(fg, lab, range(1, n + 1))
        fg = np.isin(lab, [i + 1 for i, a in enumerate(sizes) if a >= (4 if keepred else 25)])
    return fg

def scene_alpha(F):
    h, W = F.shape
    border = np.zeros_like(F, bool); border[0] = border[-1] = border[:, 0] = border[:, -1] = True
    frame_line = np.zeros_like(border)
    if len(np.unique(F[border])) == 1 and h > 4 and W > 4:     # marco de 1 pixel
        frame_line = border
        border = np.zeros_like(F, bool); border[1] = border[-2] = border[:, 1] = border[:, -2] = True
        border &= ~frame_line
    cnt = np.bincount(F[border], minlength=16)
    c1 = cnt.argmax()
    m = (F == c1) | frame_line
    # puntos sueltos de tramado: rodeados por los 4 lados del color de fondo
    P = np.pad(m, 1, constant_values=True)
    iso = P[:-2, 1:-1] & P[2:, 1:-1] & P[1:-1, :-2] & P[1:-1, 2:]
    m = m | iso
    lab, n = ndimage.label(m)               # conectividad 4
    edge = set(lab[border | frame_line].tolist()) - {0}
    fg = ~np.isin(lab, list(edge))
    fg = fill_small_holes(fg, 40)
    if c1 == 15:   # fondo blanco: la cara blanca puede tocar el fondo
        fg = fill_holes_by_border(fg, F)
    return fg

def place(C, P):
    """Mejor posicion del parche P sobre el lienzo C (maxima coincidencia de pixeles)."""
    H, W = C.shape; h, w = P.shape
    if h > H or w > W: return None
    best = (-1, 0, 0)
    win = np.lib.stride_tricks.sliding_window_view(C, (h, w))
    for y in range(H - h + 1):
        sc = (win[y] == P[None]).mean(axis=(1, 2)); x = int(sc.argmax())
        if sc[x] > best[0]: best = (float(sc[x]), x, y)
    return best

import cards
CARD_ENDS = sorted(cards.CARDS)
SEQS = [('rematador', range(0, 9)), ('saludo_galera', range(9, 27)), ('patrullero', range(54, 64)),
        ('intro_salto', range(64, 75)), ('carcel', range(75, 85)), ('semaforo', range(85, 97)),
        ('tirada', range(97, 143)), ('lluvia_billetes', range(143, 156))]
prev = 156
for n, k in enumerate(CARD_ENDS):
    SEQS.append(('tarjeta_%02d_%s' % (n + 1, 'destino' if cards.CARDS[k][0] == 'D' else 'suerte'), range(prev, k + 1)))
    prev = k + 1
SEQS.append(('intro_final', range(297, 311)))
DICE = {123: (280, 249), 124: (288, 249), 125: (296, 249), 126: (304, 249), 127: (312, 249),
        128: (320, 251), 129: (324, 250), 130: (328, 250)}
ONBOARD = set(range(64, 75)) | set(range(97, 143)) | set(range(297, 311))

def main():
    import shutil
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    found = fix_anim.find_frames(ents, scr.decode(board, 'planar'))
    pos = {k: (v[0][1], v[0][2]) for k, v in found.items()}
    pos.update(EXTRA); pos.update(HOLEPOS); pos.update(DICE)
    total = 0
    for name, ks in SEQS:
        imgs = {}; canvas = None
        for k in ks:
            F = frame(k)
            if k in ONBOARD:
                if k not in pos: raise SystemExit('sin posicion %d' % k)
                fg = scene_alpha(F) if k in DICE else logo_alpha(F, *pos[k], keepred=k in KEEPRED)
                xy = pos[k]
            else:
                if canvas is None or F.shape == canvas.shape or F.shape[0] > canvas.shape[0] or F.shape[1] > canvas.shape[1]:
                    canvas = F.copy()
                else:
                    sc, x, y = place(canvas, F)
                    canvas[y:y + F.shape[0], x:x + F.shape[1]] = F
                F = canvas.copy(); fg = scene_alpha(F); xy = (0, 0)
            rgba = np.dstack([pal[F], np.where(fg, 255, 0).astype(np.uint8)])
            imgs[k] = (Image.fromarray(rgba, 'RGBA'), xy)
        x0 = min(xy[0] for _, xy in imgs.values()); y0 = min(xy[1] for _, xy in imgs.values())
        x1 = max(xy[0] + im.width for im, xy in imgs.values()); y1 = max(xy[1] + im.height for im, xy in imgs.values())
        W, H = x1 - x0, y1 - y0
        d = os.path.join(OUT, name); os.makedirs(d)
        strip = Image.new('RGBA', (W * len(imgs), H), (0, 0, 0, 0))
        for i, (k, (im, xy)) in enumerate(sorted(imgs.items())):
            c = Image.new('RGBA', (W, H), (0, 0, 0, 0)); c.paste(im, (xy[0] - x0, xy[1] - y0))
            c.save(os.path.join(d, '%03d.png' % k)); strip.paste(c, (i * W, 0))
        strip.save(os.path.join(OUT, name + '_tira.png'))
        total += len(imgs)
        print('%-28s %3d cuadros  %dx%d' % (name, len(imgs), W, H))
    # tira unica de la presentacion (solo lo que pasa con la musica: salida de la O y baile;
    # medido en DOSBox con el juego original. 307-310 y 97-142 son de la tirada de dados)
    ks = list(range(64, 75)) + list(range(297, 307))
    ims = []
    for k in ks:
        F = frame(k)
        fg = scene_alpha(F) if k in DICE else logo_alpha(F, *pos[k])
        ims.append((Image.fromarray(np.dstack([pal[F], np.where(fg, 255, 0).astype(np.uint8)]), 'RGBA'), pos[k]))
    x0 = min(p[0] for _, p in ims); y0 = min(p[1] for _, p in ims)
    W = max(p[0] + i.width for i, p in ims) - x0; H = max(p[1] + i.height for i, p in ims) - y0
    strip = Image.new('RGBA', (W * len(ims), H), (0, 0, 0, 0))
    for n, (im, p) in enumerate(ims): strip.paste(im, (n * W + p[0] - x0, p[1] - y0))
    strip.save(os.path.join(OUT, 'presentacion_tira.png'))
    print(total, 'cuadros; presentacion', len(ims), 'cuadros de', W, 'x', H)

if __name__ == '__main__':
    main()
