import struct
HDR=23
def chunks(d):
    out=[];i=0
    while i+8<=len(d):
        tag=d[i:i+4].decode(); ln=struct.unpack_from('<I',d,i+4)[0]; out.append([tag,d[i+8:i+8+ln]]); i+=8+ln
    return out
def sprites(d):
    c=dict(chunks(d)); n=len(c['BINF'])//4
    binf=struct.unpack('<%dI'%n,c['BINF']); b=c['BDAT']; out=[];o=0
    for s in binf: out.append(b[o:o+s]); o+=s
    return out
def decode(rec):
    """devuelve w,h,px (lista de filas; None=transparente, sino color 0-15), header"""
    f=struct.unpack_from('<9H',rec,0)
    w,h=f[1],f[2]; xoff,bpr,y0,nr=f[5],f[6],f[7],f[8]
    data=rec[HDR:]
    px=[[None]*w for _ in range(h)]
    for r in range(nr):
        for xb in range(bpr):
            g=data[(r*bpr+xb)*5:(r*bpr+xb)*5+5]
            if len(g)<5: continue
            for k in range(8):
                m=0x80>>k; x=xoff+xb*8+k
                if g[4]&m and x<w:
                    px[y0+r][x]=sum(1<<p for p in range(4) if g[p]&m)
    return w,h,px,f
def encode(w,h,px,template):
    """px: filas con None/color. template: header original (se copian campos 3,4 y bytes 18-22)"""
    rows=[y for y in range(h) if any(v is not None for v in px[y])]
    cols=[x for y in range(h) for x in range(w) if px[y][x] is not None]
    if not rows:
        y0,nr,xoff,bpr=0,1,0,2
    else:
        y0=rows[0]; nr=rows[-1]-y0+1; xoff=(min(cols)//8)*8; bpr=(max(cols)-xoff)//8+2
    data=bytearray()
    for r in range(nr):
        for xb in range(bpr):
            g=[0]*5
            for k in range(8):
                x=xoff+xb*8+k; v=px[y0+r][x] if (rows and x<w) else None
                if v is not None:
                    m=0x80>>k; g[4]|=m
                    for p in range(4):
                        if v>>p&1: g[p]|=m
            data+=bytes(g)
    f=list(struct.unpack_from('<9H',template,0))
    total=HDR+len(data)
    area=((max(cols)-min(cols)+1)*nr) if rows else 1
    hdr=struct.pack('<9H',area,w,h,f[3],f[4],xoff,bpr,y0,nr)+template[18:HDR]
    return hdr+bytes(data)
