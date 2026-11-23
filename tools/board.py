from PIL import Image
BOT=[64,107,146,181,220,259,298,337,376,415]
TOP=[64,103,142,181,220,259,298,337,376,415]
LEFT=[64,103,141,180,218,262,300,338,376,415]
RIGHT=[64,103,142,180,224,263,298,337,376,415]
def tile_box(pos):
    """pos 0..39 (0=Salida). returns (box incl. border lines, rot) ; rot = PIL angle to canonical (centro arriba)."""
    if pos==0: return (415,415,473,473),0
    if pos<10: i=9-pos; return (BOT[i],415,BOT[i+1],473),0
    if pos==10: return (6,415,64,473),0
    if pos<20: i=19-pos; return (6,LEFT[i],64,LEFT[i+1]),90
    if pos==20: return (6,6,64,64),0
    if pos<30: i=pos-21; return (TOP[i],6,TOP[i+1],64),180
    if pos==30: return (415,6,473,64),0
    i=pos-31; return (415,RIGHT[i],473,RIGHT[i+1]),-90
def get_tile(im,pos):
    box,rot=tile_box(pos); t=im.crop((box[0],box[1],box[2]+1,box[3]+1))
    return t.rotate(rot,expand=True) if rot else t
def put_tile(im,pos,t):
    box,rot=tile_box(pos)
    if rot: t=t.rotate(-rot,expand=True)
    im.paste(t,(box[0],box[1]))
