"""Ubicacion del Monopoly Deluxe original: $MONOPOLY_DIR o, si no esta, ./MONOPOLY en el repo."""
import os, sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def monopoly_dir():
    d = os.environ.get('MONOPOLY_DIR') or os.path.join(ROOT, 'MONOPOLY')
    if not os.path.isfile(os.path.join(d, 'MP.EXE')):
        sys.exit('No encuentro el Monopoly Deluxe original en %r: defini MONOPOLY_DIR '
                 '(carpeta con MP.EXE y los .FPF) o copialo a MONOPOLY/ en el repo.' % d)
    return d
