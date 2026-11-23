"""Centro del tablero al estilo Estanciero: hexagono rojo sobre azul, mazos
Suerte (naranja, ¡) y Destino (verde, ¿) y el logo 'Estanciero' en cursiva."""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

BG, BLACK, DKRED, GREEN, ORANGE, BLUE, DKBLUE, RED, WHITE = 6, 0, 1, 2, 3, 12, 4, 9, 15
X0, X1 = 65, 414           # interior del tablero
def _hex():
    """Hexagono regular de lados planos arriba y abajo, tan ancho como el centro."""
    R = (X1 - X0 + 1) / 2; cx = cy = 240
    return [(cx + R * math.cos(math.radians(a)), cy - R * math.sin(math.radians(a)))
            for a in (180, 120, 60, 0, -60, -120)]
HEX = _hex()
PILES = [((80, 80, 191, 189), ORANGE, '¡', (222, 120)), ((288, 288, 375, 371), GREEN, '¿', (258, 360))]
SNELL = '/System/Library/Fonts/Supplemental/SnellRoundhand.ttc'
IMPACT = '/System/Library/Fonts/Supplemental/Impact.ttf'

def _mask(size, draw):
    m = Image.new('L', size, 0); draw(ImageDraw.Draw(m)); return np.array(m) > 127

PILE_RECTS = [(104, 106, 191, 189), (288, 288, 375, 371)]   # MPFP 19/20 y 21/22 (88x84)
PILE_GEO = [((153.0, 148.0), 68, 44), ((327.0, 330.0), 68, 44)]
U = np.array([0.5, -math.sqrt(3) / 2])      # lado largo, paralelo a los lados del hexagono
V = np.array([math.sqrt(3) / 2, 0.5])

def pile_corners(c, L, S, inset=0.0):
    c = np.array(c); a = (L / 2 - inset) * U; b = (S / 2 - inset) * V
    return [tuple(c - a - b), tuple(c + a - b), tuple(c + a + b), tuple(c - a + b)]

def dotted(a, c, L, S):
    P = pile_corners(c, L, S)
    for k in range(4):
        p, q = np.array(P[k]), np.array(P[(k + 1) % 4]); n = int(np.linalg.norm(q - p))
        for t in range(0, n + 1, 2):
            x, y = np.round(p + (q - p) * t / n).astype(int); a[y, x] = BLACK
    for x, y in P:
        x, y = int(round(x)), int(round(y)); a[y - 1:y + 1, x - 1:x + 1] = 7

def apply(img):
    a = np.array(img)
    W = X1 - X0 + 1
    sub = a[X0:X1 + 1, X0:X1 + 1]
    rng = np.random.default_rng(7)
    noise = rng.random((W // 6 + 2, W // 6 + 2))
    tex = np.array(Image.fromarray((noise * 255).astype(np.uint8)).resize((W, W), Image.BICUBIC)) > 150
    checker = (np.add.outer(np.arange(W), np.arange(W)) % 2) == 0
    out = np.where(tex & checker, DKBLUE, BLUE)
    hexm = _mask((W, W), lambda d: d.polygon([(x - X0, y - X0) for x, y in HEX], fill=255))
    hexo = _mask((W, W), lambda d: d.polygon([(x - X0, y - X0) for x, y in HEX], outline=255, width=3))
    out[hexm] = RED; out[hexo] = BLACK
    # el EXE borra la ficha elegida con un relleno liso azul en (80,80) 40x32
    out[80 - X0:112 - X0, 80 - X0:120 - X0] = BLUE
    a[X0:X1 + 1, X0:X1 + 1] = out
    for c, L, S in PILE_GEO: dotted(a, c, L, S)
    logo(a)
    img.paste(Image.fromarray(a.astype(np.uint8)))

def logo(a):
    f = ImageFont.truetype(SNELL, 92, index=2)
    text = 'Estanciero'
    bb = f.getbbox(text)
    w, h = bb[2] - bb[0] + 24, bb[3] - bb[1] + 24
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).text((12 - bb[0], 12 - bb[1]), text, font=f, fill=255)
    m = m.rotate(12, expand=True, resample=Image.BICUBIC)
    # escalar para que entre en el hexagono
    s = min(300 / m.width, 1.0)
    m = m.resize((int(m.width * s), int(m.height * s)), Image.LANCZOS)
    fill = np.array(m) > 120
    outl = np.array(m.filter(ImageFilter.MaxFilter(5))) > 120
    shadow = np.zeros_like(outl); shadow[3:, 3:] = outl[:-3, :-3]
    H, Wd = fill.shape
    cx, cy = 240, 240
    oy, ox = cy - H // 2, cx - Wd // 2
    reg = a[oy:oy + H, ox:ox + Wd]
    sh = shadow & ~outl
    ck = (np.add.outer(np.arange(H), np.arange(Wd)) % 2) == 0
    reg[sh] = BLACK
    reg[outl] = DKRED
    reg[fill] = WHITE


def piles(ents, new_px):
    """Imagenes de los mazos (MPFP 19-22, 88x84): vacio = fondo nuevo con el punteado;
    lleno = pila de cartas girada. 20 = Destino (verde), 22 = Suerte (naranja)."""
    import anim
    N = np.frombuffer(bytes(new_px), np.uint8).reshape(480, 640)
    colors = {20: (10, GREEN), 22: (ORANGE, DKRED)}
    out = {}
    for k, r, g in ((19, PILE_RECTS[0], PILE_GEO[0]), (20, PILE_RECTS[0], PILE_GEO[0]),
                    (21, PILE_RECTS[1], PILE_GEO[1]), (22, PILE_RECTS[1], PILE_GEO[1])):
        x0, y0, x1, y1 = r; Wd, h = x1 - x0 + 1, y1 - y0 + 1
        G = N[y0:y0 + h, x0:x0 + Wd].copy()
        if k in colors:
            top, side = colors[k]
            im = Image.fromarray(G); d = ImageDraw.Draw(im)
            (cx, cy), L, S = g
            loc = lambda P, dy: [(x - x0, y - y0 + dy) for x, y in P]
            base = pile_corners((cx, cy), L, S, inset=2)
            sh = [(x + 2, y + 2) for x, y in base]
            d.polygon(loc(sh, 0), fill=8)
            for t in range(0, 5): d.polygon(loc(base, -t), fill=side)
            d.polygon(loc(base, -5), fill=top, outline=side)
            G = np.array(im)
        out[k] = anim.from_pixels(Wd, h, bytearray(G.astype(np.uint8).tobytes()))
    return out
