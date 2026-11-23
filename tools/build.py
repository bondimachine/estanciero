#!/usr/bin/env python3
"""Construye el mod ESTANCIERO a partir de Monopoly Deluxe (DOS)."""
import os, sys, shutil, io
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fpf, scr, make_board, patch_exe
from PIL import Image

from paths import monopoly_dir
SRC = monopoly_dir()
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', 'ESTANCIE')

def main():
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
    import ini_es
    out[4] = ('new', ini_es.translate(ents[4]))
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
    for k in cards.CARDS: fixed[k] = cards.fix(k, aents[k], gframes.get(k))[0]
    # presentacion (salida y baile) redibujada aparte: assets/gaucho_intro_gemini.jpeg
    import intro_gemini
    for k, (G, _) in intro_gemini.frames(scr.pal(board), NB).items():
        fixed[k] = anim.from_pixels(G.shape[1], G.shape[0], bytearray(G.tobytes()))
    aout = list(araw)
    for k, d in fixed.items(): aout[k] = ('new', d)
    fpf.write_fpf(os.path.join(OUT, 'MPANIMFP.FPF'), aout, az)
    # 2) Musica
    raw, z = fpf.raw_entries(os.path.join(SRC, 'MPSNDFP.FPF'))
    out = list(raw)
    theme = os.environ.get('THEME', os.path.join(HERE, '..', 'music', 'a_don_ata.mid'))
    import midi_theme
    slots, mel, notes = midi_theme.build(theme)
    for i, d in enumerate(slots): out[i] = ('new', d)
    midi_theme.write_mid(os.path.join(OUT, '..', 'tema_estanciero.mid'), [(0, 75, [(a, b, k, 100) for a, b, k in mel])])
    print('tema:', os.path.basename(theme))
    fpf.write_fpf(os.path.join(OUT, 'MPSNDFP.FPF'), out, z)
    # 3) Ejecutable
    patch_exe.patch(os.path.join(SRC, 'MP.EXE'), os.path.join(OUT, 'MP.EXE'))
    # 4) Lanzador
    open(os.path.join(OUT, 'ESTANCIE.BAT'), 'wb').write(b'@echo off\r\nmp DIGI=IBM1BIT.COM MIDI=PCSPKR.ADV SCORE=0\r\n')
    print('Listo:', os.path.abspath(OUT))

if __name__ == '__main__': main()
