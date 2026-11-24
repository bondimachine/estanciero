#!/usr/bin/env python3
"""Construye el mod ESTANCIERO a partir de Monopoly Deluxe (DOS)."""
import os, sys, shutil, io
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fpf, scr, make_board, patch_exe
from PIL import Image

from paths import monopoly_dir
SRC = monopoly_dir()
FINAL = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'ESTANCIE'))
# se arma en una carpeta aparte y se cambia al final: si el juego esta abierto no llega a leer
# archivos a medio hacer (ni los originales que se copian primero)
OUT = FINAL + '.nuevo'


def running_game():
    """True si hay un DOSBox con la carpeta del juego montada (recompilar en medio de una partida
    le cambia los archivos que el juego vuelve a abrir: tarjetas, sonidos)."""
    import subprocess
    ps = subprocess.run(['ps', '-axo', 'command'], capture_output=True, text=True).stdout
    return any('dosbox' in l.lower() and FINAL in l for l in ps.splitlines())

def main():
    if running_game() and not os.environ.get('FORZAR'):
        sys.exit('Hay un DOSBox jugando con %s: cerralo primero (o FORZAR=1).' % FINAL)
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    for f in os.listdir(SRC):
        if f.upper() in ('.DS_STORE', 'DIR.TXT', 'GAME1.SAV', 'GAME2.SAV', 'MONOPOLY.BAT'): continue
        shutil.copy2(os.path.join(SRC, f), os.path.join(OUT, f))
    # 1) Tablero
    raw, z = fpf.raw_entries(os.path.join(SRC, 'MPFP.FPF'))
    ents = fpf.extract(os.path.join(SRC, 'MPFP.FPF'))
    board = ents[1]
    img = make_board.build(board)
    newscr = bytes(scr.encode(img.tobytes(), 'planar')) + board[153600:]
    out = list(raw); out[1] = ('new', newscr)
    import layers
    import center
    for k, d in center.piles(ents, img.tobytes()).items(): out[k] = ('new', d)
    l16, l17 = layers.make(board, img, make_board.build.textmask, ents[16], ents[17], ents[18])
    out[16] = ('new', l16); out[17] = ('new', l17)
    import ini_es, carteles
    out[4] = ('new', ini_es.translate(ents[4]))
    out[0] = ('new', carteles.patch_entry(ents[0]))      # carteles "SE VENDE" del cuadro de compra
    import recursos                                      # fichas nuevas, sus iconos y el de "Usted"
    fents = list(ents); fents[0] = out[0][1]
    for k, d in recursos.fichas(fents).items(): out[k] = ('new', d)
    fpf.write_fpf(os.path.join(OUT, 'MPFP.FPF'), out, z)
    open(os.path.join(OUT, 'MP.INI'), 'wb').write(ini_es.translate(ents[4]))
    img.putpalette(scr.pal(board)); img.save(os.path.join(OUT, '..', 'tablero_estanciero.png'))
    # 1b) Animaciones: logo y tarjetas
    import fix_anim, cards, anim
    araw, az = fpf.raw_entries(os.path.join(SRC, 'MPANIMFP.FPF'))
    aents = fpf.extract(os.path.join(SRC, 'MPANIMFP.FPF'))
    op = scr.decode(board, 'planar')
    import gaucho, numpy as np
    gframes = {}
    for k, d in enumerate(aents):
        wb, h, data, _ = anim.decode(d); W, px = anim.to_pixels(wb, h, data, 'planar')
        F = np.frombuffer(bytes(px), dtype=np.uint8).reshape(h, W)
        G, info = gaucho.convert(F, k)
        if info: gframes[k] = G
    print('gaucho: %d cuadros' % len(gframes))
    found = fix_anim.find_frames(aents, op)
    # posiciones medidas en DOSBox durante una tirada (cuadros que find_frames no ubica)
    EXTRA = {108: (160, 199), 109: (168, 195), 110: (168, 195), 111: (168, 213), 112: (168, 213),
             113: (168, 235), 115: (176, 194), 123: (280, 249), 124: (288, 249), 125: (296, 249),
             126: (304, 249), 127: (312, 249), 128: (320, 251), 129: (324, 250), 130: (328, 250),
             100: (200, 202)}
    for k, (x, y) in EXTRA.items():
        wb, h, data, _ = anim.decode(aents[k]); W, px = anim.to_pixels(wb, h, data, 'planar')
        found[k] = ((1.0, x, y), W, h, np.frombuffer(bytes(px), dtype=np.uint8).reshape(h, W))
    fixed = fix_anim.rebuild(found, op, img.tobytes(), gframes)
    for k, G in gframes.items():
        if k not in fixed: fixed[k] = anim.from_pixels(G.shape[1], G.shape[0], bytearray(G.tobytes()))
    NB = np.frombuffer(img.tobytes(), dtype=np.uint8).reshape(480, 640)
    for k in list(range(123, 131)) + [100]:   # todo el crema de estos cuadros es fondo
        (_, x, y), W, h, F0 = found[k]
        G = gframes.get(k, F0).copy(); m = F0 == 6
        G[m] = NB[y:y + h, x:x + W][m]
        fixed[k] = anim.from_pixels(W, h, bytearray(G.astype(np.uint8).tobytes()))
    # cuadros redibujados (escenas con el gaucho y tarjetas): assets/animaciones; a las tarjetas
    # cards.fix les escribe el texto
    for k, G in recursos.animaciones().items():
        fixed[k] = cards.fix(k, None, G, erase=False)[0] if k in cards.CARDS else \
            anim.from_pixels(G.shape[1], G.shape[0], bytearray(G.tobytes()))
    # Tio Sam con los colores de Argentina
    import tio_sam
    for k in tio_sam.FRAMES:
        src = fixed[k] if k in fixed else aents[k]
        wb, h, data, _ = anim.decode(src); W, px = anim.to_pixels(wb, h, data, 'planar')
        G = tio_sam.recolor(np.frombuffer(bytes(px), dtype=np.uint8).reshape(h, W))
        fixed[k] = anim.from_pixels(W, h, bytearray(G.tobytes()))
    aout = list(araw)
    for k, d in fixed.items(): aout[k] = ('new', d)
    fpf.write_fpf(os.path.join(OUT, 'MPANIMFP.FPF'), aout, az)
    # 2) Musica
    raw, z = fpf.raw_entries(os.path.join(SRC, 'MPSNDFP.FPF'))
    out = list(raw)
    for i, d in enumerate(recursos.musica()): out[i] = ('new', d)      # tema de la intro
    for k, d in recursos.sonidos(fpf.extract(os.path.join(SRC, 'MPSNDFP.FPF'))).items():
        out[k] = ('new', d)                              # voces y efectos nuevos
    fpf.write_fpf(os.path.join(OUT, 'MPSNDFP.FPF'), out, z)
    # 3) Ejecutable
    patch_exe.patch(os.path.join(SRC, 'MP.EXE'), os.path.join(OUT, 'MP.EXE'))
    # 4) Lanzador
    open(os.path.join(OUT, 'ESTANCIE.BAT'), 'wb').write(b'@echo off\r\nmp DIGI=IBM1BIT.COM MIDI=PCSPKR.ADV SCORE=0\r\n')
    old = FINAL + '.viejo'
    if os.path.exists(old): shutil.rmtree(old)
    if os.path.exists(FINAL): os.rename(FINAL, old)
    os.rename(OUT, FINAL)
    if os.path.exists(old): shutil.rmtree(old)
    print('Listo:', FINAL)

if __name__ == '__main__': main()
