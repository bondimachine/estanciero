"""Convierte un MIDI (p.ej. 'A Don Ata') al tema del juego: XMIDI para PC speaker (mono) y para AdLib/SB/MT-32."""
import mido, xmi
TICKS = 120  # XMIDI: 120 por segundo

def notes_of(path, cut, ring_from=None, ring_to=None):
    m = mido.MidiFile(path); t = 0; on = {}; out = []
    for x in m:
        t += x.time
        if x.type == 'note_on' and x.velocity > 0:
            on[(x.channel, x.note)] = (t, x.velocity)
        elif x.type in ('note_off', 'note_on') and (x.channel, x.note) in on:
            s, v = on.pop((x.channel, x.note))
            if s < cut:
                e = min(t, cut)
                if ring_from is not None and s >= ring_from and x.channel != 9: e = ring_to
                out.append((s, e, x.channel, x.note, v))
    return out

def mono_melody(notes, prio=(3, 2), transpose=0):
    """Una sola voz: canal de mayor prioridad que suene; corta notas superpuestas."""
    sel = sorted([n for n in notes if n[2] in prio], key=lambda n: (n[0], prio.index(n[2])))
    out = []
    for s, e, c, k, v in sel:
        if out:
            ps, pe, pc, pk = out[-1]
            if s < pe:  # superposicion
                if prio.index(c) > prio.index(pc) and s < pe - 0.05:
                    continue            # la de menor prioridad no interrumpe a la melodia
                out[-1] = (ps, s, pc, pk)
        out.append((s, e, c, k + transpose))
    return [(s, e, k) for s, e, c, k in out if e - s > 0.02]

# canal original -> (canal XMI, programa GM, volumen)
MAP = {3: (1, 75, 115), 2: (2, 24, 100), 1: (3, 0, 80), 0: (4, 33, 110), 9: (9, None, 90)}

def finish(evs, end_s, chans):
    """Al final: apagar notas (CC123) y bajar volumen, asi el fin de pista llega despues de la ultima nota."""
    t = round(end_s * TICKS) + 6
    for ch in chans:
        evs.append((t, bytes([0xb0 | ch, 123, 0])))
        evs.append((t, bytes([0xb0 | ch, 7, 0])))
    return evs

def slot_mono(mel, program):
    evs = [(0, bytes([0xb1, 7, 120])), (0, bytes([0xc1, program]))]
    for s, e, k in mel:
        evs.append((round(s * TICKS) + 1, xmi.note(1, k, 100, max(1, round((e - s) * TICKS)))))
    finish(evs, max(e for _, e, _ in mel), [1])
    return xmi.build_xmi(evs, [(program, 0)])

def slot_full(notes):
    evs = []; timb = []
    for oc, (ch, prog, vol) in MAP.items():
        evs.append((0, bytes([0xb0 | ch, 7, vol])))
        if prog is not None:
            evs.append((0, bytes([0xc0 | ch, prog]))); timb.append((prog, 0))
    for s, e, c, k, v in notes:
        if c not in MAP: continue
        ch = MAP[c][0]
        evs.append((round(s * TICKS) + 1, xmi.note(ch, k, min(127, v), max(1, round((e - s) * TICKS)))))
    finish(evs, max(n[1] for n in notes), [c[0] for c in MAP.values()])
    return xmi.build_xmi(evs, timb)

def write_mid(path, tracks):
    """tracks: lista de (canal, programa, [(s,e,k,vel)])"""
    ev = []
    for ch, prog, ns in tracks:
        if prog is not None: ev.append((0, 0, bytes([0xc0 | ch, prog])))
        for s, e, k, v in ns:
            ev.append((round(s * TICKS), 1, bytes([0x90 | ch, k, v]))); ev.append((round(e * TICKS), 0, bytes([0x80 | ch, k, 0])))
    ev.sort(key=lambda x: (x[0], x[1]))
    trk = b'\x00\xff\x51\x03' + (1000000).to_bytes(3, 'big'); last = 0
    for t, _, b in ev: trk += xmi.enc_vlq(t - last) + b; last = t
    trk += b'\x00\xff\x2f\x00'
    import struct
    open(path, 'wb').write(b'MThd' + struct.pack('>IHHH', 6, 0, 1, 120) + b'MTrk' + struct.pack('>I', len(trk)) + trk)

def build(path, cut=16.38, ring_from=15.70, ring_to=17.2):
    # Intro instrumental hasta el acorde final (Sib menor) antes de que entre la voz; se deja sonar
    notes = notes_of(path, cut, ring_from, ring_to)
    mel = mono_melody(notes)
    slots = [slot_mono(mel, 24), slot_full(notes), slot_full(notes), slot_full(notes)]
    return slots, mel, notes
