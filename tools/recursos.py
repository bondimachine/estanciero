"""Recursos ya terminados en assets/ que el build mete en el juego tal cual.

- assets/animaciones/NNN.png: cuadro NNN de MPANIMFP (indices de la paleta del juego). Las tarjetas
  van sin el texto: lo escribe cards.fix.
- assets/fichas/EE_nombre.png: los 24 cuadros de 32x32 de la ficha EE de MPFP (filas: derecha,
  espalda, izquierda, frente; indice 255 = transparente). Los iconos de cada direccion (MPFP 0) se
  toman de estos cuadros. assets/fichas/usted.png: el icono del jugador humano (24x23).
- assets/casas/: chacras y estancias del tablero (en lugar de casas y hoteles), en el lugar de los
  sprites originales de MPFP 0 (mismo tamano).
- assets/sonidos/efecto_NN.wav: efecto NN de MPSNDFP (mono, 8 bits, a la frecuencia del original).
- assets/musica/tema_N.xmi: las 4 versiones del tema de la intro (entradas 0-3 de MPSNDFP).
"""
import os, re, glob, struct, wave
import numpy as np
from PIL import Image
import spr, layers
import export_fichas as ef
from carteles import _decode, _encode_into

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
USTED_OFF = 42290                  # icono de "Usted" en BDAT de MPFP 0


def _num(path):
    return int(re.match(r'\D*(\d+)', os.path.basename(path)).group(1))


def animaciones():
    """-> {cuadro: matriz de indices}"""
    return {_num(p): np.array(Image.open(p)) for p in sorted(glob.glob(os.path.join(ASSETS, 'animaciones', '*.png')))}


def _iou(a, b):
    return (a & b).sum() / max(1, (a | b).sum())


def fichas(ents):
    """ents: entradas de MPFP (la 0 puede venir ya cambiada). -> {entrada: bytes nuevos}"""
    out, new = {}, {}
    for p in sorted(glob.glob(os.path.join(ASSETS, 'fichas', '[0-9]*.png'))):
        e = _num(p)
        T = np.array(Image.open(p))
        fr = [(T[y:y + 32, x:x + 32], T[y:y + 32, x:x + 32] != 255)
              for y in range(0, 128, 32) for x in range(0, 192, 32)]
        new[e] = fr
        orig = spr.sprites(ents[e])
        recs = [spr.encode(32, 32, [[int(Q[y, x]) if A[y, x] else None for x in range(32)] for y in range(32)], t)
                for (Q, A), t in zip(fr, orig)]
        out[e] = layers.rebuild_chunks(ents[e], recs)
    # iconos: una pose quieta por direccion, en el lugar del registro original (misma caja), con el
    # cuadro nuevo que corresponde al original que mas se parece al icono viejo
    chunks = spr.chunks(ents[0])
    bdat = bytearray(dict(chunks)['BDAT'])
    names = {ef.ORDER10.index(n) + 6: n for n in ef.ORDER10}
    for juego, order, offs in ef.ICONOS:
        for name, off in zip(order, offs):
            e = next((k for k, n in names.items() if n == name), None)
            if e not in new: continue
            rec, geo, Ao = _rec(bdat, off)
            orig = spr.sprites(ents[e])
            best = max(range(6), key=lambda c: _iou(ef.decode(orig[juego * 6 + c])[0], Ao))
            Q, A = new[e][juego * 6 + best]
            w, h, xoff, bpr, y0, nr = geo
            box = np.zeros_like(A); box[y0:y0 + nr, xoff:min(w, xoff + bpr * 8)] = True
            A = A & box
            bdat[off:off + len(rec)] = _encode_into(rec, np.where(A, Q, 0).astype(np.uint8), geo, A)
    # chacras y estancias del tablero (mismo tamano que las casas y hoteles originales)
    for name, off in ef.CASAS.items():
        new_name = name.replace('casa', 'chacra').replace('hotel', 'estancia')
        rec, geo, Ao = _rec(bdat, off)
        Q = np.array(Image.open(os.path.join(ASSETS, 'casas', new_name + '.png'))); A = Q != 255
        w, h, xoff, bpr, y0, nr = geo
        assert A.shape == (h, w), (name, A.shape)
        box = np.zeros_like(A); box[y0:y0 + nr, xoff:min(w, xoff + bpr * 8)] = True
        assert not (A & ~box).any(), name + ': se sale de la caja del original'
        bdat[off:off + len(rec)] = _encode_into(rec, np.where(A, Q, 0).astype(np.uint8), geo, A)
    rec, geo, Ao = _rec(bdat, USTED_OFF)
    Q = np.zeros(Ao.shape, np.uint8)
    U = np.array(Image.open(os.path.join(ASSETS, 'fichas', 'usted.png')))
    Q[:U.shape[0], :U.shape[1]] = U
    bdat[USTED_OFF:USTED_OFF + len(rec)] = _encode_into(rec, Q, geo, Ao)
    e0 = b''
    for tag, data in chunks:
        if tag == 'BDAT': data = bytes(bdat)
        e0 += tag.encode() + struct.pack('<I', len(data)) + data
    out[0] = e0
    return out


def _rec(bdat, off):
    f = struct.unpack_from('<9H', bdat, off)
    rec = bytes(bdat[off:off + spr.HDR + f[8] * f[6] * 5])
    Q, A, geo = _decode(rec)
    return rec, geo, A


def sonidos(ents):
    """ents: entradas de MPSNDFP. -> {entrada: Creative Voice File}"""
    out = {}
    for p in sorted(glob.glob(os.path.join(ASSETS, 'sonidos', 'efecto_*.wav'))):
        k = _num(p)
        with wave.open(p) as w:
            assert w.getnchannels() == 1 and w.getsampwidth() == 1, p
            rate, pcm = w.getframerate(), w.readframes(w.getnframes())
        orig = ents[k]
        hdr = orig[:struct.unpack_from('<H', orig, 20)[0]]
        tc = 256 - round(1000000 / rate)
        out[k] = hdr + bytes([1]) + struct.pack('<I', len(pcm) + 2)[:3] + bytes([tc, 0]) + pcm + b'\x00'
    return out


def musica():
    """-> las 4 versiones del tema (XMIDI) para las entradas 0-3 de MPSNDFP."""
    return [open(p, 'rb').read() for p in sorted(glob.glob(os.path.join(ASSETS, 'musica', 'tema_*.xmi')))]
