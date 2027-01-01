# Curso de Economía — app nativa Android

App para estudiar el curso completo desde el teléfono, sin conexión, y comprobar lo aprendido con
ejercicios. Es hermana de `aprendamos-juntos-japones/android_native`: mismo stack (Kotlin +
Jetpack Compose), mismas convenciones (DataStore con un solo JSON, ViewModel con `StateFlow`,
`make.bat`, pruebas JVM), pero sin gamificación: aquí sólo hay avance y calificaciones.

La app **no pide permiso de INTERNET**. Las lecciones, las fórmulas (KaTeX), los diagramas
(mermaid), las figuras y las plantillas de Excel viajan dentro del APK.

## Qué contiene

| Pestaña | Contenido |
|---|---|
| **Curso** | Los 4 niveles × 10 semanas × 4 sesiones (160 lecciones), el temario y la guía del Nivel 5. Cada lección se lee en un WebView igual que en el sitio: fórmulas, tablas, admoniciones, soluciones plegables, figuras ampliables y diagramas. |
| **Práctica** | Ejercicios de cada semana (≈ 13 por semana, 512 en total), examen de cada nivel (30 preguntas de sus 10 semanas) y repaso de errores. |
| **Certificación** | Banco de 181 preguntas de las 10 áreas del examen AMIB Figura 3 (incluidas ética, servicios de inversión y marco normativo, que el curso no trata), práctica por área y **simulacro** con tiempo. |
| **Progreso** | Sesiones leídas, mejores puntajes por semana y nivel, historial, tamaño del texto y borrado del avance. |

### Tipos de ejercicio

| Tipo | Cómo se califica |
|---|---|
| Opción múltiple | Índice elegido; las opciones se barajan en cada intento. |
| Verdadero o falso | Valor elegido. |
| Cálculo | Número con margen absoluto o relativo; acepta `1,234.5`, `1.234,5`, `12,5`, `$`, `%` y el signo `−`. |
| Relacionar | Cada concepto con su definición; cuenta como correcta sólo si todos los pares están bien. |

En **práctica** cada respuesta se comprueba al momento, con la explicación y un enlace a la
sesión donde se ve el tema. En **examen** (nivel y simulacro) no hay ayuda hasta entregar; se
puede saltar entre preguntas y el resultado trae el desglose por semana o por área.

El simulacro se configura en `assets/ejercicios/amib/simulacro.json` (80 preguntas, 120 minutos,
55 % de referencia). Son valores de práctica: la guía vigente de la AMIB manda.

## Cómo se arma el contenido

```
docs/  +  mkdocs.yml ──(src/app/exportar_contenido.py)──▶ app/src/main/assets/curso/
                                                           course.json, *.html, images/*.webp,
                                                           assets/plantillas/*.xlsx
src/app/vendor_web.py ─────────────────────────────────▶ app/src/main/assets/web/ (KaTeX, mermaid)
a mano ─────────────────────────────────────────────────▶ app/src/main/assets/ejercicios/
```

* **Lecciones.** `exportar_contenido.py` lee el `nav` y las `markdown_extensions` de
  `mkdocs.yml` y convierte cada página con las mismas extensiones que el sitio. Conserva la
  estructura de carpetas de `docs/`, así los enlaces relativos funcionan tal cual. El resultado
  **se versiona** para que Android Studio compile sin Python. Después de editar `docs/`:

  ```bash
  make app_content          # regenera y verifica
  ```

  `python src/app/exportar_contenido.py --check` falla si los assets no coinciden con `docs/` o
  hay enlaces rotos.

* **Ejercicios.** `assets/ejercicios/semana_NN.json` y `amib/banco.json`. Formato:

  ```json
  {"tipo": "opcion", "id": "s11-03", "sesion": 2,
   "enunciado": "…", "opciones": ["…", "…"], "correcta": 1, "explicacion": "…"}
  {"tipo": "vf", "id": "…", "enunciado": "…", "respuesta": true, "explicacion": "…"}
  {"tipo": "numerica", "id": "…", "enunciado": "…", "respuesta": 9.12, "tolerancia": 0.01,
   "relativa": false, "unidad": "%", "explicacion": "…"}
  {"tipo": "relacionar", "id": "…", "enunciado": "…", "pares": [["Concepto", "Definición"]]}
  ```

  `sesion` (1–4) enlaza la explicación con la lección; en el banco AMIB se añaden `area` y, si
  aplica, `semana`. Los textos van en Unicode llano (Σ, ², ×), **sin LaTeX**: las preguntas se
  dibujan con Compose. `BancoTest` vigila ids únicos, índices válidos, tolerancias, pares sin
  repetir, que no haya LaTeX y que cada respuesta correcta se califique como correcta.

## Cómo compilar

Requiere el Android SDK (compileSdk 35) y JDK 17. Abre `android_native/` en Android Studio o
usa `make.bat` desde Windows:

```
make.bat            APK de release firmado, copiado a dist\  (por omisión)
make.bat debug      APK de debug
make.bat test       pruebas JVM
make.bat all        pruebas y después release
make.bat install    instala en el dispositivo/emulador conectado
make.bat keystore   genera el keystore de firma y su keystore.properties
make.bat clean      borra build\ y dist\
```

O con Gradle: `./gradlew testDebugUnitTest assembleDebug`. Debug se instala aparte
(`.debug`), así que convive con el release sin pisar el avance.

El keystore no está en el repo: `make.bat keystore` lo crea en `keystore/` junto con
`keystore.properties` (ambos en `.gitignore`). **Respáldalos**: sin ellos no se puede publicar
una actualización de la app ya instalada.

## Arquitectura

```
EconomiaApp.kt             Service locator: repositorio de progreso + contenido de assets
data/model/                Curso (course.json), Pregunta (bancos), Progreso (lo guardado)
data/prefs/ProgressStore   DataStore: un JSON tolerante a campos nuevos y viejos
data/repo/Contenido        Lee course.json y los bancos; la app le pasa AssetManager
domain/Calificador         Califica y lee números escritos a mano (sin Android)
domain/Examenes            Arma cuestionarios: semana, nivel, área, simulacro, errores
ui/AppViewModel.kt         Un StateFlow<UiState>, pila de pantallas y guardado diferido
ui/AppRoot.kt              Pestañas, pila de destinos y botón atrás
ui/screens/                Curso, Lección (WebView), Quiz, Resultado, Práctica,
                           Certificación, Progreso
assets/web/                KaTeX, mermaid y leccion.css/js (tema claro y oscuro)
```

La lección se sirve con `WebViewAssetLoader` desde `https://appassets.androidplatform.net/assets/`;
los enlaces entre sesiones se interceptan para navegar dentro de la app, y las plantillas `.xlsx`
se copian a la caché y se abren con la app de hojas de cálculo instalada (o se ofrecen para
guardar o compartir si no hay ninguna).

## Pruebas

`./gradlew testDebugUnitTest` corre 34 pruebas sobre los assets reales:

* `ContentTest`: 160 sesiones + Nivel 5, cada HTML existe y todos sus enlaces y figuras resuelven.
* `BancoTest`: los 40 bancos semanales y el AMIB son coherentes y cubren las cuotas del simulacro.
* `CalificadorTest`: lectura de números, tolerancias, relacionar y armado de exámenes.
* `AppViewModelTest`: navegación, guardado de intentos, mejores puntajes, errores, simulacro.
