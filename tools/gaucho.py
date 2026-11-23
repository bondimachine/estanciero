"""Convierte al Sr. Monopoly en gaucho: galera -> boina negra, bigote blanco -> negro."""
import numpy as np
from scipy import ndimage
K8=np.ones((3,3),bool)
def disk(r):
    y,x=np.ogrid[-r:r+1,-r:r+1]; return x*x+y*y<=r*r

def inpaint(F, holes):
    F=F.copy(); holes=holes.copy()
    for _ in range(200):
        if not holes.any(): break
        known=~holes
        border=holes & ndimage.binary_dilation(known,K8)
        ys,xs=np.nonzero(border)
        for y,x in zip(ys,xs):
            y0,y1,x0,x1=max(0,y-1),y+2,max(0,x-1),x+2
            nb=F[y0:y1,x0:x1][known[y0:y1,x0:x1]]
            if len(nb): F[y,x]=np.bincount(nb).argmax()
        holes[border]=False
    return F

def find_hats(F):
    P=(F==5); M=(F==13)
    cand=ndimage.binary_closing(P|M,disk(2))|P|M
    cand=ndimage.binary_dilation(cand,disk(1))
    lab,n=ndimage.label(cand,K8); hats=[]
    for i in range(1,n+1):
        c=lab==i; c5=(P&c).sum(); c13=(M&c).sum()
        if c5<60 or c13>c5*1.2: continue
        ys,xs=np.nonzero(c); bw,bh=np.ptp(xs)+1,np.ptp(ys)+1
        if min(bw,bh)<12: continue
        if (P|M)[c].sum()/(bw*bh)<0.09: continue
        if max(bw,bh)>3.2*min(bw,bh): continue
        full=ndimage.binary_fill_holes(ndimage.binary_closing(c,disk(2)))
        H=(full & np.isin(F,(0,5,13,4,15,8,7,12,14))) | (c & np.isin(F,(0,5,13,4)))
        hats.append((H,full))
    return hats

INTRO=set(range(64,143))|set(range(297,311))
HATLESS_OK=set(range(9,27))|set(range(75,85))|set(range(171,176))|set(range(197,201))
def convert(F, k=None):
    F=F.copy(); h,w=F.shape; info=[]
    eyes=small_purple(F)
    hats=find_hats(F); used=[]; hat_w=None
    for H,full in hats:
        ys,xs=np.nonzero(H); cy,cx=ys.mean(),xs.mean()
        # cara: mayor componente blanca que toca la galera
        white=(F==15); wl,wn=ndimage.label(white)
        touch=np.unique(wl[ndimage.binary_dilation(H,disk(2))&white]); touch=touch[touch>0]
        if len(touch)==0: d=np.array([1.0,0.0])
        else:
            sizes=ndimage.sum(white,wl,touch); face=wl==touch[int(np.argmax(sizes))]
            fy,fx=np.nonzero(face)
            # usar solo la parte de la cara cercana (cabeza), no todo el cuerpo
            dist=np.hypot(fy-cy,fx-cx); r=np.percentile(dist,25)
            sel=dist<=max(r,6)
            d=np.array([fy[sel].mean()-cy, fx[sel].mean()-cx]); n_=np.hypot(*d)
            d=d/n_ if n_>0 else np.array([1.0,0.0])
        p=np.array([-d[1],d[0]])
        proj=(ys-cy)*d[0]+(xs-cx)*d[1]; lat=(ys-cy)*p[0]+(xs-cx)*p[1]
        wid=lat.max()-lat.min()+1; hat_w=wid
        base=proj>=np.percentile(proj,70)
        by,bx=ys[base].mean(),xs[base].mean()
        a=0.60*wid; b=0.26*wid
        oy,ox=by-d[0]*0.10*wid, bx-d[1]*0.10*wid
        Y,X=np.mgrid[0:h,0:w]
        u=(Y-oy)*p[0]+(X-ox)*p[1]; v=(Y-oy)*d[0]+(X-ox)*d[1]
        ell=(u/a)**2+(v/b)**2<=1.0
        ell&=v<=b*0.55   # base plana (apoyada en la cabeza)
        nub=((Y-(oy-d[0]*(b+1.2)))**2+(X-(ox-d[1]*(b+1.2)))**2)<=1.6
        beret=ell|nub
        holes=(H | (ndimage.binary_dilation(full,disk(3)) & np.isin(F,(5,13)))) & ~beret
        G=inpaint(F,holes)
        G[beret]=0
        # brillo sutil
        hi=ell & ((u/a)**2+((v+b*0.45)/(b*0.35))**2<=0.35) & (u<0)
        G[hi]=7
        found=False
        ep=eye_pair(eyes,by,bx,d,wid)
        if ep is not None:
            draw_mustache(G,ep,d); draw_scarf(G,ep,d); found=True; used.append(ep)
        F=G; info.append((round(wid),found))
    if k in INTRO and not used:
        ep=any_eye_pair(eyes)
        if ep is not None:
            d=body_dir(F,ep)
            draw_mustache(F,ep,d,0.75,1.05); draw_scarf(F,ep,d,1.75); info.append(('rotado',True))

    if k in INTRO:
        rebenque(F)
    if not hats and (k is None or k in HATLESS_OK):
        best=None
        for a in range(len(eyes)):
            for b_ in range(a+1,len(eyes)):
                (y1,x1),(y2,x2)=eyes[a],eyes[b_]
                if abs(y1-y2)<=3 and 4<=abs(x1-x2)<=14:
                    if best is None or min(y1,y2)<best[0]: best=(min(y1,y2),(eyes[a],eyes[b_]))
        if best is not None:
            draw_mustache(F,best[1],np.array([1.0,0.0])); draw_scarf(F,best[1],np.array([1.0,0.0])); info.append(('ojos',True))
    return F, info

def paint_mustache(G,oy,ox,d,p,wid,v0,v1):
    white=(G==15); wl,wn=ndimage.label(white)
    idx=np.arange(1,wn+1)
    if wn==0: return False
    sizes=ndimage.sum(white,wl,idx); cms=ndimage.center_of_mass(white,wl,idx)
    sel=[]
    for i,s_,(my,mx) in zip(idx,sizes,cms):
        if s_<max(4,0.006*wid*wid) or s_>0.22*wid*wid: continue
        vy=(my-oy)*d[0]+(mx-ox)*d[1]; ux=(my-oy)*p[0]+(mx-ox)*p[1]
        if not (v0*wid<=vy<=v1*wid and abs(ux)<=0.5*wid): continue
        m=wl==i; yy,xx=np.nonzero(m)
        lu=(yy-oy)*p[0]+(xx-ox)*p[1]; lv=(yy-oy)*d[0]+(xx-ox)*d[1]
        if np.ptp(lu)+1<1.2*(np.ptp(lv)+1): continue
        sel.append((vy,m))
    if not sel: return False
    # quedarse con la(s) del nivel mas cercano a la nariz (misma altura)
    sel.sort(key=lambda t:t[0]); v=sel[0][0]
    for vy,m in sel:
        if vy<=v+0.12*wid: G[m]=0
    return True

def find_eyes(F):
    P=(F==5); lab,n=ndimage.label(P,K8)
    if n<2: return None
    idx=np.arange(1,n+1); sz=ndimage.sum(P,lab,idx); cm=ndimage.center_of_mass(P,lab,idx)
    small=[(c,s) for c,s in zip(cm,sz) if 1<=s<=6]
    best=None
    for i in range(len(small)):
        for j in range(i+1,len(small)):
            (y1,x1),_=small[i]; (y2,x2),_=small[j]
            if abs(y1-y2)<=3 and 4<=abs(x1-x2)<=14:
                c=((y1+y2)/2,(x1+x2)/2)
                if best is None or c[0]<best[0][0]: best=(c,abs(x1-x2))
    return best


def small_purple(F):
    P=(F==5); lab,n=ndimage.label(P,K8)
    if n==0: return []
    idx=np.arange(1,n+1); sz=ndimage.sum(P,lab,idx); cm=ndimage.center_of_mass(P,lab,idx)
    out=[]
    for c,s_ in zip(cm,sz):
        if not (1<=s_<=6): continue
        y,x=int(round(c[0])),int(round(c[1]))
        nb=F[max(0,y-3):y+4,max(0,x-3):x+4]
        if (nb==15).mean()>=0.45: out.append(c)
    return out

def eye_pair(eyes,by,bx,d,wid):
    best=None
    for a in range(len(eyes)):
        for b in range(a+1,len(eyes)):
            (y1,x1),(y2,x2)=eyes[a],eyes[b]
            sep=np.hypot(y1-y2,x1-x2)
            if not (0.12*wid<=sep<=0.5*wid): continue
            my,mx=(y1+y2)/2,(x1+x2)/2
            v=(my-by)*d[0]+(mx-bx)*d[1]; u=(my-by)*(-d[1])+(mx-bx)*d[0]
            if not (-0.1*wid<=v<=0.9*wid and abs(u)<=0.45*wid): continue
            # los ojos deben estar aprox. perpendiculares a d
            ev=np.array([y2-y1,x2-x1])/sep
            if abs(ev@d)>0.5: continue
            sc=abs(u)+abs(v-0.35*wid)
            if best is None or sc<best[0]: best=(sc,(eyes[a],eyes[b]))
    return None if best is None else best[1]

def draw_mustache(G,pair,d,off=1.35,wk=1.55):
    (y1,x1),(y2,x2)=pair; s=np.hypot(y1-y2,x1-x2)
    cy,cx=(y1+y2)/2+d[0]*off*s,(x1+x2)/2+d[1]*off*s
    p=np.array([-d[1],d[0]])
    h,w=G.shape; Y,X=np.mgrid[0:h,0:w]
    u=(Y-cy)*p[0]+(X-cx)*p[1]; v=(Y-cy)*d[0]+(X-cx)*d[1]
    t=np.abs(u)/(wk*s)
    top=-0.20*s-0.50*s*t**2          # puntas hacia arriba
    bot=0.24*s-0.30*s*t-0.10*s*t**2
    m=(t<=1.0)&(v>=top)&(v<=bot)&~((np.abs(u)<0.12*s)&(v<-0.15*s))
    m&=np.isin(G,(15,8,7,14))
    G[m]=0


def draw_scarf(G,pair,d,off=2.40):
    """Panuelo rojo anudado al cuello, debajo del bigote."""
    (y1,x1),(y2,x2)=pair; s=np.hypot(y1-y2,x1-x2)
    my,mx=(y1+y2)/2,(x1+x2)/2
    p=np.array([-d[1],d[0]])
    h,w=G.shape; Y,X=np.mgrid[0:h,0:w]
    u=(Y-my)*p[0]+(X-mx)*p[1]; v=(Y-my)*d[0]+(X-mx)*d[1]
    vb=off*s
    band=(np.abs(u)<=1.05*s)&(v>=vb-0.28*s+0.18*s*(u/s)**2)&(v<=vb+0.22*s+0.18*s*(u/s)**2)
    knot=((u/(0.42*s))**2+((v-vb-0.05*s)/(0.34*s))**2)<=1
    tl=(v-vb)/(1.25*s)          # punta triangular hacia abajo, algo corrida
    tail=(tl>=0)&(tl<=1)&(np.abs(u-0.15*s*tl)<=0.75*s*(1-tl))
    m=(band|knot|tail)&np.isin(G,(15,8,7,14,0))
    if m.sum()<4: return
    edge=m & ~ndimage.binary_erosion(m,K8)
    G[m]=9
    G[edge & ~knot]=1
    G[knot & ndimage.binary_dilation(~knot,K8) & m]=1


def any_eye_pair(eyes):
    best=None
    for a in range(len(eyes)):
        for b in range(a+1,len(eyes)):
            sep=np.hypot(eyes[a][0]-eyes[b][0],eyes[a][1]-eyes[b][1])
            if 4<=sep<=18 and (best is None or sep<best[0]): best=(sep,(eyes[a],eyes[b]))
    return None if best is None else best[1]

def body_dir(F,pair):
    """direccion 'hacia abajo' de la cara: perpendicular a los ojos, hacia la masa del cuerpo (saco negro)."""
    (y1,x1),(y2,x2)=pair; s=np.hypot(y1-y2,x1-x2); my,mx=(y1+y2)/2,(x1+x2)/2
    d=np.array([x2-x1,-(y2-y1)])/s; d=np.array([-(x2-x1),(y2-y1)])/s
    d=np.array([(x2-x1),(y1-y2)])/s   # perpendicular (dy,dx)
    h,w=F.shape; Y,X=np.mgrid[0:h,0:w]
    near=((Y-my)**2+(X-mx)**2<=(7*s)**2)&(F==0)
    if near.sum():
        cy,cx=Y[near].mean()-my,X[near].mean()-mx
        if cy*d[0]+cx*d[1]<0: d=-d
    return d

def rebenque(F):
    """baston amarillo -> rebenque de cuero (marron rojizo)."""
    y=(F==11)
    if y.sum()==0 or y.mean()>0.2: return
    lab,n=ndimage.label(y,K8)
    for i in range(1,n+1):
        m=lab==i
        if m.sum()<12: continue
        F[m]=3
        F[m & ~ndimage.binary_erosion(m)]=1 if m.sum()<40 else 3


def profile_pair(F,eyes,hat_w):
    """cara de perfil: ojos casi juntos. Arma un par 'virtual' con escala del sombrero y direccion al cuerpo."""
    best=None
    for a in range(len(eyes)):
        for b in range(a+1,len(eyes)):
            sep=np.hypot(eyes[a][0]-eyes[b][0],eyes[a][1]-eyes[b][1])
            if 2<=sep<4: best=((eyes[a][0]+eyes[b][0])/2,(eyes[a][1]+eyes[b][1])/2)
    if best is None: return None
    my,mx=best; s=(hat_w/3.9) if hat_w else 8.0
    h,w=F.shape; Y,X=np.mgrid[0:h,0:w]
    near=((Y-my)**2+(X-mx)**2<=(6*s)**2)&(F==0)
    if not near.any(): return None
    d=np.array([Y[near].mean()-my,X[near].mean()-mx]); n=np.hypot(*d)
    if n==0: return None
    d/=n; p=np.array([-d[1],d[0]])
    return ((my+p[0]*s/2,mx+p[1]*s/2),(my-p[0]*s/2,mx-p[1]*s/2)),d
