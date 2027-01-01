# -*- coding: utf-8 -*-
"""Genera los notebooks de práctica (`notebooks/`) desde sus fuentes `.py`.

Fuentes: `src/notebooks/inicio.py` y `src/notebooks/nivel_0N/semana_NN.py`, en
formato "percent" (celdas separadas por `# %%`):

    # %% [markdown]
    \"\"\"
    ## Texto en Markdown, con $LaTeX$
    \"\"\"

    # %%
    código de ejemplo

    # %% [solucion]
    código de la solución de un ejercicio

En el notebook del alumno, una celda `[solucion]` se convierte en un bloque
plegable "Ver solución" con el código. Para obtener las respuestas esperadas,
este script ejecuta una versión del notebook donde las soluciones son código:
cada `comprobar(clave, valor)` registra su valor en `notebooks/_comun/respuestas.json`.
Así las respuestas salen siempre de las soluciones y nunca se escriben a mano.

Uso:
    python src/notebooks/construir.py            # genera notebooks/ y respuestas.json
    python src/notebooks/construir.py --check    # verifica que todo esté al día y se ejecute
    python src/notebooks/construir.py --solo semana_01 semana_02   # sólo esas semanas (para escribir)

`--check` falla si un .ipynb o respuestas.json no coincide con sus fuentes, si una
solución no pasa su propio `comprobar`, o si el notebook del alumno (con los
ejercicios sin resolver) lanza algún error al ejecutarse de principio a fin.
"""
import argparse
import json
import math
import os
import re
import shutil
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

RAIZ = Path(__file__).resolve().parents[2]
FUENTES = RAIZ / 'src' / 'notebooks'
DESTINO = RAIZ / 'notebooks'
COMUN = DESTINO / '_comun'
RESPUESTAS = COMUN / 'respuestas.json'

MARCA = re.compile(r'^# %%(?: \[(\w+)\])?\s*$')
TIPOS = {None: 'code', 'markdown': 'markdown', 'solucion': 'solucion'}

PREPARACION = """\
# Preparación: utilidades del curso y estilo de los gráficos
import sys
sys.path.insert(0, '..')

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from _comun.practica import comprobar, estilo, limpiar, dinero, pct

estilo()"""


# ----------------------------------------------------------------------------
# Lectura de las fuentes
# ----------------------------------------------------------------------------

def leer_celdas(ruta):
    """Devuelve [(tipo, texto)] de un archivo en formato percent."""
    celdas, tipo, lineas = [], None, None
    for n, linea in enumerate(ruta.read_text(encoding='utf-8').splitlines(), 1):
        m = MARCA.match(linea)
        if m:
            if lineas is not None:
                celdas.append((tipo, lineas))
            if m.group(1) not in TIPOS:
                sys.exit(f'{ruta}:{n}: tipo de celda desconocido [{m.group(1)}]')
            tipo, lineas = TIPOS[m.group(1)], []
        elif lineas is not None:
            lineas.append(linea)
        elif linea.strip() and not linea.startswith('#'):
            sys.exit(f'{ruta}:{n}: hay código antes de la primera celda')
    if lineas is not None:
        celdas.append((tipo, lineas))

    salida = []
    for tipo, lineas in celdas:
        texto = '\n'.join(lineas).strip('\n')
        if tipo == 'markdown':
            m = re.fullmatch(r'r?"""\n?(.*?)\n?"""', texto.strip(), re.S)
            if not m:
                sys.exit(f'{ruta}: una celda markdown debe ser un único bloque """...""":\n{texto[:200]}')
            texto = m.group(1).strip('\n')
        if texto.strip():
            salida.append((tipo, texto))
    return salida


def titulo(celdas):
    for tipo, texto in celdas:
        if tipo == 'markdown':
            m = re.search(r'^# (.+)$', texto, re.M)
            if m:
                return m.group(1).strip()
    return ''


def es_inicio(rel):
    return rel.parent == Path('.')


def prefijo(fuente):
    """Las claves de los ejercicios de semana_07 empiezan por 's07.'."""
    return 's' + fuente.stem.split('_')[-1] + '.'


def fuentes(solo=None):
    """[(ruta_fuente, ruta_relativa_ipynb)] en orden."""
    lista = [(FUENTES / 'inicio.py', Path('00_inicio.ipynb'))]
    for f in sorted(FUENTES.glob('nivel_*/semana_*.py')):
        lista.append((f, f.relative_to(FUENTES).with_suffix('.ipynb')))
    if solo:
        lista = [x for x in lista if x[0].stem in solo or x[0].parent.name in solo]
    return lista


# ----------------------------------------------------------------------------
# Construcción de notebooks
# ----------------------------------------------------------------------------

def plegable(codigo):
    return ('<details>\n<summary><b>Ver solución</b></summary>\n\n'
            f'```python\n{codigo}\n```\n\n</details>')


def armar(celdas, modo, preparar=True):
    """modo 'alumno': soluciones plegadas. modo 'solucion': soluciones como código."""
    nb = nbformat.v4.new_notebook()
    nb.metadata = {
        'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
        'language_info': {'name': 'python'},
    }
    insertada = not preparar
    for tipo, texto in celdas:
        if tipo == 'markdown':
            nb.cells.append(nbformat.v4.new_markdown_cell(texto))
        elif tipo == 'code':
            nb.cells.append(nbformat.v4.new_code_cell(texto))
        elif modo == 'alumno':
            nb.cells.append(nbformat.v4.new_markdown_cell(plegable(texto)))
        else:
            # La solución va ANTES de la celda que llama a comprobar(), como si
            # el alumno la hubiera escrito en la celda del ejercicio.
            pos = len(nb.cells)
            for i in range(len(nb.cells) - 1, -1, -1):
                if nb.cells[i].cell_type == 'code' and 'comprobar(' in nb.cells[i].source:
                    pos = i
                    break
            nb.cells.insert(pos, nbformat.v4.new_code_cell(texto))
        if not insertada and tipo == 'markdown':
            nb.cells.append(nbformat.v4.new_code_cell(PREPARACION))
            insertada = True
    for i, celda in enumerate(nb.cells):
        celda.id = f'c{i:03d}'          # ids estables: el build es reproducible
    return nb


def indice(lista):
    """Celda con la lista de notebooks, para 00_inicio."""
    lineas, nivel = [], None
    nombres = {
        'nivel_01': 'Nivel 1: Fundamentos Económicos y Contables',
        'nivel_02': 'Nivel 2: Herramientas Cuantitativas y Modelación',
        'nivel_03': 'Nivel 3: Finanzas Corporativas y Mercados',
        'nivel_04': 'Nivel 4: Gestión de Riesgo, Banca y Especialización',
    }
    for fuente, rel in lista[1:]:
        if rel.parent.name != nivel:
            nivel = rel.parent.name
            lineas.append(f'\n### {nombres.get(nivel, nivel)}\n')
        lineas.append(f'* [{titulo(leer_celdas(fuente))}]({rel.as_posix()})')
    return '## Índice de notebooks\n' + '\n'.join(lineas)


def casi_iguales(a, b):
    if isinstance(a, float) or isinstance(b, float):
        return (isinstance(a, (int, float)) and isinstance(b, (int, float))
                and math.isclose(a, b, rel_tol=1e-9, abs_tol=1e-9))
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(casi_iguales(x, y) for x, y in zip(a, b))
    if isinstance(a, dict) and isinstance(b, dict):
        return a.keys() == b.keys() and all(casi_iguales(a[k], b[k]) for k in a)
    return a == b


def texto_nb(nb):
    return nbformat.writes(nb) + '\n'


# ----------------------------------------------------------------------------
# Ejecución
# ----------------------------------------------------------------------------

def preparar_temporal(tmp):
    """Replica la estructura de notebooks/ (sin los .ipynb) en un directorio temporal."""
    shutil.copytree(COMUN, tmp / '_comun', ignore=shutil.ignore_patterns('__pycache__'))
    for nivel in {p.parent.name for p in FUENTES.glob('nivel_*/semana_*.py')}:
        (tmp / nivel).mkdir(exist_ok=True)


def ejecutar(nb, carpeta, entorno):
    """Ejecuta un notebook en `carpeta`; `entorno` llega sólo a su kernel."""
    cliente = NotebookClient(nb, timeout=300, kernel_name='python3',
                             resources={'metadata': {'path': str(carpeta)}})
    cliente.execute(env={**os.environ, **entorno})


def correr(trabajos, hilos):
    """trabajos: [(nombre, función)]; devuelve [(nombre, error o None)]."""
    def uno(trabajo):
        nombre, f = trabajo
        t0 = time.time()
        try:
            f()
            print(f'  ok  {nombre} ({time.time() - t0:.1f} s)', flush=True)
            return nombre, None
        except CellExecutionError as e:
            print(f'  ERR {nombre}', flush=True)
            return nombre, str(e)[:3000]
        except Exception as e:  # noqa: BLE001 - se reporta y se sigue con los demás
            print(f'  ERR {nombre}: {e}', flush=True)
            return nombre, repr(e)
    with ThreadPoolExecutor(max_workers=hilos) as pool:
        return list(pool.map(uno, trabajos))


def registrar(lista, tmp, hilos):
    """Ejecuta las soluciones y devuelve {clave: respuesta} de todos los ejercicios."""
    trabajos = []
    for fuente, rel in lista:
        nb = armar(leer_celdas(fuente), 'solucion', preparar=not es_inicio(rel))
        reg = tmp / f'registro_{fuente.stem}.json'
        trabajos.append((rel.as_posix(),
                         lambda nb=nb, rel=rel, reg=reg: ejecutar(nb, tmp / rel.parent, {'CURSO_REGISTRAR': str(reg)})))
    errores = [(n, e) for n, e in correr(trabajos, hilos) if e]
    if errores:
        for n, e in errores:
            print(f'\n=== {n} (soluciones) ===\n{e}')
        sys.exit(f'\n{len(errores)} notebook(s) fallaron al ejecutar sus soluciones.')

    todas, origen = {}, {}
    for fuente, rel in lista:
        reg = tmp / f'registro_{fuente.stem}.json'
        registradas = json.loads(reg.read_text(encoding='utf-8')) if reg.exists() else {}
        llamadas = set(re.findall(r"""comprobar\(\s*['"]([^'"]+)['"]""", fuente.read_text(encoding='utf-8')))
        if llamadas != set(registradas):
            sys.exit(f'{rel}: ejercicios sin solución que los registre: {sorted(llamadas - set(registradas))}')
        for clave, valor in registradas.items():
            if not clave.startswith(prefijo(fuente)):
                sys.exit(f'{rel}: la clave {clave} debe empezar por {prefijo(fuente)}')
            if clave in todas:
                sys.exit(f'Clave de ejercicio repetida: {clave} ({origen[clave]} y {rel})')
            todas[clave], origen[clave] = valor, rel
    return todas


def ejecutar_alumno(lista, tmp, hilos):
    """Los notebooks tal como los recibe el alumno deben correr sin errores."""
    trabajos = []
    for fuente, rel in lista:
        nb = nbformat.reads(texto_nb(armar_final(fuente, rel)), as_version=4)
        trabajos.append((rel.as_posix(), lambda nb=nb, rel=rel: ejecutar(nb, tmp / rel.parent, {})))
    return [(n, e) for n, e in correr(trabajos, hilos) if e]


def armar_final(fuente, rel):
    celdas = leer_celdas(fuente)
    if es_inicio(rel):                                 # 00_inicio: sin preparación, con índice
        nb = armar(celdas, 'alumno', preparar=False)
        nb.cells.append(nbformat.v4.new_markdown_cell(indice(fuentes())))
        for i, celda in enumerate(nb.cells):
            celda.id = f'c{i:03d}'
        return nb
    return armar(celdas, 'alumno')


# ----------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--check', action='store_true', help='verifica sin escribir nada')
    ap.add_argument('--solo', nargs='+', help='sólo estas semanas (p. ej. semana_01) o niveles (nivel_01)')
    ap.add_argument('-j', '--hilos', type=int, default=max(2, min(6, (os.cpu_count() or 2) // 2)))
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.platform == 'win32':
        # pyzmq necesita add_reader, que el loop Proactor de Windows no tiene.
        import asyncio
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    lista = fuentes(args.solo)
    if not lista:
        sys.exit('No hay fuentes que coincidan.')
    print(f'{len(lista)} notebook(s); ejecutando soluciones con {args.hilos} hilos...')

    with tempfile.TemporaryDirectory(prefix='curso_nb_') as t:
        tmp = Path(t)
        preparar_temporal(tmp)
        nuevas = registrar(lista, tmp, args.hilos)

        guardadas = json.loads(RESPUESTAS.read_text(encoding='utf-8')) if RESPUESTAS.exists() else {}
        if args.solo:
            # Sólo se reemplazan las claves de las semanas reconstruidas.
            prefijos = {prefijo(fuente) for fuente, _ in lista}
            fusion = {k: v for k, v in guardadas.items() if not any(k.startswith(p) for p in prefijos)}
            fusion.update(nuevas)
        else:
            fusion = nuevas
        texto_resp = json.dumps(fusion, ensure_ascii=False, indent=1, sort_keys=True) + '\n'

        problemas = []
        if args.check:
            # Se compara con tolerancia, no como texto: numpy puede diferir en el último
            # bit entre plataformas (sumas vectorizadas) y eso no es un cambio real.
            distintas = [k for k in set(guardadas) | set(fusion)
                         if k not in guardadas or k not in fusion or not casi_iguales(guardadas[k], fusion[k])]
            if distintas:
                problemas.append(f'{RESPUESTAS.relative_to(RAIZ)} no coincide con las soluciones: {sorted(distintas)}')
            for fuente, rel in lista:
                destino = DESTINO / rel
                esperado = texto_nb(armar_final(fuente, rel))
                if not destino.exists() or destino.read_text(encoding='utf-8').replace('\r\n', '\n') != esperado:
                    problemas.append(f'{destino.relative_to(RAIZ)} desactualizado')
            print('Ejecutando los notebooks del alumno (ejercicios sin resolver)...')
            (tmp / '_comun' / 'respuestas.json').write_text(texto_resp, encoding='utf-8')
            for n, e in ejecutar_alumno(lista, tmp, args.hilos):
                problemas.append(f'{n} falla con los ejercicios sin resolver:\n{e}')
            if problemas:
                print('\n'.join(problemas))
                sys.exit(f'\n{len(problemas)} problema(s). Corre: python src/notebooks/construir.py')
            print(f'OK: {len(lista)} notebooks y {len(nuevas)} ejercicios al día.')
            return

        RESPUESTAS.write_text(texto_resp, encoding='utf-8')
        for fuente, rel in lista:
            destino = DESTINO / rel
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(texto_nb(armar_final(fuente, rel)), encoding='utf-8', newline='\n')
        print(f'Escritos {len(lista)} notebooks y {len(nuevas)} respuestas en {DESTINO.relative_to(RAIZ)}/')


if __name__ == '__main__':
    main()
