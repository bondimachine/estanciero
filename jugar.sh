#!/bin/bash
# Lanza el Estanciero (mod de Monopoly Deluxe) en DOSBox-X
D="$(cd "$(dirname "$0")" && pwd)/ESTANCIE"
exec dosbox-x -fastlaunch -set "cpu cycles=max" -c "mount c \"$D\"" -c "c:" -c "estancie"
