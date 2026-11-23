"""Genera las capas de sprites por casilla (MPFP 16=iconos, 17=nombres) a partir del tablero nuevo."""
import struct
import spr, scr
from board import tile_box
BG=6
def rebuild_chunks(orig, new_recs):
    out=b''
    for tag,data in spr.chunks(orig):
        if tag=='BINF': data=struct.pack('<%dI'%len(new_recs),*[len(r) for r in new_recs])
        elif tag=='BDAT': data=b''.join(new_recs)
        out+=tag.encode()+struct.pack('<I',len(data))+data
    return out
def make(orig_board_bin, new_img, textmask, e16, e17, e18):
    ob=scr.decode(orig_board_bin,'planar'); nb=new_img.tobytes()
    R={k:spr.sprites(e) for k,e in ((16,e16),(17,e17),(18,e18))}
    out16=[];out17=[]
    for k in range(40):
        box,_=tile_box(k); X,Y=box[0]+1,box[1]+1
        dec={e:spr.decode(R[e][k]) for e in (16,17,18)}
        w,h=dec[16][0],dec[16][1]
        cov=lambda e,x,y: dec[e][2][y][x] is not None
        L16=[[None]*w for _ in range(h)]; L17=[[None]*w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                i=(Y+y)*640+X+x; nv=nb[i]
                if nv==BG or cov(18,x,y): continue
                orig_code = ob[i]==nv and not (cov(16,x,y) or cov(17,x,y))
                if orig_code: continue
                if (X+x,Y+y) in textmask: L17[y][x]=nv
                else: L16[y][x]=nv
        out16.append(spr.encode(w,h,L16,R[16][k])); out17.append(spr.encode(w,h,L17,R[17][k]))
    return rebuild_chunks(e16,out16), rebuild_chunks(e17,out17)
