"""Avisos de ayuda del menu ("... Info") en castellano. Se reemplazan en el mismo lugar del EXE."""
HELP = {
 'Game History Info': 'Historial',
 'Game history has been written to a text file.': 'Se guardo el historial en un archivo de texto',
 'Buy/Unsell Info': 'Comprar',
 'You can not take a building on the currently highlighted board space because %s':
     'No se puede poner una chacra en el casillero marcado porque %s',
 'Sell/Unbuy Info': 'Vender',
 'Auction Info': 'Remate',
 'The "Auction" menu item brings the "Auction" form to the front when that form is open.':
     'El item "Remate" del menu trae al frente la ventana de remate si esta abierta.',
 'Trading Info': 'Negociar',
 'Building Escrow Resolution': 'Operacion de chacras',
 'Close Escrow Info': 'Cerrar operacion',
 'The "Close Escrow" menu item brings the "Building Escrow Resolution" dialog to the front when that dialog is open.\n'
 'If not open and buildings have been bought or sold then it opens the dialog so you can finalize building sales/purchases.\n'
 'Normaly, building activity is finalized by clicking on the dice.':
     'El item "Cerrar operacion" del menu trae al frente la ventana "Operacion de chacras" si esta abierta.\n'
     'Si no esta abierta y se compraron o vendieron chacras, la abre para que termines la operacion.\n'
     'Normalmente la operacion se cierra haciendo clic en los dados.',
 'Buy Info': 'Comprar',
 'The "Buy" menu item brings the "Buy" dialog to the front when that dialog is open.':
     'El item "Comprar" del menu trae al frente la ventana de compra si esta abierta.',
 'Free Parking Info': 'Descanso',
 'The "Free Parking" menu item brings the "Free Parking" dialog to the front when that dialog is open.\n'
 'If it is not open and there is money on free parking then it opens the dialog window so you can see how much money there is.':
     'El item "Descanso" del menu trae al frente la ventana del Descanso si esta abierta.\n'
     'Si no esta abierta y hay plata en el Descanso, la abre para que veas cuanta plata hay.',
 'Save Game Info': 'Guardar',
 'Your game has been saved.': 'Se guardo la partida.',
 'Jail Info': 'Comisaria',
 'The "Jail" menu item brings the "Get Out Of Jail" dialog to the front when that dialog is open.\n'
 'If not open then opens it for player in jail with following precedence if more than one player in jail:\n'
 '\\t Player displayed on file card.\n\\t Player whose next turn comes last.\n':
     'El item "Comisaria" del menu trae al frente la ventana "Salir de la comisaria" si esta abierta.\n'
     'Si no, la abre para el jugador preso. Si hay mas de uno, en este orden:\n'
     '\\t Jugador que muestra la ficha.\n\\t Jugador que juega ultimo.\n',
 'Show Owners Info': 'Duenos',
 'During a game, this option will mark owned properties on the board with the token of the owning player. '
 'Clicking on the dice or reselecting this option will remove the token markers.':
     'Durante la partida marca cada campo comprado con la ficha de su dueno. '
     'Para sacar las marcas, hace clic en los dados o volve a elegir esta opcion.',
}
if __name__ == '__main__':
    for o, n in HELP.items(): print(len(o), len(n), 'OK' if len(n) <= len(o) else 'LARGO', n[:40])
