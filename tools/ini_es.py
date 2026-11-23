# Traduccion de los menues de MP.INI (texto entre comillas de la seccion [MENU]).
# Los items de hipoteca/construccion comparten evento y el juego los distingue por texto: se dejan igual.
T = {
 "&Game":"&Juego", "&New Game":"&Nueva partida", "&Save Game":"&Guardar partida", "&Load Game":"&Cargar partida",
 "&About...":"&Acerca de...", "&Quit":"&Salir",
 "&Decision":"&Decision", "&Buy...":"&Comprar...", "&Close Escrow":"Cerrar &operacion", "&Auction...":"&Remate...",
 "&Trade...":"&Negociar...", "&Jail...":"&Comisaria...", "&Free Parking...":"&Descanso...",
 "&Options":"&Opciones", "&Animation...":"&Animacion...", "&Rules...":"&Reglas...", "&Sound":"&Sonido",
 "&Auction":"&Remate", "&Cards":"&Tarjetas", "&Dice":"&Dados", "&Intro":"&Intro", "&Miscellaneous":"&Varios",
 "&Property":"&Campos", "&RentEscape":"&Zafar alquiler", "&Tokens":"&Fichas", "&Winning":"&Victoria",
 "All O&ff":"&Apagar todo", "All O&n":"&Encender todo", "Pla&y Theme":"Tocar &tema",
 "&Program":"&Programa", "&Auto Dice Passing":"Pasar &dados solo", "&Computers Roll":"&Compus tiran",
 "&Fast Computers":"Compus &rapidas", "&Setup Mode":"&Modo armado", "&Wrap History Text":"&Ajustar historial",
 "&Board Appearance":"&Tablero", "&Prices":"&Precios", "&Text":"&Textos", "Save as &Default":"&Guardar opciones",
 "&Owners":"&Duenos", "&Show Tokens":"&Ver fichas",
}
def translate(data):
    s = data.decode('latin1')
    for k, v in T.items(): s = s.replace('"%s"' % k, '"%s"' % v)
    return s.encode('latin1')
