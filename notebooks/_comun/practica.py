# -*- coding: utf-8 -*-
"""Utilidades comunes de los notebooks de práctica del curso.

* `comprobar(clave, respuesta)` califica un ejercicio sin mostrar la solución.
* `estilo()` aplica la paleta de las figuras del curso a matplotlib.
* `limpiar(ax, ...)` da a un eje el acabado de las figuras del sitio.

Las respuestas esperadas viven en `respuestas.json`, junto a este archivo. Las
genera `make notebooks` ejecutando las soluciones, así que nunca se escriben a
mano. Dos variables de entorno cambian el comportamiento (sólo las usa ese
build, no hace falta tocarlas para practicar):

* `CURSO_REGISTRAR=<ruta>`: guarda la respuesta como la esperada.
* `CURSO_ESTRICTO=1`: una respuesta vacía o incorrecta lanza un error.
"""
import json
import math
import os
from pathlib import Path

import matplotlib.pyplot as plt

# Paleta única del curso (la misma de src/estilo_figuras.py)
DEMANDA = '#1f77b4'
DEMANDA_NUEVA = '#aec7e8'
OFERTA = '#d62728'
OFERTA_NUEVA = '#ff9896'
EQUILIBRIO = '#2ca02c'
ACENTO = '#ff7f0e'
NEUTRO = '#7f7f7f'
RIESGO = '#9467bd'
PALETA = [DEMANDA, OFERTA, EQUILIBRIO, ACENTO, RIESGO, NEUTRO]

_RESPUESTAS = Path(__file__).with_name('respuestas.json')
_cache = None


def estilo():
    """Aplica el estilo de las figuras del curso a todos los gráficos."""
    plt.rcParams.update({
        'figure.figsize': (9, 5),
        'figure.facecolor': 'white',
        'axes.facecolor': 'white',
        'axes.titlesize': 13,
        'axes.titleweight': 'bold',
        'axes.labelsize': 11,
        'axes.spines.top': False,
        'axes.spines.right': False,
        'axes.grid': True,
        'grid.linestyle': '--',
        'grid.alpha': 0.35,
        'axes.prop_cycle': plt.cycler(color=PALETA),
        'font.size': 11,
    })


def limpiar(ax, xlabel=None, ylabel=None, leyenda=True):
    """Etiquetas en negrita y leyenda, como en las figuras del sitio."""
    if xlabel:
        ax.set_xlabel(xlabel, fontweight='bold')
    if ylabel:
        ax.set_ylabel(ylabel, fontweight='bold')
    if leyenda and ax.get_legend_handles_labels()[0]:
        ax.legend(loc='best', framealpha=0.95)


def dinero(x, decimales=2):
    """Formatea un monto: dinero(1234.5) -> '$1,234.50'."""
    signo = '-' if x < 0 else ''
    return f'{signo}${abs(x):,.{decimales}f}'


def pct(x, decimales=2):
    """Formatea una proporción como porcentaje: pct(0.0525) -> '5.25%'."""
    return f'{x * 100:.{decimales}f}%'


# ----------------------------------------------------------------------------
# Calificación
# ----------------------------------------------------------------------------

def _normalizar(valor):
    """Convierte numpy/pandas a tipos de JSON para poder comparar y guardar."""
    if hasattr(valor, 'tolist'):          # numpy array, escalar numpy, Series
        valor = valor.tolist()
    if isinstance(valor, dict):
        return {str(k): _normalizar(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [_normalizar(v) for v in valor]
    return valor


def _cargar():
    global _cache
    if _cache is None:
        _cache = json.loads(_RESPUESTAS.read_text(encoding='utf-8')) if _RESPUESTAS.exists() else {}
    return _cache


def _registrar(clave, valor):
    ruta = Path(os.environ['CURSO_REGISTRAR'])
    datos = json.loads(ruta.read_text(encoding='utf-8')) if ruta.exists() else {}
    datos[clave] = valor
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=1, sort_keys=True), encoding='utf-8')


def _comparar(tuya, esperada, tol):
    """Devuelve None si coincide, o una pista de por qué no."""
    if isinstance(esperada, bool) or isinstance(tuya, bool):
        return None if tuya == esperada else 'el valor lógico no es el esperado'
    if isinstance(esperada, (int, float)):
        if not isinstance(tuya, (int, float)) or isinstance(tuya, bool):
            return f'se esperaba un número, no {type(tuya).__name__}'
        if math.isnan(tuya):
            return 'tu resultado es NaN'
        if abs(tuya - esperada) <= max(tol * abs(esperada), 1e-6):
            return None
        if esperada and abs(tuya / esperada - 100) <= 100 * tol:
            return '¿lo escribiste en porcentaje? Usa proporciones: 5 % = 0.05'
        if esperada and abs(tuya / esperada - 0.01) <= 0.01 * tol:
            return '¿lo escribiste como proporción? Aquí se pide en porcentaje'
        if esperada and abs(tuya + esperada) <= max(tol * abs(esperada), 1e-6):
            return 'revisa el signo'
        return 'es demasiado alto' if tuya > esperada else 'es demasiado bajo'
    if isinstance(esperada, str):
        if not isinstance(tuya, str):
            return f'se esperaba un texto, no {type(tuya).__name__}'
        return None if tuya.strip().lower() == esperada.strip().lower() else 'el texto no coincide'
    if isinstance(esperada, list):
        if not isinstance(tuya, list):
            return f'se esperaba una lista de {len(esperada)} valores'
        if len(tuya) != len(esperada):
            return f'se esperaban {len(esperada)} valores y diste {len(tuya)}'
        for i, (a, b) in enumerate(zip(tuya, esperada)):
            pista = _comparar(a, b, tol)
            if pista:
                return f'elemento {i}: {pista}'
        return None
    if isinstance(esperada, dict):
        if not isinstance(tuya, dict) or set(tuya) != set(esperada):
            return 'se esperaban las claves ' + ', '.join(sorted(esperada))
        for k in esperada:
            pista = _comparar(tuya[k], esperada[k], tol)
            if pista:
                return f'{k}: {pista}'
        return None
    return None if tuya == esperada else 'no coincide'


def comprobar(clave, respuesta, tol=1e-3):
    """Califica la respuesta del ejercicio `clave`.

    Los números se aceptan con un margen relativo `tol` (0.1 % por omisión).
    También acepta listas, diccionarios, textos y valores lógicos.
    """
    estricto = os.environ.get('CURSO_ESTRICTO') == '1'
    if respuesta is None or respuesta is Ellipsis:
        if estricto:
            raise AssertionError(f'{clave}: sin respuesta')
        print(f'✏️  {clave}: aún sin responder. Sustituye el None por tu cálculo.')
        return False

    valor = _normalizar(respuesta)
    if os.environ.get('CURSO_REGISTRAR'):
        _registrar(clave, valor)
        print(f'✅ {clave}: registrado')
        return True

    esperadas = _cargar()
    if clave not in esperadas:
        raise KeyError(f'No hay respuesta registrada para {clave}; corre `make notebooks`.')
    pista = _comparar(valor, esperadas[clave], tol)
    if pista is None:
        print(f'✅ {clave}: ¡correcto!')
        return True
    if estricto:
        raise AssertionError(f'{clave}: {pista} (respuesta: {valor!r})')
    print(f'❌ {clave}: todavía no; {pista}. Inténtalo otra vez o abre la solución.')
    return False
