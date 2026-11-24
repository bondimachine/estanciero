"""Exporta los efectos de sonido del juego original (MPSNDFP.FPF, Creative Voice) como WAV.

  python tools/export_sonidos.py [carpeta]      (por defecto ./sonidos)
"""
import os, sys, struct, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fpf
from paths import monopoly_dir


def voc_to_pcm(d):
    """-> (frecuencia, bytes PCM 8 bits sin signo)."""
    assert d[:19] == b'Creative Voice File'
    i = struct.unpack_from('<H', d, 20)[0]
    rate, pcm = None, bytearray()
    while i < len(d):
        t = d[i]
        if t == 0: break
        ln = d[i + 1] | d[i + 2] << 8 | d[i + 3] << 16
        b = d[i + 4:i + 4 + ln]
        if t == 1:                                   # datos: divisor, compresion (0 = 8 bits)
            if rate is None: rate = round(1000000 / (256 - b[0]))
            pcm += b[2:]
        elif t == 2:                                 # continuacion
            pcm += b
        elif t == 3:                                 # silencio
            n = struct.unpack_from('<H', b, 0)[0] + 1
            if rate is None: rate = round(1000000 / (256 - b[2]))
            pcm += b'\x80' * n
        elif t == 8:                                 # extendido
            tc = struct.unpack_from('<H', b, 0)[0]
            rate = round(256000000 / (65536 - tc))
        i += 4 + ln
    return rate or 11025, bytes(pcm)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', 'sonidos')
    os.makedirs(out, exist_ok=True)
    ents = fpf.extract(os.path.join(monopoly_dir(), 'MPSNDFP.FPF'))
    lista = []
    for k, d in enumerate(ents):
        if not d.startswith(b'Creative Voice File'): continue
        rate, pcm = voc_to_pcm(d)
        fn = os.path.join(out, 'efecto_%02d.wav' % k)
        with wave.open(fn, 'wb') as w:
            w.setnchannels(1); w.setsampwidth(1); w.setframerate(rate); w.writeframes(pcm)
        lista.append((k, rate, len(pcm) / rate))
    with open(os.path.join(out, 'lista.txt'), 'w') as f:
        for k, r, s in lista: f.write('efecto_%02d.wav  %5d Hz  %5.2f s\n' % (k, r, s))
    print(len(lista), 'efectos en', os.path.abspath(out))


if __name__ == '__main__':
    main()
