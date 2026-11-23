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
- Tema de la intro: por defecto "A Don Ata" (`music/a_don_ata.mid`, primera parte). Otro MIDI: `THEME=/ruta/tema.mid`.
- El build también deja `tablero_estanciero.png` y `tema_estanciero.mid` para mirar/escuchar.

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
- Presentación redibujada (`assets/gaucho_intro_gemini.jpeg`): sale el mate, el gaucho y baila con el mate.
- Música: "A Don Ata" convertida a XMIDI (melodía sola para PC speaker, guitarra en AdLib; arreglo
  completo para AdLib/SB/MT-32).

## Herramientas (tools/)
- `build.py`: arma todo el mod.
- `fpf.py` (archivos .FPF, LZSS), `scr.py`/`make_board.py`/`board.py`/`center.py`/`font35.py` (tablero),
  `spr.py`/`layers.py` (sprites de casillas).
- `anim.py`/`fix_anim.py`/`cards.py`/`gaucho.py`/`intro_gemini.py` (animaciones),
  `patch_exe.py`/`help_es.py`/`ini_es.py` (textos del EXE y del INI).
- `midi_theme.py`/`xmi.py` (música: MIDI -> XMIDI para el juego).
- `export_monopoly.py`: exporta los sprites del Sr. Monopoly original como PNG transparentes.
- Pruebas en DOSBox-X: `run_test*.sh` + `shot/` (TSR de capturas), `keys.py`/`mouse.py` (entrada simulada),
  `raw2png.py` (capturas a PNG).
