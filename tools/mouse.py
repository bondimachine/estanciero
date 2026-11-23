"""MOUSE.BIN: tokens 'seg:x,y' (mover) o 'seg:x,y,c' (click izquierdo)"""
import struct, sys
out=b''
def ev(t,x,y,b): return struct.pack('<HHHB',max(1,int(t*18.2)),x,y,b)
for tok in sys.argv[2:]:
    t,rest=tok.split(':'); p=rest.split(',')
    x,y=int(p[0]),int(p[1]); t=float(t)
    if len(p)>2 and p[2].startswith('='):
        out+=ev(t,x,y,int(p[2][1:])); continue
    if len(p)>2:
        if p[2] in ('R','L'):
            b={'R':2,'L':1}[p[2]]; out+=ev(t,x,y,b)+ev(float(p[3]),x,y,0); continue
        b={'c':1,'r':2,'d':1}[p[2]]
        out+=ev(t,x,y,0)+ev(0.3,x,y,b)+ev(0.3,x,y,0)
        if p[2]=='d': out+=ev(0.15,x,y,b)+ev(0.2,x,y,0)
    else: out+=ev(t,x,y,0)
open(sys.argv[1],'wb').write(out)
