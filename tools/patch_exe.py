import struct, sys, collections
H = 29696

NAMES = ["Salida","Formosa Zona Sur","Destino","Formosa Zona Norte","Impuesto a los Reditos",
 "F.C. Gral. Belgrano","Rio Negro Zona Sur","Suerte","Rio Negro Zona Centro","Rio Negro Zona Norte",
 "Comisaria","Salta Zona Sur","Compania Petrolera","Salta Zona Centro","Salta Zona Norte",
 "F.C. Gral. San Martin","Tucuman Zona Sur","Destino","Tucuman Zona Centro","Tucuman Zona Norte",
 "Descanso","Santa Fe Zona Sur","Suerte","Santa Fe Zona Centro","Santa Fe Zona Norte",
 "F.C. Gral. Mitre","Mendoza Zona Sur","Mendoza Zona Centro","Bodega","Mendoza Zona Norte",
 "Marche Preso","Cordoba Zona Sur","Cordoba Zona Centro","Destino","Cordoba Zona Norte",
 "F.C. Gral. Urquiza","Suerte","Buenos Aires Zona Sur","Impuesto a las Ventas","Buenos Aires Zona Norte"]
GROUPS = ["Formosa","Rio Negro","Salta","Tucuman","Santa Fe","Mendoza","Cordoba","Buenos Aires","Companias","Ferrocarriles"]

LOG = {
"Welcome To Monopoly Deluxe!":"Bienvenidos al Estanciero!",
"@a rolls @r":"@a tira @r",
"@a rolls @r (doubles)":"@a tira @r (dobles)",
"@a lands on @b":"@a cae en @b",
"@a lands on @b owned by @p":"@a cae en @b de @p",
"@a lands on own @b":"@a cae en su campo @b",
"@a lands on mortgaged @b owned by @p":"@a cae en @b (hipotecado) de @p",
"@a buys @b":"@a compra @b",
"@b goes up for auction":"@b sale a remate",
"@b not sold at auction":"@b no se vendio en el remate",
"@a gets @b at auction for @m":"@a se queda con @b en remate por @m",
"@a aquires monopoly on @c board group":"@a completa el grupo @c",
"@a mortgages @b":"@a hipoteca @b",
"@a pays mortgage on @b":"@a levanta la hipoteca de @b",
"@a undoes mortgage action on  @b":"@a anula la hipoteca de @b",
"@a undoes mortgage payment on @b":"@a anula el pago de hipoteca de @b",
"@a charged @m interest on mortgaged property recieved":"@a paga @m de interes por hipoteca recibida",
"@a buys @hhouse@s on @b":"@a compra @hchacra@s en @b",
"@a sells @hhouse@s on @b":"@a vende @hchacra@s en @b",
"@a undoes @hhouse buy@s on @b":"@a anula compra de @hchacra@s en @b",
"@a undoes @hhouse sale@s on @b":"@a anula venta de @hchacra@s en @b",
"@a buys  hotel on @b":"@a compra estancia en @b",
"@a sells hotel on @b":"@a vende estancia en @b",
"@a undoes hotel buy on @b":"@a anula compra de estancia en @b",
"@a undoes hotel sale on @b":"@a anula venta de estancia en @b",
"@a pays @m to @p":"@a paga @m a @p",
"@a pays @m to Free Parking":"@a paga @m al Descanso",
"@a requests rent from @p":"@a le cobra alquiler a @p",
"@a must raise @m":"@a tiene que juntar @m",
"@a escapes rent on @b owned by @p":"@a se salva de pagar @b a @p",
"@a goes bankrupt":"@a se funde",
"@a wins the game with @m total assets!":"@a gana la partida con @m en total!",
"@a ties the game with @m total assets":"@a empata con @m en total",
"A deal is struck!":"Trato hecho!",
"@a gets @m in trade":"@a recibe @m en el trato",
"@a gives @m in trade":"@a da @m en el trato",
"@a gets @b from @p":"@a recibe @b de @p",
'@a gets "Jail Free" card (Comm) from @p':'@a recibe tarjeta "Libre" (Destino) de @p',
'@a gets "Jail Free" card (Chance) from @p':'@a recibe tarjeta "Libre" (Suerte) de @p',
"@a goes to jail for 3rd doubles roll":"@a va preso por 3 dobles seguidos",
"@a sent to jail from Free Parking Windfall":"@a va preso desde el Descanso",
"@a tries to roll out of jail":"@a tira para salir de la comisaria",
"@a released from jail on doubles roll":"@a sale de la comisaria con dobles",
"@a is fined $50 and released from jail":"@a paga $50 de multa y sale libre",
'@a gets out of jail with "Jail Free" card (Community Chest)':'@a sale libre con tarjeta de Destino',
'@a gets out of jail with "Jail Free" card (Chance)':'@a sale libre con tarjeta de Suerte',
"@a collects $200 salary":"@a cobra $200 en la Salida",
"@a collects @m bonus for landing on Go":"@a cobra @m extra en la Salida",
"@a chooses to pay 10%":"@a elige pagar el 10%",
"@a chooses to pay $200":"@a elige pagar $200",
"@a collects @m from Free Parking!":"@a cobra @m del Descanso!",
"@a gets @m in Free Parking Windfall!":"@a gana @m del pozo del Descanso!",
"@a rolls for Free Parking Windfall":"@a tira por el pozo del Descanso",
"Free Parking gets @m ante":"El Descanso recibe @m",
'"Xmas fund matures collect $100"':'"Vence su plazo fijo. Cobre $100"',
'"Bank error in your favor collect $200"':'"Error del banco a su favor. Cobre $200"',
'"Second prize in beauty contest collect $10"':'"Segundo premio en la Exposicion Rural. Cobre $10"',
'"Grand opera opening collect $50 from every player"':'"Gala en el Teatro Colon. Cobre $50 a cada jugador"',
'"Doctor\'s fee pay $50"':'"Pague $50 al medico"',
'"Pay hospital $100"':'"Pague $100 de sanatorio"',
'"Life insurance matures collect $100"':'"Seguro de vida. Cobre $100"',
'"You inherit $100"':'"Hereda $100 de una tia"',
'"Pay school tax of $150"':'"Pague $150 de cuota del colegio"',
'"Receive for services $25"':'"Cobre $25 por servicios"',
'"From sale of stock you get $45"':'"Vende novillos en Liniers. Cobre $45"',
'"Street repairs $40/house $115/Hotel"':'"Arreglo de alambrados $40/chacra $115/estancia"',
'"Income tax refund collect $20"':'"Devolucion de impuestos. Cobre $20"',
'"Advance to Illinois Ave"':'"Avance hasta Santa Fe Zona Norte"',
'"Bank pays dividend of $50"':'"El banco le paga $50 de dividendos"',
'"Your building and loan matures collect $150"':'"Buena cosecha! Cobre $150"',
'"Advance to St. Charles Place"':'"Avance hasta Salta Zona Sur"',
'"Elected chairman of the board pay each player $50"':'"Presidente del club: pague $50 a cada jugador"',
'"Go back 3 spaces"':'"Retroceda 3 casilleros"',
'"Pay poor tax of $15"':'"Multa por velocidad. Pague $15"',
'"Advance token to nearest railroad"':'"Avance hasta el ferrocarril mas cercano"',
'"House repairs $25/house $100/hotel"':'"Reparaciones $25/chacra $100/estancia"',
'"Take a ride on the reading."':'"Viaje por el F.C. Gral. Belgrano"',
'"Advance token to nearest utility"':'"Avance hasta la compania mas cercana"',
'"Advance token to board walk"':'"Avance hasta Buenos Aires Zona Norte"',
"Pay owner 10 times roll of dice":"Pague al dueno 10 veces los dados",
"Pay owner twice normal rent":"Pague al dueno el doble del alquiler",
}
TOKENS = {"Dog":"Dogo","Wheelbarrow":"Carretilla","Car":"Tractor","Ship":"Carreta","Shoe":"Alpargata","Hat":"Boina",
 "Iron":"Guitarra","Cannon":"Boleadoras","Thimble":"Mate","Horse":"Caballo"}
REASONS = {
"it is not a property.":"no es un campo.",
"you do not own it.":"no es suyo.",
"you are going bankrupt.":"se esta fundiendo.",
"the color group has buildings.":"el grupo tiene construcciones.",
"you do not have enough cash to pay the mortgage.":"le falta efectivo.",
'you are in jail and the "No unmortgaging" jail punishment game option is currently on.':'esta preso y las reglas lo impiden.',
'it is not your turn and the "Unmortgage only on turn" property game option is currently on.':'no es su turno y las reglas lo impiden.',
"it is already mortgaged.":"ya esta hipotecado.",
"it is not mortgaged.":"no esta hipotecado.",
"this activity is only active during a game.":"solo durante una partida.",
}
# Reemplazos in-place (largo <= original). Se rellenan con NUL.
INPLACE = {
"Community Chest":"Destino", "Chance":"Suerte",
'"Advance To Go"':'"Vaya a Salida"', '"Go To Jail"':'"Vaya preso"', '"Get Out Of Jail Free"':'"Sale de la carcel"',
"Game History":"Historial",
"\\qc Thank you for playing Monopoly Deluxe!":"\\qc Gracias por jugar al Estanciero!",
"Game Over":"Fin",
"you have %s with %s in total assets.":"%.0stermina con %s en total.",
"\n\\ql Congratulations ":"\n\\ql Felicitaciones ",
"! The Winners !":"! Ganadores !",
"! The Winner !":"! Ganador !",
" ! A Winner !":" ! Ganador !",
"! Time is Up !":"! Se acabo !",
"You may purchase this property or allow ":"Puede comprar este campo o dejar que ",
"You do not have enough cash to buy this property.  You can raise cash or allow ":"No tiene efectivo para comprar este campo. Puede juntar plata o dejar que ",
"this opportunity to pass.":"pase la oportunidad.",
"it to go up for auction.":"salga a remate.",
"Bankruptcy":"Quiebra",
"You may declare bankruptcy or you may attempt to avoid bankruptcy by increasing your assets through skillful trading":"Puede declararse en quiebra o tratar de evitarlo juntando plata con buenos negocios",
"You can not mortgage the currently highlighted board space because %s":"No puede hipotecar este casillero porque %s",
"You can not pay the mortgage on the currently highlighted board space because %s":"No puede levantar la hipoteca de este casillero porque %s",
"Human":"Usted", "Calculator":"Calculador", "XT Clone":"Clon XT", "Cash":"Caja",
"Liquid Assets":"Liquidez", "Available Assets":"Disponible", "Total Assets":"Patrimonio", "Monopolies":"Monopolios",
"You Are Here":"Esta aqui", "&Start":"&Jugar", "&Cancel":"&Anular", "Player Setup":"Jugadores", "Players":"Jugador",
"In Jail":"Preso", "&Rent Due":"&Cobrar", "Raise Cash":"Juntar $",
"{\\ul T}ake \\gs118":"{\\ul T}omo \\gs118", "{\\ul G}ive \\gs71\\tm1\\gs71":"{\\ul D}oy \\gs71\\tm1\\gs71",
"With %d House%s":"Con %d Chacra%s", "Houses cost $%d. each":"Chacras: $%d. c/u",
"Hotels, $%d. plus 4 houses":"Estancia: $%d. + 4 chacras",
"all properties in the color group already have hotels.":"todos los campos del grupo ya tienen estancia.",
"the houses to be turned in for a hotel are subject to auction":"las chacras que se cambian por la estancia van a remate",
"&Auction":"&Rematar", "%s\rPrice: %s":"%s\rValor: %s", "&Pass":"&Paso", "Income Tax":"Impuesto", "Property Auction":"Remate de campo", "House Auction":"Remate chacra", "Hotel Auction":"Remate estan.",
"&Begin":"&Dale", "&Pause":"&Pausa", "&Resume":"&Sigue", "&No Sale":"&No va",
"Mortgage Info":"Hipoteca", "Pay Mortgage Info":"Levantar hipoteca",
"Takes Victory Lap\n (Applause)":"Vuelta olimpica\n (Aplausos)",
}

def cstrings(d, a, b):
    out=[]; i=a
    while i<b:
        j=d.index(b'\0',i)
        out.append((i, d[i:j])); i=j+1
    return out

def find_far_ptrs(d, targets, ranges):
    res=collections.defaultdict(list)
    for a,b in ranges:
        for i in range(a,b-3):
            off,seg=struct.unpack_from('<HH',d,i)
            lin=H+seg*16+off
            if lin in targets: res[lin].append((i,seg))
    return res

def repack(d, a, b, mapping, ptr_ranges, extra=None):
    """Re-escribe las cadenas en [a,b) segun mapping (texto viejo->nuevo) y actualiza punteros far."""
    strs=cstrings(d,a,b)
    starts={s for s,_ in strs}
    ptrs=find_far_ptrs(d, set(range(a,b)), ptr_ranges)
    blob=bytearray(); newpos={}
    for s,t in strs:
        txt=t.decode('latin1')
        new=mapping.get(txt, txt) if not isinstance(mapping,list) else None
        newpos[s]=a+len(blob)
        blob+=new.encode('latin1')+b'\0'
    for oldtgt, txt in (extra or {}).items():
        newpos[oldtgt]=a+len(blob); blob+=txt.encode('latin1')+b'\0'
    if len(blob)>b-a: raise SystemExit('No entra: %d > %d en %d' % (len(blob), b-a, a))
    blob+=b'\0'*(b-a-len(blob))
    d[a:b]=blob
    nul=a+len(blob)-1
    for tgt, lst in ptrs.items():
        if tgt in newpos: nt=newpos[tgt]
        else:
            # puntero al medio de una cadena (p.ej. cadena vacia) -> apuntar a un NUL
            nt=nul
        for loc,seg in lst:
            off=nt-H-seg*16
            assert 0<=off<0x10000
            struct.pack_into('<H',d,loc,off)
    return len(blob)

def inplace(d, old, new, region=(H, 297984)):
    ob=old.encode('latin1')+b'\0'
    i=d.find(b'\0'+ob, region[0]-1, region[1])
    if i<0: raise SystemExit('no encontrado: '+old)
    i+=1
    nb=new.encode('latin1')
    if len(nb)>len(old): raise SystemExit('largo: '+new)
    d[i:i+len(ob)]=nb+b'\0'*(len(ob)-len(nb))

# Cadenas que no entran en su lugar: se escriben en un espacio libre (lo que sobra de un
# texto largo ya traducido mas corto) y se actualizan sus punteros far.
TAXMSG_OLD = ("\\sa5 \\gs%d \\r %s\\n\\qj Uncle Sam has kindly given you the choice of paying either a "
              "$200 flat tax or 10%% of your total worth (total assets).\n Which will it be?")
TAXMSG_NEW = "\\sa5 \\gs%d \\r %s\\n\\qj Puede pagar $200 fijos o el 10%% de todo lo que tiene.\n Que prefiere?"
RELOC = {"&Yeah!": "&Ahijuna!", "&Darn!": "&Pucha!", "&Buy It": "&Comprar", "Buy": "Compra",
         "first": "primer", "second": "segundo"}    # "Es su %s intento de salir"
SAMELEN = {b"the Bank\0": b"el Banco\0"}      # sin NUL antes (no la encuentra inplace)


def relocate(d, mapping, arena):
    a, b = arena
    targets = {}
    for old in mapping:
        i = d.find(b'\0' + old.encode('latin1') + b'\0', H, len(d))
        assert i > 0, old
        targets[i + 1] = old
    ptrs = find_far_ptrs(d, set(targets), [(H, len(d))])
    # solo punteros de verdad: el segmento tiene entrada en la tabla de relocacion del MZ
    n, hdr, rel = struct.unpack_from('<H', d, 6)[0], struct.unpack_from('<H', d, 8)[0] * 16, struct.unpack_from('<H', d, 0x18)[0]
    R = {hdr + struct.unpack_from('<H', d, rel + 4 * i + 2)[0] * 16 + struct.unpack_from('<H', d, rel + 4 * i)[0]
         for i in range(n)}
    ptrs = {k: [(loc, seg) for loc, seg in v if loc + 2 in R] for k, v in ptrs.items()}
    pos = a
    for lin, old in targets.items():
        nb = mapping[old].encode('latin1') + b'\0'
        if not ptrs.get(lin):
            print('  (sin punteros far, queda igual):', old); continue
        assert pos + len(nb) <= b, 'no entra en el espacio libre'
        d[pos:pos + len(nb)] = nb
        for loc, seg in ptrs[lin]:
            off = pos - H - seg * 16
            if not 0 <= off < 0x10000:            # otro segmento (la palabra ya tiene relocacion)
                seg, off = (pos - H) // 16, (pos - H) % 16
                struct.pack_into('<H', d, loc + 2, seg)
            struct.pack_into('<H', d, loc, off)
        pos += len(nb)


def patch(src, dst):
    d=bytearray(open(src,'rb').read())
    # 1) Nombres de casillas + grupos (punteros en tabla de casillas y de grupos)
    a,b=239516,240477
    strs=cstrings(d,a,b)
    old=[t.decode() for _,t in strs]
    assert old[0]=='Go' and old[33]=='Boardwalk', old[:3]
    names=[n for n in NAMES if n not in ('Destino','Suerte')]
    mp=dict(zip(old[:34], names))
    grp_old=['Purple','Light Blue','Magenta','Orange','Red','Yellow','Green','Utilities','Railroads']
    grp_new=GROUPS[:7]+GROUPS[8:]
    mp.update(dict(zip(grp_old, grp_new)))
    mp.update(REASONS)
    n=repack(d,a,b,mp,[(238176,239516)],extra={240006:GROUPS[7]})
    print('nombres ok')
    # 2) Mensajes del historial y tarjetas
    n=repack(d,248831,251267,LOG,[(243040,243460)])
    print('mensajes ok')
    # 3) In-place
    for o,n in INPLACE.items():
        if n is None: continue
        inplace(d,o,n)
    # avisos de ayuda del menu
    from help_es import HELP
    for o,n in HELP.items(): inplace(d,o,n)
    # el resto de los textos (todas las apariciones)
    from textos_es import TEXTOS, EXACTOS
    for o, n in EXACTOS.items():
        ob = o.encode('latin1') + b'\0'; nb = n.encode('latin1')
        assert len(nb) <= len(o), n
        i = d.find(ob, H); assert i > 0, o
        d[i:i + len(o)] = nb + b'\0' * (len(o) - len(nb))
    for o, n in TEXTOS.items():
        ob = b'\0' + o.encode('latin1') + b'\0'; nb = n.encode('latin1')
        assert len(nb) <= len(o), n
        i = d.find(ob, H); assert i > 0, o
        while i > 0:
            d[i + 1:i + 1 + len(o)] = nb + b'\0' * (len(o) - len(nb))
            i = d.find(ob, i + 1)
    # impuesto: texto mas corto; lo que sobra queda libre para las cadenas reubicadas
    i = d.find(b'\0' + TAXMSG_OLD.encode('latin1') + b'\0') + 1
    assert i > 0
    nb = TAXMSG_NEW.encode('latin1') + b'\0'
    end = i + len(TAXMSG_OLD) + 1
    d[i:end] = nb + b'\0' * (end - i - len(nb))
    relocate(d, RELOC, (i + len(nb), end - 1))
    for o, n in SAMELEN.items():
        j = d.find(o, H); assert j > 0 and len(o) == len(n); d[j:j + len(n)] = n
    # nombres de fichas (registros de tamano fijo)
    for old,new in TOKENS.items():
        i=d.find(old.encode()+b'\0',231300,232200)
        assert i>0, old
        d[i:i+12]=new.encode().ljust(12,b'\0')
    # codigo: dos rellenos fijos con color 6 (crema) en el centro del tablero.
    # Se mantienen (borran la ficha elegida y los dados) pero con el color del fondo nuevo:
    #   mov byte [color],6 ; fillrect(80,80,40,32)   -> lugar de la ficha: azul (12)
    #   mov byte [color],6 ; fillrect(334,253,18,30) -> al empezar cada tirada: rojo (9)
    for o, col in ((315135, 12), (74268, 9)):
        assert bytes(d[o:o + 4]) == b'\x26\xc6\x07\x06' and bytes(d[o + 25:o + 30]) == b'\x26\xff\x1e\xbc\x00'
        d[o + 3] = col
    open(dst,'wb').write(d)

if __name__=='__main__':
    patch(sys.argv[1], sys.argv[2])
