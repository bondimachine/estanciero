"""Exporta del juego ORIGINAL las fichas (iconos y cuadros de caminar) y las casas/hoteles
como PNG con fondo transparente.

  python tools/export_fichas.py [carpeta]      (por defecto ./fichas)
"""
import os, sys, struct
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
import fpf, spr, scr
from paths import monopoly_dir

HDR = spr.HDR


def decode(rec):
    """Sprite de MPFP -> (alpha, indices) con numpy (spr.decode es pixel por pixel)."""
    if len(rec) < HDR: return None
    f = struct.unpack_from("<9H", rec, 0)
    w, h, xoff, bpr, y0, nr = f[1], f[2], f[5], f[6], f[7], f[8]
    data = np.frombuffer(rec[HDR:HDR + nr * bpr * 5], np.uint8)
    if w == 0 or h == 0 or len(data) < nr * bpr * 5 or w > 640 or h > 480:
        return None
    g = data.reshape(nr, bpr, 5)
    bits = np.unpackbits(g, axis=2, bitorder='big').reshape(nr, bpr, 5, 8)  # [.., plano, bit]
    bits = bits.transpose(0, 1, 3, 2).reshape(nr, bpr * 8, 5)
    idx = (bits[..., 0] | bits[..., 1] << 1 | bits[..., 2] << 2 | bits[..., 3] << 3).astype(np.uint8)
    m = bits[..., 4].astype(bool)
    A = np.zeros((h, w), bool); Q = np.zeros((h, w), np.uint8)
    x1 = min(w, xoff + bpr * 8); y1 = min(h, y0 + nr)
    A[y0:y1, xoff:x1] = m[:y1 - y0, :x1 - xoff]; Q[y0:y1, xoff:x1] = idx[:y1 - y0, :x1 - xoff]
    return A, Q


def rgba(A, Q, pal):
    return Image.fromarray(np.dstack([pal[Q], np.where(A, 255, 0).astype(np.uint8)]), 'RGBA')


def strip(ims, cols=None):
    cols = cols or len(ims)
    w = max(i.width for i in ims); h = max(i.height for i in ims)
    S = Image.new('RGBA', (w * cols, h * ((len(ims) + cols - 1) // cols)), (0, 0, 0, 0))
    for n, im in enumerate(ims):
        S.paste(im, ((n % cols) * w + (w - im.width) // 2, (n // cols) * h + h - im.height))
    return S


# MPFP: una entrada por ficha, 24 cuadros de 32x32 (4 direcciones x 6 pasos)
FICHAS = {6: 'perro', 7: 'carretilla', 8: 'auto', 9: 'barco', 10: 'zapato', 11: 'galera',
          12: 'plancha', 13: 'canon', 14: 'dedal'}          # el caballo (15) queda igual
DIRS = ['derecha', 'frente', 'izquierda', 'espalda']
# MPFP 0: iconos (la tabla de tamanos no sirve; offsets en BDAT, encontrados por encabezado)
ORDER10 = ['perro', 'carretilla', 'auto', 'barco', 'zapato', 'galera', 'plancha', 'canon', 'dedal', 'caballo']
ORDER8 = ['perro', 'carretilla', 'auto', 'barco', 'zapato', 'plancha', 'canon', 'caballo']
ICONOS = [(0, ORDER10, [0, 773, 1546, 2344, 3042, 3515, 4038, 4711, 5309, 5907]),
          (1, ORDER8, [6655, 7258, 8006, 8704, 9502, 9865, 10588, 11286]),
          (2, ORDER8, [11889, 12662, 13435, 14233, 14931, 15404, 16077, 16675]),
          (3, ORDER8, [17423, 18006, 18804, 19577, 20400, 20783, 21456, 22154])]
# casas y hoteles en el tablero (MPFP 0): lado horizontal / vertical, y tramados (compra pendiente)
CASAS = {'casa_h': 48281, 'casa_v': 48499, 'hotel_h': 48717, 'hotel_v': 49040,
         'casa_h_tramada': 49408, 'casa_v_tramada': 49626, 'hotel_h_tramado': 49844,
         'hotel_v_tramado': 50167}
CASAS_ANIM = list(range(33, 54))      # MPANIMFP: la grua que demuele y la construccion


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'fichas')
    src = monopoly_dir()
    mp = fpf.extract(os.path.join(src, 'MPFP.FPF'))
    pal = np.array(scr.pal(mp[1]), np.uint8).reshape(16, 3)
    os.makedirs(out, exist_ok=True)
    bdat = dict(spr.chunks(mp[0]))['BDAT']
    for k, name in FICHAS.items():
        d = os.path.join(out, name); os.makedirs(d, exist_ok=True)
        ims = []
        for i, rec in enumerate(spr.sprites(mp[k])):
            r = decode(rec)
            im = rgba(*r, pal); ims.append(im)
            im.save(os.path.join(d, '%s_%s_%d.png' % (name, DIRS[i // 6], i % 6 + 1)))
        strip(ims, 6).save(os.path.join(out, name + '_tira.png'))
        n = 0
        for juego, order, offs in ICONOS:
            if name in order:
                rgba(*decode(bdat[offs[order.index(name)]:]), pal).save(
                    os.path.join(d, '%s_icono_%d.png' % (name, juego + 1))); n += 1
        print(name, len(ims), 'cuadros,', n, 'iconos')
    # casas y hoteles
    d = os.path.join(out, 'casas_hoteles'); os.makedirs(d, exist_ok=True)
    for name, off in CASAS.items():
        rgba(*decode(bdat[off:]), pal).save(os.path.join(d, name + '.png'))
    import anim, export_monopoly as em
    ents = fpf.extract(os.path.join(src, 'MPANIMFP.FPF'))
    ims = []
    for k in CASAS_ANIM:
        wb, h, data, _ = anim.decode(ents[k]); W, px = anim.to_pixels(wb, h, data, 'planar')
        F = np.frombuffer(bytes(px), np.uint8).reshape(h, W)
        fg = em.scene_alpha(F)
        im = rgba(fg, F, pal); ims.append(im)
        im.save(os.path.join(d, 'animacion_%03d.png' % k))
    strip(ims, 7).save(os.path.join(out, 'casas_hoteles_animacion_tira.png'))
    print('casas y hoteles:', len(CASAS), 'sprites,', len(ims), 'cuadros de animacion')


if __name__ == '__main__':
    main()
