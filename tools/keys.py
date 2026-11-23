"""genera KEYS.BIN: tokens 'segundos:tecla' ; tecla puede ser 'ctrl+n' o 'alt+s'"""
import struct, sys
SC={'esc':1,'enter':0x1c,'bksp':0x0e,'f1':0x3b,'f5':0x3f,'f6':0x40,'f7':0x41,'f8':0x42,'f10':0x44,'tab':0x0f,'space':0x39,
    'left':0x4b,'right':0x4d,'up':0x48,'down':0x50,'ctrl':0x1d,'alt':0x38,'shift':0x2a}
for i,c in enumerate('qwertyuiop'): SC[c]=0x10+i
for i,c in enumerate('asdfghjkl'): SC[c]=0x1e+i
for i,c in enumerate('zxcvbnm'): SC[c]=0x2c+i
for i,c in enumerate('1234567890'): SC[c]=0x02+i
def ev(t,code,raw=False): return struct.pack('<HB',max(1,int(t*18.2))|(0x8000 if raw else 0),code)
out=b''
for tok in sys.argv[2:]:
    secs,key=tok.split(':'); secs=float(secs)
    if '+' in key:
        m,k=key.split('+')
        out+=ev(secs,SC[m],True)+ev(0.1,SC[k],True)+ev(0.1,SC[k]|0x80,True)+ev(0.1,SC[m]|0x80,True)
    else: out+=ev(secs,SC[key])
open(sys.argv[1],'wb').write(out)
