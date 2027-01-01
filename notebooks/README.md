# Notebooks de práctica

Un notebook por semana del curso (40 en total) con **ejemplos ejecutables** de cada tema y
**ejercicios que se califican solos**. Empieza por [`00_inicio.ipynb`](00_inicio.ipynb).

```
00_inicio.ipynb          Cómo usar los notebooks e índice
nivel_01/ … nivel_04/    semana_01.ipynb … semana_40.ipynb
_comun/practica.py       comprobar(), estilo de gráficos y formatos ($, %)
_comun/respuestas.json   Respuestas esperadas (generadas, no editar)
```

## Cómo abrirlos

**Con Docker** (recomendado, no requiere instalar Python):

```bash
make up_notebooks          # construye la imagen y abre JupyterLab en http://localhost:8888
# o bien
docker compose up notebooks
```

La primera vez, los notebooks se copian a `practica/` (en la raíz del repositorio, ignorada por
git). Ahí quedan tus respuestas aunque reinicies el contenedor. Para recuperar el original de
un notebook, bórralo de `practica/` y vuelve a levantar el servicio.

**Sin Docker**, con Python 3.12:

```bash
pip install -r src/containers/notebooks/requirements.txt
jupyter lab notebooks/
```

En este caso editas los archivos de `notebooks/` directamente; conviene copiarlos antes a otra
carpeta para no modificar los originales del repositorio.

## Cada notebook

1. Una celda de **preparación** (numpy, pandas, matplotlib y las utilidades del curso).
2. Una sección por tema de la semana: la idea en una frase, la fórmula y el código. Los datos
   de los ejemplos son los de las sesiones del sitio, para que puedas comparar.
3. **Ejercicios**, en su mayoría los del *Ejercicio C* de la sesión 4. Cada uno tiene una celda
   para tu respuesta, una celda `comprobar(...)` y la solución plegada.

## Para quien escribe los notebooks

Los `.ipynb` **se generan**: no los edites a mano. Las fuentes están en `src/notebooks/`, en
formato *percent* (`# %%` separa celdas). Una celda `# %% [solucion]` se convierte en el bloque
plegable "Ver solución" del alumno.

```bash
make notebooks             # genera notebooks/ y _comun/respuestas.json
make notebooks_check       # verifica que todo esté al día y se ejecute sin errores
python src/notebooks/construir.py --solo semana_07   # sólo una semana, mientras escribes
```

Las respuestas esperadas **salen de ejecutar las soluciones**, así que nunca se escriben a
mano. Las claves de los ejercicios de la semana 7 empiezan por `s07.`. La CI
(`.github/workflows/notebooks.yml`) corre la verificación y comprueba que la imagen arranca.
