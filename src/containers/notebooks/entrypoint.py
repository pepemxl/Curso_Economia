# -*- coding: utf-8 -*-
"""Prepara la carpeta de práctica y arranca JupyterLab.

* Copia a /home/curso/practica los notebooks que todavía no estén ahí. Nunca
  sobrescribe uno existente: es el trabajo del alumno. Para recuperar el
  original basta con borrar la copia y reiniciar el contenedor.
* La carpeta _comun/ (utilidades y respuestas esperadas) se actualiza siempre,
  porque el alumno no la edita y debe ir a la par de los notebooks.
"""
import os
import shutil
import sys
from pathlib import Path

ORIGEN = Path('/opt/curso/notebooks')
DESTINO = Path('/home/curso/practica')


def sincronizar():
    if not ORIGEN.is_dir():
        print(f'Aviso: no está montado {ORIGEN}; se abre {DESTINO} tal cual.', flush=True)
        return
    nuevos = 0
    for origen in ORIGEN.rglob('*'):
        if origen.is_dir() or '__pycache__' in origen.parts or '.ipynb_checkpoints' in origen.parts:
            continue
        rel = origen.relative_to(ORIGEN)
        destino = DESTINO / rel
        comun = rel.parts[0] == '_comun'
        if destino.exists() and not comun:
            continue
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(origen, destino)
        nuevos += not comun
    print(f'Carpeta de práctica lista ({nuevos} notebook(s) copiados por primera vez).', flush=True)


def main():
    sincronizar()
    puerto = os.environ.get('PUERTO', '8888')
    print(f'\n  Abre http://localhost:{puerto}/lab en tu navegador.\n', flush=True)
    os.execvp('jupyter', [
        'jupyter', 'lab',
        '--ip=0.0.0.0', '--port=8888', '--no-browser',
        # Sin token: el puerto sólo se publica en 127.0.0.1 del anfitrión
        # (ver Makefile y docker-compose.yml). No lo expongas a la red.
        '--IdentityProvider.token=', '--ServerApp.password=',
        f'--ServerApp.root_dir={DESTINO}',
        '--LabApp.default_url=/lab/tree/00_inicio.ipynb',
        *sys.argv[1:],
    ])


if __name__ == '__main__':
    main()
