"""Re-hace los cuadros de animacion que tienen el logo MONOPOLY de fondo."""
import numpy as np
import anim
def find_frames(ents, orig_px, min_frac=0.6, exclude=(28,29,87)):
    B=np.frombuffer(bytes(orig_px),dtype=np.uint8).reshape(480,640)
    res={}
    rng=np.random.default_rng(1)
    for k,d in enumerate(ents):
        wb,h,data,_=anim.decode(d); W,px=anim.to_pixels(wb,h,data,'planar')
        F=np.frombuffer(bytes(px),dtype=np.uint8).reshape(h,W)
        if W>340 or h>340 or k in exclude: continue
        ys,xs=np.nonzero((F==9)|(F==1))
        if len(ys)<30: continue
        sel=rng.choice(len(ys),min(300,len(ys)),replace=False); ys,xs=ys[sel],xs[sel]
        vals=F[ys,xs]
        best=(0,0,0)
        for oy in range(60,420-h+1):
            sub=B[oy+ys][:,None]  # (n,1)
            xsx=np.arange(60,420-W+1)
            if len(xsx)==0: break
            cmp=B[(oy+ys)[:,None], xs[:,None]+xsx[None,:]]==vals[:,None]
            sc=cmp.mean(axis=0); j=int(sc.argmax())
            if sc[j]>best[0]: best=(float(sc[j]),int(xsx[j]),oy)
        if best[0]>=min_frac:
            # refinar con comparacion completa de pixeles en un entorno
            sc,bx,by=best; top=(-1,bx,by)
            for oy in range(max(0,by-16),min(480-h,by+16)+1):
                for ox in range(max(0,bx-16),min(640-W,bx+16)+1):
                    m=int((B[oy:oy+h,ox:ox+W]==F).sum())
                    if m>top[0]: top=(m,ox,oy)
            best=(top[0]/(W*h),top[1],top[2])
            if best[0]>=0.45: res[k]=(best,W,h,F)
    return res
HOLE=(64,65,66,97,98,99,140,141,142)
def rebuild(found, orig_px, new_px, frames=None):
    B=np.frombuffer(bytes(orig_px),dtype=np.uint8).reshape(480,640)
    N=np.frombuffer(bytes(new_px),dtype=np.uint8).reshape(480,640)
    out={}
    for k,((sc,x,y),W,h,F) in found.items():
        ob=B[y:y+h,x:x+W]; nb=N[y:y+h,x:x+W]
        F0=F
        if frames is not None and k in frames: F=frames[k]
        if k in HOLE:
            # se dibuja en cualquiera de las 'O' de MONOPOLY: cuadro minimo de fondo
            # la intro termina en la 'O' corrida una letra (-48,+48): usar ese fondo
            xx,yy={66:(216,213),99:(216,213),140:(216,213),65:(224,233),98:(224,233),141:(224,233),
                   64:(232,245),97:(232,245),142:(232,245)}[k]
            G=N[yy:yy+h,xx:xx+W].copy(); out[k]=anim.from_pixels(W,h,bytearray(G.tobytes())); continue
        from scipy import ndimage
        diff=F0!=ob
        inner=ndimage.binary_fill_holes(ndimage.binary_closing(diff,np.ones((3,3),bool)))
        keep=(F!=F0) | (inner & (F0==15))      # lo pintado del gaucho y la cara blanca
        G=np.where((F0==ob)&~keep, nb, F).astype(np.uint8)
        out[k]=anim.from_pixels(W,h,bytearray(G.tobytes()))
    return out

def find_bg_frames(ents, orig_px, skip, min_frac=0.5):
    """Cuadros con el fondo liso del centro (sin logo): se ubican por el punteado de los mazos."""
    B=np.frombuffer(bytes(orig_px),dtype=np.uint8).reshape(480,640)
    rng=np.random.default_rng(2); res={}
    for k,d in enumerate(ents):
        if k in skip: continue
        wb,h,data,_=anim.decode(d); W,px=anim.to_pixels(wb,h,data,'planar')
        F=np.frombuffer(bytes(px),dtype=np.uint8).reshape(h,W)
        if W>340 or h>340 or (F==6).mean()<0.25: continue
        ys,xs=np.nonzero(F==6)
        sel=rng.choice(len(ys),min(400,len(ys)),replace=False); ys,xs=ys[sel],xs[sel]
        y2,x2=np.nonzero((F==0)|(F==7))
        if len(y2)>300: s2=rng.choice(len(y2),300,replace=False); y2,x2=y2[s2],x2[s2]
        ys=np.r_[ys,y2,y2]; xs=np.r_[xs,x2,x2]; vals=F[ys,xs]
        best=(0,0,0); xsx=np.arange(60,420-W+1)
        for oy in range(60,420-h+1):
            cmp=B[(oy+ys)[:,None], xs[:,None]+xsx[None,:]]==vals[:,None]
            sc=cmp.mean(axis=0); j=int(sc.argmax())
            if sc[j]>best[0]: best=(float(sc[j]),int(xsx[j]),oy)
        _,bx,by=best
        m=(B[by:by+h,bx:bx+W]==F).mean()
        if m>=min_frac: res[k]=((float(m),bx,by),W,h,F)
    return res
