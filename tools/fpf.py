import struct, sys

def lzss_decode(src, outlen, N=4096, F=18, T=2, fill=0x20):
    ring = bytearray([fill]) * N
    r = N - F
    out = bytearray()
    i = 0
    while len(out) < outlen and i < len(src):
        flags = src[i]; i += 1
        for b in range(8):
            if len(out) >= outlen or i >= len(src): break
            if flags & (1 << b):
                c = src[i]; i += 1
                out.append(c); ring[r] = c; r = (r + 1) % N
            else:
                lo, hi = src[i], src[i+1]; i += 2
                pos = lo | ((hi & 0xF0) << 4)
                ln = (hi & 0x0F) + T + 1
                for k in range(ln):
                    c = ring[(pos + k) % N]
                    out.append(c); ring[r] = c; r = (r + 1) % N
    return bytes(out), i

def read_fpf(path):
    d = open(path, 'rb').read()
    n, z = struct.unpack_from('<HI', d, 0)
    offs = list(struct.unpack_from('<%dI' % n, d, 6))
    return d, n, z, offs

if __name__ == '__main__':
    d, n, z, offs = read_fpf(sys.argv[1])
    print(n, z)
    for k, o in enumerate(offs):
        flag = o >> 24; o &= 0xffffff
        size = struct.unpack_from('<I', d, o)[0]
        print(k, hex(o), hex(flag), size, d[o+4:o+12].hex())

def extract(path):
    d, n, z, offs = read_fpf(path)
    ents = []
    for k, o in enumerate(offs):
        flag = o >> 24; o &= 0xffffff
        size = struct.unpack_from('<I', d, o)[0]
        if flag & 0x40:
            ents.append(d[o+4:o+4+size])
        else:
            data, used = lzss_decode(d[o+4:], size)
            ents.append(data)
    return ents

def raw_entries(path):
    """devuelve lista de (flag, bytes_crudos_incluyendo_size) para reusar sin recomprimir"""
    d, n, z, offs = read_fpf(path)
    clean = [(o >> 24, o & 0xffffff) for o in offs]
    ends = [c[1] for c in clean[1:]] + [len(d)]
    return [(f, d[o:e]) for (f, o), e in zip(clean, ends)], z

def write_fpf(path, entries, z=0):
    """entries: lista de (flag, crudo) o ('new', datos) -> datos nuevos se guardan sin comprimir (flag 0x40)"""
    n = len(entries); hdr = 6 + 4*n
    body = bytearray(); offs = []
    for e in entries:
        if e[0] == 'new':
            data = e[1]; offs.append(((0x40) << 24) | (hdr + len(body)))
            body += struct.pack('<I', len(data)) + data
        else:
            flag, raw = e; offs.append((flag << 24) | (hdr + len(body))); body += raw
    open(path, 'wb').write(struct.pack('<HI', n, z) + struct.pack('<%dI' % n, *offs) + body)

def lzss_encode(data, N=4096, F=18, T=2, fill=0x20):
    """Compresor LZSS compatible con lzss_decode (Okumura). Greedy con indice por hash de 3 bytes."""
    ring = bytearray([fill]) * N + bytearray(F)
    r = N - F
    # usamos una ventana lineal virtual: buf = relleno inicial + datos
    pre = bytes([fill]) * (N - F)
    buf = pre + data
    base = len(pre)
    out = bytearray(); i = base; n = len(buf)
    heads = {}
    def add(p):
        if p + 3 <= n:
            heads.setdefault(buf[p:p+3], []).append(p)
    # indexar relleno (solo ultimas posiciones utiles)
    for p in range(max(0, base - N + F), base): add(p)
    while i < n:
        flagpos = len(out); out.append(0); flags = 0
        for b in range(8):
            if i >= n: break
            best_len, best_pos = 0, 0
            cands = heads.get(buf[i:i+3], [])
            lo = i - (N - F)
            for p in reversed(cands[-64:]):
                if p < lo: break
                l = 0
                while l < F and i + l < n and buf[p + l] == buf[i + l] and p + l < i: l += 1
                if l > best_len: best_len, best_pos = l, p
                if l == F: break
            if best_len > T:
                ringpos = (best_pos - base + (N - F)) % N
                out += bytes([ringpos & 0xff, ((ringpos >> 4) & 0xf0) | (best_len - T - 1)])
                for k in range(best_len): add(i + k)
                i += best_len
            else:
                flags |= 1 << b; out.append(buf[i]); add(i); i += 1
        out[flagpos] = flags
    return bytes(out)
