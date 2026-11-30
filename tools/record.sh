#!/bin/bash
# Graba un video (con sonido) del juego en DOSBox-X, opcionalmente mandando teclas.
# uso: record.sh <segundos> <salida.avi> [seg:tecla ...]     (teclas: ver keys.py)
# MIDI=ADLIB.ADV para AdLib + Sound Blaster (por defecto PC speaker). Los efectos van por DigPak (SBLASTER.COM):
# con SBDIG.ADV el juego no toca los sonidos de las fichas mientras caminan. MOUSE="seg:x,y,c ..." (ver mouse.py).
# GAME=carpeta para grabar otra copia del juego (p.ej. el original). CYCLES=12000 para fijar la velocidad.
# Para empezar una partida: F5, clic en dos fichas y en Jugar, p.ej.
#   MOUSE="41:600,145,c 4:555,185,c 4:595,295,c" record.sh 120 x.avi 38:f5 15:f6 8:enter
SECS="$1"; OUTF="$2"; shift 2
H="$(cd "$(dirname "$0")" && pwd)"
TD="${TMPDIR:-/tmp}/estanciero_rec"; CAP="$TD.cap"
rm -rf "$TD" "$CAP"; mkdir -p "$CAP"; cp -R "${GAME:-$H/../ESTANCIE}" "$TD"; cp "$H/shot/SHOT.COM" "$TD/SHOT.COM"
[ $# -gt 0 ] && "$H/../.venv/bin/python" "$H/keys.py" "$TD/KEYS.BIN" "$@"
[ -n "$MOUSE" ] && "$H/../.venv/bin/python" "$H/mouse.py" "$TD/MOUSE.BIN" $MOUSE
printf "KeyEvent    '<F5>'              NewGame\r\nKeyEvent    '<F6>'              Roll\r\n" >> "$TD/MP.INI"
MIDI="${MIDI:-PCSPKR.ADV}"; DIGI="${DIGI:-IBM1BIT.COM}"; [ "$MIDI" != PCSPKR.ADV ] && [ "$DIGI" = IBM1BIT.COM ] && DIGI=SBLASTER.COM
dosbox-x -fastlaunch -nogui -nomenu -time-limit "$SECS" -set "cpu cycles=${CYCLES:-max}" -set "dosbox captures=$CAP" \
  -c "mount c $TD" -c "c:" -c "shot" -c "dx-capture /V /A mp DIGI=$DIGI MIDI=$MIDI SCORE=0" > "$TD/dbx.log" 2>&1
# el ultimo .avi es el del modo grafico del juego
cp "$(ls -S "$CAP"/*.avi | head -1)" "$OUTF" && echo "$OUTF"
