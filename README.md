# Curso de Economía

Programa de **40 semanas** para formar un analista financiero integral, combinando teoría
económica, herramientas cuantitativas y las aplicaciones prácticas de las finanzas modernas.

El temario completo, con las 160 sesiones, vive en **[`docs/index.md`](docs/index.md)** y se
publica como sitio MkDocs. Este README no lo duplica: solo explica cómo trabajar con el repositorio.

---

## Estructura

```
docs/                  Contenido del curso (fuente del sitio)
  index.md             Temario completo y estado de avance por semana
  nivel_01..04/        4 niveles × 10 semanas × 4 sesiones
  nivel_05/            Guía de la certificación AMIB Figura 3 (temario vs. curso, plan de estudio)
  extras/              Páginas complementarias (certificaciones)
  images/              Figuras generadas (NO editar a mano: ver `make figures`)
  assets/plantillas/   Plantillas .xlsx generadas (NO editar a mano: ver `make plantillas`)
src/
  estilo_figuras.py    Paleta y utilidades comunes de las figuras
  estilo_excel.py      Estilo común de las plantillas de Excel
  verificar_plantillas.py  Evalúa las fórmulas de los .xlsx y comprueba sus invariantes
  nivel_*/semana_*/    Scripts `fig_*.py` (figuras) y `xls_*.py` (plantillas)
  containers/docs/     Dockerfile e imagen del sitio
  containers/notebooks/  Dockerfile, dependencias y entrypoint de JupyterLab
  notebooks/           Fuentes de los notebooks (`semana_NN.py`) y su generador `construir.py`
  app/                 Exportación de docs/ a los assets de la app Android
notebooks/             Notebooks de práctica generados: uno por semana, con ejercicios autocalificados
mkdocs.yml             Configuración del sitio
docker-compose.yml     Servicios `docs` (sitio) y `notebooks` (JupyterLab)
android_native/        App Android (Kotlin + Compose): curso sin conexión, ejercicios y simulacro AMIB
```

## Levantar la documentación

Con Docker (no requiere instalar nada más):

```bash
make up_docs          # build + run, sirve en http://localhost:8085
```

En local, con Python:

```bash
make docs_deps        # instala las dependencias fijadas
make docs_serve       # http://127.0.0.1:8085 con live-reload
```

## Notebooks de práctica

Un notebook de Jupyter por semana con **ejemplos ejecutables de cada tema** (las fórmulas de
las lecciones convertidas en código que puedes modificar y graficar) y **159 ejercicios que se
califican solos** con `comprobar(...)`, sin revelar la respuesta. Las soluciones vienen plegadas.

Con Docker, JupyterLab en español queda en http://localhost:8888:

```bash
make up_notebooks     # build + run; o bien: docker compose up notebooks
```

Los originales de `notebooks/` se montan de solo lectura y se copian la primera vez a
`practica/` (ignorada por git), donde se guarda tu trabajo entre reinicios. JupyterLab corre
sin token y solo escucha en `127.0.0.1`: no lo expongas a la red.

Los `.ipynb` se generan desde `src/notebooks/`, y las respuestas esperadas salen de ejecutar
las soluciones:

```bash
make notebooks_deps   # dependencias fijadas (solo la primera vez)
make notebooks        # regenera notebooks/ y notebooks/_comun/respuestas.json
make notebooks_check  # verifica que estén al día y que se ejecuten sin errores
```

Más detalles en [`notebooks/README.md`](notebooks/README.md).

## Regenerar las figuras

Las imágenes de `docs/images/` son **artefactos**: se generan desde los scripts de `src/`.
Para modificar una figura, edita su script y vuelve a ejecutar:

```bash
make figures_deps     # matplotlib + numpy (solo la primera vez)
make figures          # ejecuta todos los src/**/fig_*.py -> docs/images/
```

Lo mismo con las plantillas de Excel de `docs/assets/plantillas/`:

```bash
make plantillas       # ejecuta los src/**/xls_*.py y verifica sus fórmulas
```

## App Android

`android_native/` es una app nativa (Kotlin + Compose) que trae **todo el curso sin conexión**
(no pide permiso de Internet) y añade ejercicios para comprobar lo aprendido:

| Pestaña | Qué ofrece |
|---|---|
| **Curso** | Las 160 sesiones y la guía del Nivel 5, con fórmulas (KaTeX), diagramas (mermaid), figuras y plantillas de Excel. |
| **Práctica** | Ejercicios de cada semana (512 en total: opción múltiple, verdadero/falso, cálculo numérico y relacionar), examen de 30 preguntas por nivel y repaso de errores. |
| **Certificación** | Banco de 181 preguntas de las 10 áreas del examen AMIB Figura 3, práctica por área y **simulacro** cronometrado (80 preguntas, 120 min). |
| **Progreso** | Sesiones leídas, mejores puntajes, historial de intentos y tamaño del texto. |

Las lecciones de la app se generan desde `docs/` y **se versionan**, así que Android Studio
compila sin Python. Si cambias el contenido, regenera los assets:

```bash
make app_content_deps # markdown, pymdown, pyyaml y Pillow (solo la primera vez)
make app_content      # exporta docs/ a android_native y verifica (--check)
```

Para compilar (Android SDK 35 y JDK 17), desde `android_native/`:

```
make.bat test         pruebas JVM (contenido, bancos, calificador, ViewModel)
make.bat debug        APK de debug
make.bat              APK de release firmado en dist\ (antes: make.bat keystore)
```

Formato de las preguntas, arquitectura y detalles en
[`android_native/README.md`](android_native/README.md).

## Antes de hacer commit

```bash
make docs_build       # mkdocs build --strict: falla ante enlaces rotos o config inválida
```

Es el mismo comando que ejecuta la CI (`.github/workflows/docs.yml`). Si tocaste `docs/`,
regenera también la app con `make app_content`; si tocaste los bancos de ejercicios, corre
`make.bat test` en `android_native/`; si tocaste `src/notebooks/`, corre `make notebooks` y
`make notebooks_check`.

## Convenciones del contenido

* Cada semana son 4 sesiones: **Fundamentos**, **Profundización**, **Aplicación Práctica** y
  **Caso de Estudio y Evaluación**.
* Los ejercicios de `session_04.md` llevan su solución en un bloque plegable
  `??? success "Solución del Ejercicio C"`, para que el alumno pueda intentarlo antes de verla.
* Las fórmulas usan LaTeX (`$...$` en línea, `$$...$$` en bloque). **Deja siempre una línea en
  blanco entre dos bloques `$$` consecutivos**, o se fusionan y no se renderizan.
* Los montos en pesos o dólares se escriben con el signo escapado (`\$1,500`): un `$` suelto
  se empareja con el siguiente y convierte el texto intermedio en una fórmula.
* Deja una línea en blanco antes de cada lista; sin ella Python-Markdown la une al párrafo
  anterior.
* Los diagramas usan fences ```` ```mermaid ````.

## Recomendaciones para aprovechar el curso

1. **Materiales:** *Principios de Economía* (Mankiw) y *Fundamentos de Finanzas Corporativas*
   (Brealey, Myers, Allen) cubren la mayor parte del Nivel 1 y el Nivel 3.
2. **Herramientas:** domina Excel. El 80 % de las tareas en finanzas se resuelven con un Excel
   bien estructurado.
3. **Hábito de lectura:** sigue diariamente noticias económicas (Bloomberg, Financial Times,
   Wall Street Journal, Reuters) para aplicar la teoría a la realidad.
4. **Evaluación semanal:** resuelve el ejercicio de la sesión 4 **antes** de abrir la solución.
5. **Practica con código:** después de cada semana, abre su notebook, cambia los datos de los
   ejemplos y resuelve los ejercicios autocalificados.
