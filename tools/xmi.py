import struct
def chunks(d):
    out={}
    def walk(i,end):
        while i<end:
            tag=d[i:i+4]; ln=struct.unpack('>I',d[i+4:i+8])[0]
            if tag in (b'FORM',b'CAT '): walk(i+12,i+8+ln)
            else: out[tag]=d[i+8:i+8+ln]
            i+=8+ln+(ln&1)
    walk(0,len(d)); return out
def vlq(d,i):
    v=0
    while True:
        b=d[i]; i+=1; v=(v<<7)|(b&0x7f)
        if not b&0x80: return v,i
def parse_evnt(e):
    t=0;i=0;evs=[]
    while i<len(e):
        b=e[i]
        if b<0x80:
            t+=b;i+=1;continue
        st=b;i+=1;typ=st&0xf0;ch=st&15
        if st==0xff:
            mt=e[i];ln,i=vlq(e,i+1);evs.append((t,'meta',mt,e[i:i+ln]));i+=ln
            if mt==0x2f: break
        elif st in (0xf0,0xf7):
            ln,i=vlq(e,i);i+=ln
        elif typ==0x90:
            k,v=e[i],e[i+1];dur,i=vlq(e,i+2);evs.append((t,'note',ch,k,v,dur))
        elif typ in (0xc0,0xd0):
            evs.append((t,'1b',st,e[i]));i+=1
        else:
            evs.append((t,'2b',st,e[i],e[i+1]));i+=2
    return evs,t
def build_xmi(evs, timb):
    """evs: list of (tick, bytes) where for notes bytes=(ch,key,vel,dur)."""
    ev=b''; last=0
    items=sorted(evs,key=lambda x:x[0])
    for t,data in items:
        dt=t-last; last=t
        while dt>0:
            s=min(dt,127); ev+=bytes([s]); dt-=s
        ev+=data
    ev+=b'\xff\x2f\x00'
    def ck(tag,data): return tag+struct.pack('>I',len(data))+data+(b'\0' if len(data)&1 else b'')
    tb=struct.pack('<H',len(timb))+b''.join(bytes([p,b]) for p,b in timb)
    xmid=b'XMID'+ck(b'TIMB',tb)+ck(b'EVNT',ev)
    form=ck(b'FORM',xmid)
    cat=ck(b'CAT ',b'XMID'+form)
    xdir=ck(b'FORM',b'XDIR'+ck(b'INFO',struct.pack('<H',1)))
    return xdir+cat
def enc_vlq(v):
    out=[v&0x7f]; v>>=7
    while v: out.append((v&0x7f)|0x80); v>>=7
    return bytes(reversed(out))
def note(ch,key,vel,dur): return bytes([0x90|ch,key,vel])+enc_vlq(dur)
