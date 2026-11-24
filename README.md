# Estanciero — mod de Monopoly Deluxe (DOS)

Mod del Monopoly Deluxe (Virgin, 1992) con la temática del Estanciero argentino.

## Armar el juego
El repositorio no incluye los archivos del juego original: el build los lee de una copia de Monopoly Deluxe
y genera la carpeta `ESTANCIE/` (ignorada por git).

```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
MONOPOLY_DIR=/ruta/a/MONOPOLY .venv/bin/python tools/build.py
```

- `MONOPOLY_DIR`: carpeta del Monopoly Deluxe original (no se modifica). Si no se define, se usa `MONOPOLY/` dentro del repo.
- El build también deja `tablero_estanciero.png` para mirar.
- No compila si hay un DOSBox jugando con `ESTANCIE/` (el juego relee tarjetas y sonidos durante la partida).

## Recursos (assets/)
Material ya terminado, que el build mete en el juego tal cual (`tools/recursos.py`):
- `animaciones/NNN.png`: cuadros de MPANIMFP redibujados (presentación, tirada, semáforo, cárcel, patrullero,
  mendigo y tarjetas), en la paleta del juego. A las tarjetas el texto se lo escribe `cards.py`.
- `fichas/EE_nombre.png`: los 24 cuadros de cada ficha nueva (filas: derecha, espalda, izquierda, frente; índice
  255 transparente); sus íconos salen de ahí. `fichas/usted.png`: el ícono del jugador humano.
- `casas/`: chacras y estancias del tablero (mismo tamaño que las casas y hoteles originales).
- `sonidos/efecto_NN.wav`: efectos de MPSNDFP reemplazados (mono, 8 bits, a la frecuencia del original).
- `musica/tema_N.xmi`: el tema de la intro ("A Don Ata") en sus 4 versiones (PC speaker, AdLib, SB, MT-32).

## Jugar
`./jugar.sh` (DOSBox-X) o, dentro de DOS, `ESTANCIE.BAT` en la carpeta `ESTANCIE/` (sonido por PC speaker).
Botón **derecho** del mouse muestra la barra de menús (Juego, Decisión, Opciones, Dueños).

## Qué cambia
- Tablero: provincias por zonas (Formosa … Buenos Aires), F.C. Belgrano/San Martín/Urquiza/Mitre,
  Compañía Petrolera y Bodega (íconos nuevos), Salida, Comisaría, Descanso, Impuestos.
- Centro hexagonal rojo sobre trama azul con el logo "Estanciero" en cursiva; mazos rotados.
- Las capas de sprites de cada casilla (íconos/nombres) también se regeneran.
- Tarjetas Suerte/Destino redibujadas en castellano; historial, diálogos, ayudas, menús y fichas traducidos.
- El Sr. Monopoly pasa a ser gaucho: boina y bigote negro (conversión automática de ~160 cuadros).
- Presentación, tirada de dados y escenas (semáforo, cárcel, patrullero, mendigo) redibujadas con el gaucho.
- Fichas nuevas: dogo, carretilla, tractor, carreta, alpargata, boina, guitarra, boleadoras y mate (el caballo
  queda); ícono de "Usted" con el gaucho. Chacras y estancias en lugar de casas y hoteles (tablero y animación).
- Voces y efectos nuevos (remate, ¡Ahijuna!, ¡La pucha!, guitarra, boleadoras, vino).
- Música: "A Don Ata" (melodía sola para PC speaker, guitarra en AdLib; arreglo completo para AdLib/SB/MT-32).

## Herramientas (tools/)
- `build.py`: arma todo el mod.
- `fpf.py` (archivos .FPF, LZSS), `scr.py`/`make_board.py`/`board.py`/`center.py`/`font35.py` (tablero),
  `spr.py`/`layers.py` (sprites de casillas).
- `anim.py`/`fix_anim.py`/`cards.py`/`gaucho.py`/`tio_sam.py` (animaciones), `carteles.py` (carteles "SE VENDE"),
  `recursos.py` (carga lo de `assets/`), `patch_exe.py`/`textos_es.py`/`help_es.py`/`ini_es.py` (textos del EXE y del INI).
- `export_monopoly.py`, `export_fichas.py`, `export_sonidos.py`: exportan del juego original los sprites del
  Sr. Monopoly, las fichas/casas y los efectos de sonido (material para redibujar o reemplazar).
- Pruebas en DOSBox-X: `run_test*.sh`, `record.sh` (video) + `shot/` (TSR de capturas), `keys.py`/`mouse.py` (entrada simulada),
  `raw2png.py` (capturas a PNG).
