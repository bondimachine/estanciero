from PIL import Image
import sys
def pal(d):
    p=d[-48:]; return [min(255,v*255//63) for v in p]
def decode(d, mode):
    W,H=640,480; px=bytearray(W*H); raw=d[:153600]
    if mode=='packed':
        for i,b in enumerate(raw): px[2*i]=b>>4; px[2*i+1]=b&15
    elif mode=='planar':
        for p in range(4):
            base=p*38400
            for i in range(38400):
                b=raw[base+i]
                for k in range(8):
                    if b&(0x80>>k): px[i*8+k]|=1<<p
    elif mode=='rowplanar':
        for y in range(H):
            for p in range(4):
                base=y*320+p*80
                for x8 in range(80):
                    b=raw[base+x8]
                    for k in range(8):
                        if b&(0x80>>k): px[y*640+x8*8+k]|=1<<p
    return px
def encode(px, mode):
    raw=bytearray(153600)
    if mode=='planar':
        for p in range(4):
            for i in range(38400):
                b=0
                for k in range(8):
                    if px[i*8+k]>>p&1: b|=0x80>>k
                raw[p*38400+i]=b
    elif mode=='rowplanar':
        for y in range(480):
            for p in range(4):
                for x8 in range(80):
                    b=0
                    for k in range(8):
                        if px[y*640+x8*8+k]>>p&1: b|=0x80>>k
                    raw[y*320+p*80+x8]=b
    return raw
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    for m in ['packed','planar','rowplanar']:
        im=Image.frombytes('P',(640,480),bytes(decode(d,m))); im.putpalette(pal(d)); im.save('work/scr_%s.png'%m)
