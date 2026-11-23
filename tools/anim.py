import struct
def unpack(d, i, n):
    out=bytearray()
    while len(out)<n and i<len(d):
        c=d[i]; i+=1
        if c<0x80:
            out+=d[i:i+c+1]; i+=c+1
        else:
            out+=bytes([d[i]])*(257-c); i+=1
    return bytes(out), i
def decode(d):
    wb,h=struct.unpack_from('<HH',d,0)
    data,used=unpack(d,4,10**7)
    return wb,h,data,used
def to_pixels(wb,h,data,mode='rowplanar'):
    W=wb*8; px=bytearray(W*h)
    for y in range(h):
        for p in range(4):
            if mode=='rowplanar': base=(y*4+p)*wb
            else: base=p*wb*h+y*wb
            for xb in range(wb):
                b=data[base+xb]
                for k in range(8):
                    if b&(0x80>>k): px[y*W+xb*8+k]|=1<<p
    return W,px

def pack(data):
    out=bytearray(); i=0; n=len(data)
    while i<n:
        j=i
        while j<n and j-i<129 and data[j]==data[i]: j+=1
        if j-i>=3:
            out+=bytes([257-(j-i), data[i]]); i=j; continue
        # literal run
        j=i; lit=bytearray()
        while j<n and len(lit)<128:
            if j+2<n and data[j]==data[j+1]==data[j+2]: break
            lit.append(data[j]); j+=1
        out+=bytes([len(lit)-1])+lit; i=j
    return bytes(out)

def from_pixels(W,h,px):
    wb=W//8; planes=bytearray(wb*h*4)
    for p in range(4):
        for y in range(h):
            for xb in range(wb):
                b=0
                for k in range(8):
                    if px[y*W+xb*8+k]>>p&1: b|=0x80>>k
                planes[p*wb*h+y*wb+xb]=b
    P=wb*h
    return struct.pack('<HH',wb,h)+b''.join(pack(bytes(planes[i*P:(i+1)*P])) for i in range(4))
