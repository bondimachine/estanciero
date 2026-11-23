import sys, glob, os
from PIL import Image
def conv(path, out):
    d=open(path,'rb').read()
    if len(d)<4*65536+786: return False
    B=4*65536; start=(d[B+784]<<8)|d[B+785]
    planes=[d[i*65536+start:i*65536+start+38400] for i in range(4)]
    planes=[p+bytes(38400-len(p)) for p in planes]
    dac=d[B:B+768]; ac=d[B+768:B+784]
    px=bytearray(640*480)
    for i in range(38400):
        b0,b1,b2,b3=planes[0][i],planes[1][i],planes[2][i],planes[3][i]
        for k in range(8):
            m=0x80>>k
            px[i*8+k]=((b0&m)and 1)|((b1&m)and 2)|((b2&m)and 4)|((b3&m)and 8)
    pal=[]
    for c in range(16):
        idx=ac[c]&0x3f
        pal+= [min(255,v*255//63) for v in dac[idx*3:idx*3+3]]
    im=Image.frombytes('P',(640,480),bytes(px)); im.putpalette(pal); im.save(out); return True
if __name__=='__main__':
    for f in sorted(glob.glob(os.path.join(sys.argv[1],'SHOT*.RAW'))):
        conv(f, f[:-4]+'.png')
