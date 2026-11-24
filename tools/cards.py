"""Tarjetas Suerte / Destino en castellano: re-dibuja el texto de los cuadros finales de MPANIMFP."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import anim
FD='/System/Library/Fonts/Supplemental/'
JAIL_FREE=["QUEDA LIBRE DE","LA COMISARÍA","GUARDE ESTA TARJETA","HASTA USARLA","O VENDERLA"]
# k: (encabezado, [(rect, [lineas]), ...])  rect=(x0,y0,x1,y1) dentro del cuadro 248x148
CARDS = {
159:('D',[((0,30,106,142),["VENCE SU","PLAZO FIJO","","COBRE $100"])]),
162:('D',[((0,22,120,120),["ERROR DEL BANCO","A SU FAVOR","","COBRE $200"])]),
166:('D',[((0,26,138,135),["SEGUNDO PREMIO","EN LA","EXPOSICIÓN RURAL","COBRE $10"])]),
170:('D',[((0,26,137,145),["GALA EN EL","TEATRO COLÓN","COBRE $50","A CADA JUGADOR"]),((130,122,146,145),None)]),
175:('D',[((0,70,110,128),["PAGUE $50","AL MÉDICO"])]),
180:('D',[((0,66,168,145),JAIL_FREE)]),
183:('D',[((0,38,142,88),["AVANCE HASTA LA SALIDA","(COBRE $200)"])]),
187:('D',[((0,38,116,82),["MARCHE PRESO","DIRECTO A LA COMISARÍA"]),((0,100,98,146),["NO PASE POR","LA SALIDA","NO COBRE $200"])]),
192:('D',[((0,38,78,112),["PAGUE","$100 DE","SANATORIO"])]),
196:('D',[((0,38,130,122),["SEGURO","DE VIDA","","COBRE $100"])]),
200:('D',[((0,58,106,108),["HEREDA $100","DE UNA TÍA"])]),
205:('D',[((0,38,128,128),["PAGUE $150","DE CUOTA","DEL COLEGIO"])]),
209:('D',[((0,30,86,128),["COBRE","$25","POR","SERVICIOS"])]),
214:('D',[((0,38,92,128),["VENDE","NOVILLOS","EN LINIERS","COBRE $45"])]),
219:('D',[((0,36,140,128),["REPARACIÓN","DE RUTAS","$40 POR CHACRA","$115 POR ESTANCIA"])]),
224:('D',[((0,28,112,112),["DEVOLUCIÓN","DE IMPUESTOS","","COBRE $20"])]),
228:('S',[((158,12,248,58),["AVANCE HASTA","LA SALIDA"]),((128,112,248,142),["(COBRE $200)"])]),
233:('S',[((134,12,248,52),["AVANCE HASTA","SANTA FE ZONA NORTE"])]),
237:('S',[((0,28,126,78),["EL BANCO LE PAGA","$50 DE DIVIDENDOS"])]),
242:('S',[((0,36,122,126),["¡BUENA COSECHA!","","COBRE $150"])]),
246:('S',[((118,2,248,36),["AVANCE HASTA","SALTA ZONA SUR"]),((0,122,248,146),["SI PASA POR LA SALIDA, COBRE $200"])]),
251:('S',[((156,8,248,142),["LO ELIGEN","PRESIDENTE","DEL CLUB","","PAGUE $50","A CADA","JUGADOR"])]),
256:('S',[((150,108,248,146),["RETROCEDA","3 CASILLEROS"])]),
261:('S',[((0,30,92,100),["GUARDE ESTA","TARJETA HASTA","USARLA O","VENDERLA"]),((0,100,140,146),["QUEDA LIBRE DE","LA COMISARÍA"])]),
266:('S',[((148,38,248,112),["MULTA POR","VELOCIDAD","PAGUE $15"])]),
271:('S',[((62,0,248,24),["AVANCE HASTA EL FERROCARRIL"]),((88,24,166,62),["MÁS CERCANO","Y PAGUE AL"]),((160,22,200,54),None),((62,20,92,34),None),((88,62,248,148),["DUEÑO EL DOBLE","DEL ALQUILER.","SI NO TIENE DUEÑO,","PUEDE COMPRARLO","AL BANCO."])]),
276:('S',[((0,28,116,148),["REPARACIONES","GENERALES","","$25 POR CHACRA","$100 POR","ESTANCIA"])]),
281:('S',[((150,42,248,80),["VIAJE POR EL","F.C. BELGRANO"]),((120,80,248,124),["SI PASA POR LA SALIDA","COBRE $200"])]),
286:('S',[((0,26,150,72),["MARCHE PRESO","NO PASE POR LA SALIDA","NO COBRE $200"])]),
291:('S',[((134,0,248,148),["AVANCE HASTA","LA COMPAÑÍA","MÁS CERCANA.","SI NO TIENE DUEÑO","PUEDE COMPRARLA.","SI TIENE, TIRE","LOS DADOS Y PAGUE","10 VECES LO","QUE SALGA."]),((90,136,248,148),None)]),
296:('S',[((104,0,248,76),["AVANCE HASTA","BUENOS AIRES","ZONA NORTE"])]),
}
HDR={'D':((0,0,132,31),'Destino'),'S':((0,0,62,26),'Suerte')}
def bgval(F,bg,dither,y,x):
    if not dither: return bg
    py,ph=dither
    return 15 if (y%2==py and x%4==(y+ph)%4) else bg

def ttf(text,size,font):
    f=ImageFont.truetype(FD+font,size); bb=f.getbbox(text)
    im=Image.new('1',(max(1,bb[2]-bb[0]+1),max(1,bb[3]-bb[1]+1)),0); d=ImageDraw.Draw(im); d.fontmode='1'
    d.text((-bb[0],-bb[1]),text,font=f,fill=1); return np.array(im,dtype=bool)

def layout(lines,w,h,font='Impact.ttf'):
    for size in range(15,6,-1):
        ims=[ttf(l,size,font) if l else None for l in lines]
        lh=int(size*1.05); gap=max(1,size//5)
        tot=sum((m.shape[0] if m is not None else lh//2) for m in ims)+gap*(len(lines)-1)
        if max((m.shape[1] for m in ims if m is not None),default=0)<=w-4 and tot<=h-2: return ims,gap
    return ims,gap

def stamp_block(F,rect,lines,color=0):
    x0,y0,x1,y1=rect; ims,gap=layout(lines,x1-x0,y1-y0)
    hs=[(m.shape[0] if m is not None else 4) for m in ims]
    tot=sum(hs)+gap*(len(ims)-1); y=y0+(y1-y0-tot)//2
    for m,hh in zip(ims,hs):
        if m is not None:
            x=x0+(x1-x0-m.shape[1])//2
            sub=F[y:y+m.shape[0],x:x+m.shape[1]]; sub[m[:sub.shape[0],:sub.shape[1]]]=color
        y+=hh+gap

def fix(k, d, F=None, erase=True):
    if F is None:
        wb,h,data,_=anim.decode(d); W,px=anim.to_pixels(wb,h,data,'planar')
        F=np.frombuffer(bytes(px),dtype=np.uint8).reshape(h,W).copy()
    else: F=F.copy(); h,W=F.shape
    kind,blocks=CARDS[k]
    vals,cnt=np.unique(F,return_counts=True); bg=int(vals[np.argmax(cnt)])
    hrect,htext=HDR[kind]
    dither=None
    for py in (0,1):
        for ph in (0,1,2,3):
            pos=[(y,x) for y in range(140,148) if y%2==py for x in range(0,240) if x%4==(y+ph)%4]
            if np.mean([F[y,x]==15 for y,x in pos])>0.6: dither=(py,ph)
    for (x0,y0,x1,y1) in ([hrect]+[b[0] for b in blocks] if erase else []):
        for y in range(y0,min(y1,F.shape[0])):
            for x in range(x0,min(x1,F.shape[1])):
                v=F[y,x]; b=bgval(F,bg,dither,y,x)
                if v in (0,7) or (v==15 and b!=15): F[y,x]=b
    m=ttf(htext,17,'Brush Script.ttf'); F[3:3+m.shape[0],4:4+m.shape[1]][m]=0
    for rect,lines in blocks:
        if lines: stamp_block(F,rect,lines)
    return anim.from_pixels(W,h,bytearray(F.tobytes())), F

if __name__=='__main__':
    import sys, scr
    pal=scr.pal(open('work/mpfp/001.bin','rb').read())
    S=Image.new('RGB',(6*250,6*150),'gray')
    for n,k in enumerate(sorted(CARDS)):
        _,F=fix(k,open('work/mpanim/%03d.bin'%k,'rb').read())
        im=Image.fromarray(F,'P'); im.putpalette(pal); S.paste(im.convert('RGB'),((n%6)*250,(n//6)*150))
    S.save(sys.argv[1])
