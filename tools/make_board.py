import sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image, ImageDraw, ImageFont
import scr, font35, center
from board import get_tile, put_tile
BG, BLACK, RED, WHITE, DKRED = 6, 0, 9, 15, 1
TXT = 16  # marca: color+16 = pixel de texto (capa de nombres)
FONTS = '/System/Library/Fonts/Supplemental/'

PROPS = {1:('FORMOSA','SUR'),3:('FORMOSA','NORTE'),
 6:('RIO NEGRO','SUR'),8:('RIO NEGRO','CENTRO'),9:('RIO NEGRO','NORTE'),
 11:('SALTA','SUR'),13:('SALTA','CENTRO'),14:('SALTA','NORTE'),
 16:('TUCUMAN','SUR'),18:('TUCUMAN','CENTRO'),19:('TUCUMAN','NORTE'),
 21:('SANTA FE','SUR'),23:('SANTA FE','CENTRO'),24:('SANTA FE','NORTE'),
 26:('MENDOZA','SUR'),27:('MENDOZA','CENTRO'),29:('MENDOZA','NORTE'),
 31:('CORDOBA','SUR'),32:('CORDOBA','CENTRO'),34:('CORDOBA','NORTE'),
 37:('BUENOS AIRES','SUR'),39:('BUENOS AIRES','NORTE')}
TITLES = {2:['DESTINO'],17:['DESTINO'],33:['DESTINO'],7:['SUERTE'],22:['SUERTE'],36:['SUERTE'],
 5:['F.C. GRAL.','BELGRANO'],15:['F.C. GRAL.','SAN MARTIN'],25:['F.C. GRAL.','MITRE'],35:['F.C. GRAL.','URQUIZA'],
 12:['COMPANIA','PETROLERA'],28:['BODEGA']}

def wrap(words, maxw):
    lines=[]; cur=''
    for w in words.split():
        t=(cur+' '+w).strip()
        if font35.width(t)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines

def clusters(t, x0, x1, y0, y1):
    px=t.load(); rows=[any(px[x,y]!=BG for x in range(x0,x1)) for y in range(y0,y1)]
    out=[]; s=None
    for i,r in enumerate(rows+[False]):
        if r and s is None: s=i
        if not r and s is not None: out.append((y0+s,y0+i-1)); s=None
    return out

def draw_lines(t, lines, top, color=BLACK+TXT):
    px=t.load(); w=t.width
    for k,l in enumerate(lines):
        font35.draw(px, (w-font35.width(l))//2, top+7*k, l, color)

def clear(t, x0,y0,x1,y1, col=BG):
    px=t.load()
    for y in range(y0,y1+1):
        for x in range(x0,x1+1): px[x,y]=col

def do_property(t, prov, zone):
    w,h=t.size; maxw=w-5
    cl=clusters(t,2,w-2,15,h-2)
    name_top=cl[0][0]; price_top=cl[-1][0]
    clear(t,2,15,w-3,price_top-2)
    lines=wrap(prov,maxw)
    z='ZONA '+zone
    lines += [z] if font35.width(z)<=maxw else ['ZONA',zone]
    top=max(16, min(name_top, price_top-3-7*len(lines)))
    draw_lines(t,lines,top)

def do_title(t, lines):
    w,h=t.size
    cl=clusters(t,2,w-2,1,h-2)
    tl=[c for c in cl[:2] if c[1]-c[0]<=6]
    if len(tl)==2 and tl[1][0]-tl[0][1]>3: tl=tl[:1]
    clear(t,2,tl[0][0],w-3,tl[-1][1])
    top=tl[0][0]
    draw_lines(t,lines,top)

def ttf_text(text, size, fontfile='Arial Black.ttf'):
    f=ImageFont.truetype(FONTS+fontfile,size)
    bb=f.getbbox(text); im=Image.new('1',(bb[2]-bb[0]+2,bb[3]-bb[1]+2),0)
    d=ImageDraw.Draw(im); d.fontmode='1'; d.text((1-bb[0],1-bb[1]),text,font=f,fill=1)
    return im

def stamp(img, mask, x, y, color):
    px=img.load(); m=mask.load()
    for j in range(mask.height):
        for i in range(mask.width):
            if m[i,j] and 0<=x+i<img.width and 0<=y+j<img.height: px[x+i,y+j]=color

def do_tax(t, lines, price_keep=True):
    w,h=t.size; px=t.load()
    cl=clusters(t,2,w-2,1,h-2)
    return cl

def build(board_bin):
    d=board_bin
    px=scr.decode(d,'planar'); img=Image.frombytes('P',(640,480),bytes(px))
    for pos,(prov,zone) in PROPS.items():
        t=get_tile(img,pos); do_property(t,prov,zone); put_tile(img,pos,t)
    for pos,lines in TITLES.items():
        t=get_tile(img,pos); do_title(t,lines); put_tile(img,pos,t)
    # Impuestos
    t=get_tile(img,4); w,h=t.size
    clear(t,2,1,w-3,h-3)
    draw_lines(t,['IMPUESTO','A LOS','REDITOS'],4)
    draw_lines(t,['PAGUE','10% O','$200'],30)
    put_tile(img,4,t)
    t=get_tile(img,38); w,h=t.size
    cl=clusters(t,2,w-2,1,h-2)
    # titulo LUXURY TAX = dos primeros clusters grandes; borrar hasta inicio del anillo
    ring_top=[c for c in cl if c[1]-c[0]>8][0][0]
    clear(t,2,1,w-3,ring_top-1)
    draw_lines(t,['IMPUESTO','A LAS','VENTAS'],1)
    put_tile(img,38,t)
    icons(img)
    corners(img)
    logo(img)
    px=img.load(); mask=set()
    for y in range(480):
        for x in range(640):
            if px[x,y]>=TXT: px[x,y]-=TXT; mask.add((x,y))
    build.textmask=mask
    return img

def icon_area(t):
    w,h=t.size
    cl=clusters(t,2,w-2,1,h-2)
    big=[c for c in cl if c[1]-c[0]>8]
    top=big[0][0]; price_top=cl[-1][0]
    clear(t,2,top,w-3,price_top-2)
    return top, price_top-3

def icons(img):
    # Compania Petrolera: torre de petroleo
    t=get_tile(img,12); w,h=t.size; y0,y1=icon_area(t); d=ImageDraw.Draw(t)
    cx=w//2; base=y1; top=y0+1
    d.line([(cx-9,base),(cx-2,top)],fill=BLACK); d.line([(cx+9,base),(cx+2,top)],fill=BLACK)
    d.line([(cx-2,top),(cx+2,top)],fill=BLACK)
    for k in range(1,4):
        yy=top+(base-top)*k//4; dx=2+7*k//4
        d.line([(cx-dx,yy),(cx+dx,yy)],fill=BLACK)
        yp=top+(base-top)*(k-1)//4; dxp=2+7*(k-1)//4
        d.line([(cx-dxp,yp),(cx+dx,yy)],fill=7); d.line([(cx+dxp,yp),(cx-dx,yy)],fill=7)
    d.line([(cx-12,base),(cx+12,base)],fill=BLACK)
    d.ellipse([cx-2,top-4,cx+1,top-1],fill=BLACK)
    put_tile(img,12,t)
    # Bodega: botella y copa de vino
    t=get_tile(img,28); w,h=t.size; y0,y1=icon_area(t); d=ImageDraw.Draw(t)
    bx=w//2-8; d.rectangle([bx-1,y0+1,bx+1,y0+7],fill=2); d.rectangle([bx-1,y0,bx+1,y0],fill=1)
    d.polygon([(bx-1,y0+7),(bx-4,y0+11),(bx+4,y0+11),(bx+1,y0+7)],fill=2)
    d.rectangle([bx-4,y0+11,bx+4,y1],fill=2); d.rectangle([bx-3,y0+15,bx+3,y0+19],fill=WHITE)
    d.line([(bx-2,y0+17),(bx+2,y0+17)],fill=1)
    gx=w//2+8; gy=y1-12
    d.polygon([(gx-5,gy),(gx+5,gy),(gx+3,gy+6),(gx-3,gy+6)],fill=8,outline=7)
    d.polygon([(gx-4,gy+2),(gx+4,gy+2),(gx+3,gy+5),(gx-3,gy+5)],fill=1)
    d.line([(gx,gy+7),(gx,y1-1)],fill=7); d.line([(gx-3,y1),(gx+3,y1)],fill=7)
    put_tile(img,28,t)

def corners(img):
    px=img.load()
    # SALIDA: borrar letras GO (rojo) en esquina 415..473 por encima de la flecha
    for y in range(416,460):
        for x in range(416,473):
            if px[x,y] in (RED,DKRED,BLACK,7,8) : px[x,y]=BG
    m=ttf_text('SALIDA',13).rotate(45,expand=True)          # que no pise el borde de arriba
    stamp(img,m,444-m.width//2,437-m.height//2,RED)
    # Comisaria: JUST (vertical izq) / VISITING (abajo)
    for y in range(416,473):
        for x in range(7,18):
            if px[x,y]!=BG: px[x,y]=BG
    for y in range(462,473):
        for x in range(18,64):
            if px[x,y]!=BG: px[x,y]=BG
    m=ttf_text('DE VISITA',9,'Arial Bold.ttf'); stamp(img,m,40-m.width//2,467-m.height//2,BLACK)
    m=ttf_text('SOLO',9,'Arial Bold.ttf').rotate(90,expand=True); stamp(img,m,12-m.width//2,438-m.height//2,BLACK)

def logo(img):
    px=img.load()
    cx,cy=240,238; ang=math.radians(-44.85)
    ca,sa=math.cos(ang),math.sin(ang)
    for y in range(66,414):
        for x in range(66,414):
            u=(x-cx)*ca+(y-cy)*sa; v=-(x-cx)*sa+(y-cy)*ca
            if -156<=u<=156 and -42<=v<=34 and px[x,y] in (RED,WHITE,DKRED,8,7,BLACK):
                # no tocar los cuadrados punteados de las cartas
                px[x,y]=BG
    center.apply(img)

if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    img=build(d)
    img.putpalette(scr.pal(d)); img.save(sys.argv[2])
