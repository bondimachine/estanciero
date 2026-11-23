#!/bin/bash
# uso: run_test.sh <dir_juego> <segundos> [seg:tecla ...]
SRC="$1"; SECS="$2"; shift 2
TD="${TMPDIR:-/tmp}/estanciero_test"
H="$(cd "$(dirname "$0")" && pwd)"
rm -rf "$TD"; cp -R "$SRC" "$TD"; cp "$H/shot/SHOTF.COM" "$TD/SHOT.COM"
[ -n "$MOUSE" ] && python3 "$H/mouse.py" "$TD/MOUSE.BIN" $MOUSE
[ $# -gt 0 ] && python3 "$H/keys.py" "$TD/KEYS.BIN" "$@"
grep -q "NewGame *$" "$TD/MP.INI.x" 2>/dev/null || printf "KeyEvent    '<F5>'              NewGame\r\nKeyEvent    '<F6>'              Roll\r\nKeyEvent    '<F7>'              BuyToFront\r\n" >> "$TD/MP.INI"
dosbox-x -fastlaunch -nogui -nomenu -time-limit "$SECS" -set "cpu cycles=max" \
  -c "mount c $TD" -c "c:" -c "shot" -c "mp DIGI=IBM1BIT.COM MIDI=PCSPKR.ADV SCORE=0" > "$TD/dbx.log" 2>&1
"$H/../.venv/bin/python" "$H/raw2png.py" "$TD"
ls "$TD"/SHOT*.png | wc -l
