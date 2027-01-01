"""Exporta el curso (docs/ + mkdocs.yml) a los assets de la app Android.

Convierte cada página del `nav` a una página HTML completa con las mismas
extensiones de Markdown que usa el sitio, de modo que fórmulas, tablas,
admoniciones, soluciones plegables y diagramas se ven igual que en MkDocs.
La app las abre en un WebView sin conexión: KaTeX y mermaid viven en
assets/web/ (ver vendor_web.py).

Salida (android_native/app/src/main/assets/curso/):
    course.json                        árbol niveles → semanas → sesiones
    nivel_0N/semana_NN/session_0K.html una página por sesión
    nivel_05/*.html, index.html        guía de certificación e inicio
    images/*.webp                      figuras reducidas
    assets/plantillas/*.xlsx           plantillas de Excel

Se conserva la misma estructura de carpetas que docs/, así los enlaces
relativos del Markdown siguen funcionando sin reescribirlos.

Uso:
    python src/app/exportar_contenido.py          regenera
    python src/app/exportar_contenido.py --check  falla si lo versionado no
                                                  coincide con docs/
"""
from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

import markdown
import yaml
from PIL import Image

RAIZ = Path(__file__).resolve().parents[2]
DOCS = RAIZ / "docs"
MKDOCS = RAIZ / "mkdocs.yml"
DESTINO = RAIZ / "android_native" / "app" / "src" / "main" / "assets" / "curso"

ANCHO_MAX_FIGURA = 1400  # px; las figuras salen a 200 dpi y pesan de más en un teléfono

# Extensiones del sitio. Se toman de mkdocs.yml, salvo las que dependen de
# plugins de MkDocs (emoji de Material, formato de mermaid2) o de pygments.
EXTENSIONES_FUERA = {
    "pymdownx.emoji",
    "pymdownx.highlight",
    "pymdownx.inlinehilite",
    "pymdownx.snippets",
    "toc",
}


class _Cargador(yaml.SafeLoader):
    """SafeLoader que tolera las etiquetas !!python/name de mkdocs.yml."""


_Cargador.add_multi_constructor(
    "tag:yaml.org,2002:python/name:", lambda loader, sufijo, nodo: sufijo
)


def leer_mkdocs() -> dict:
    return yaml.load(MKDOCS.read_text(encoding="utf-8"), Loader=_Cargador)


def extensiones(config: dict) -> tuple[list, dict]:
    nombres, ajustes = [], {}
    for item in config["markdown_extensions"]:
        nombre, opciones = (item, {}) if isinstance(item, str) else next(iter(item.items()))
        if nombre in EXTENSIONES_FUERA:
            continue
        opciones = dict(opciones or {})
        if nombre == "pymdownx.superfences":
            # Mismo fence que mermaid2, pero con el formatter genérico: el
            # diagrama queda en <div class="mermaid"> y lo dibuja mermaid.min.js.
            from pymdownx.superfences import fence_div_format

            opciones["custom_fences"] = [
                {"name": "mermaid", "class": "mermaid", "format": fence_div_format}
            ]
        nombres.append(nombre)
        if opciones:
            ajustes[nombre] = opciones
    return nombres, ajustes


# ---------------------------------------------------------------------------
# Estructura del curso desde el nav


def _titulo_y_hijos(item):
    (titulo, valor), = item.items()
    return titulo, valor


def arbol_desde_nav(nav: list) -> dict:
    niveles, extras = [], []
    for item in nav:
        titulo, valor = _titulo_y_hijos(item)
        if isinstance(valor, str):
            extras.append({"id": pagina_id(valor), "titulo": titulo, "md": valor})
            continue
        m = re.match(r"Nivel (\d+):\s*(.*)", titulo)
        numero, nombre = int(m.group(1)), m.group(2)
        semanas, paginas = [], []
        for sub in valor:
            t_sub, v_sub = _titulo_y_hijos(sub)
            if isinstance(v_sub, str):
                paginas.append({"id": pagina_id(v_sub), "titulo": t_sub, "md": v_sub})
                continue
            ms = re.match(r"Semana (\d+):\s*(.*)", t_sub)
            sesiones = []
            for ses in v_sub:
                t_ses, ruta = _titulo_y_hijos(ses)
                mt = re.match(r"Sesión (\d+):\s*(.*)", t_ses)
                sesiones.append({
                    "id": pagina_id(ruta),
                    "numero": int(mt.group(1)),
                    "titulo": mt.group(2),
                    "md": ruta,
                })
            semanas.append({"numero": int(ms.group(1)), "titulo": ms.group(2), "sesiones": sesiones})
        niveles.append({"numero": numero, "titulo": nombre, "semanas": semanas, "paginas": paginas})
    return {"niveles": niveles, "extras": extras}


def pagina_id(ruta_md: str) -> str:
    """'nivel_01/semana_01/session_01.md' -> 'nivel_01/semana_01/session_01'."""
    return ruta_md.removesuffix(".md")


def todas_las_paginas(arbol: dict):
    yield from arbol["extras"]
    for nivel in arbol["niveles"]:
        yield from nivel["paginas"]
        for semana in nivel["semanas"]:
            yield from semana["sesiones"]


# ---------------------------------------------------------------------------
# Conversión de cada página


ICONOS = {":material-file-excel:": "📊"}

PLANTILLA = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo}</title>
<link rel="stylesheet" href="/assets/web/katex/katex.min.css">
<link rel="stylesheet" href="/assets/web/leccion.css">
</head>
<body>
<article class="leccion">
{cuerpo}
</article>
<script src="/assets/web/katex/katex.min.js"></script>
{mermaid}<script src="/assets/web/leccion.js"></script>
</body>
</html>
"""


ITEM_LISTA = re.compile(r"^(\s*)([*+-]|\d+\.)\s+\S")


def separar_listas(texto: str) -> str:
    """Inserta la línea en blanco que Python-Markdown exige antes de una lista.

    Muchas sesiones escriben la lista justo debajo del párrafo que la
    presenta; sin la línea en blanco, los ítems se pegan al párrafo como
    texto corrido con asteriscos.
    """
    salida: list[str] = []
    en_codigo = False
    for linea in texto.splitlines():
        if linea.lstrip().startswith("```"):
            en_codigo = not en_codigo
        previa = salida[-1] if salida else ""
        if (
            not en_codigo
            and ITEM_LISTA.match(linea)
            and previa.strip()
            and not ITEM_LISTA.match(previa)
            and not previa.lstrip().startswith(("|", "!!!", "???", "<", "#", "$$"))
            and len(previa) - len(previa.lstrip()) <= len(linea) - len(linea.lstrip())
            and not _dentro_de_item(salida)
        ):
            salida.append(" " * (len(linea) - len(linea.lstrip())) if linea[:1].isspace() else "")
        salida.append(linea)
    return "\n".join(salida) + "\n"


def _dentro_de_item(previas: list[str]) -> bool:
    """¿La línea previa es la continuación de un ítem de lista?"""
    for linea in reversed(previas):
        if not linea.strip():
            return False
        if ITEM_LISTA.match(linea):
            return True
    return False


def preprocesar(texto: str) -> str:
    for codigo, icono in ICONOS.items():
        texto = texto.replace(codigo, icono)
    return separar_listas(texto)


def postprocesar(cuerpo: str, ruta_md: str, avisos: list[str]) -> str:
    base = (DOCS / ruta_md).parent

    def reescribir(m: re.Match) -> str:
        attr, url = m.group(1), m.group(2)
        if re.match(r"^(https?:|mailto:|#|data:)", url):
            return m.group(0)
        ruta, _, ancla = url.partition("#")
        destino = (base / html.unescape(ruta)).resolve()
        if not destino.exists():
            avisos.append(f"{ruta_md}: enlace roto {url}")
        elif ruta.endswith(".md"):
            ruta = ruta[:-3] + ".html"
        elif ruta.endswith(".png"):
            ruta = ruta[:-4] + ".webp"
        nueva = ruta + ("#" + ancla if ancla else "")
        return f'{attr}="{nueva}"'

    cuerpo = re.sub(r'(href|src)="([^"]+)"', reescribir, cuerpo)
    # Las tablas anchas se desplazan dentro de su propio contenedor.
    cuerpo = cuerpo.replace("<table>", '<div class="tabla"><table>').replace("</table>", "</table></div>")
    return cuerpo


def convertir(ruta_md: str, titulo: str, md: markdown.Markdown, avisos: list[str]) -> tuple[str, dict]:
    texto = preprocesar((DOCS / ruta_md).read_text(encoding="utf-8"))
    md.reset()
    cuerpo = postprocesar(md.convert(texto), ruta_md, avisos)
    rasgos = {
        "formulas": 'class="arithmatex"' in cuerpo,
        "figuras": "<img" in cuerpo,
        "diagramas": 'class="mermaid"' in cuerpo,
        "excel": ".xlsx" in cuerpo,
        "solucion": '<details class="success"' in cuerpo,
    }
    mermaid = '<script src="/assets/web/mermaid/mermaid.min.js"></script>\n' if rasgos["diagramas"] else ""
    pagina = PLANTILLA.format(titulo=html.escape(titulo), cuerpo=cuerpo, mermaid=mermaid)
    return pagina, rasgos


# ---------------------------------------------------------------------------
# Ensamblado


def figura_webp(origen: Path) -> bytes:
    with Image.open(origen) as im:
        im = im.convert("RGBA") if im.mode in ("P", "LA") else im
        if im.width > ANCHO_MAX_FIGURA:
            alto = round(im.height * ANCHO_MAX_FIGURA / im.width)
            im = im.resize((ANCHO_MAX_FIGURA, alto), Image.LANCZOS)
        buf = io.BytesIO()
        im.save(buf, "WEBP", quality=85, method=6)
        return buf.getvalue()


def exportar(destino: Path) -> list[str]:
    config = leer_mkdocs()
    nombres, ajustes = extensiones(config)
    md = markdown.Markdown(extensions=nombres, extension_configs=ajustes)
    arbol = arbol_desde_nav(config["nav"])
    avisos: list[str] = []

    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir(parents=True)

    for pagina in todas_las_paginas(arbol):
        html_pagina, rasgos = convertir(pagina["md"], pagina["titulo"], md, avisos)
        salida = destino / (pagina["id"] + ".html")
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_text(html_pagina, encoding="utf-8", newline="\n")
        pagina["html"] = pagina.pop("md")[:-3] + ".html"
        pagina["rasgos"] = [k for k, v in rasgos.items() if v]

    # Figuras: WebP con el mismo nombre. Pillow produce bytes deterministas
    # para la misma entrada, así --check puede compararlas.
    for png in sorted((DOCS / "images").glob("*.png")):
        salida = destino / "images" / (png.stem + ".webp")
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_bytes(figura_webp(png))

    for xlsx in sorted((DOCS / "assets" / "plantillas").glob("*.xlsx")):
        salida = destino / "assets" / "plantillas" / xlsx.name
        salida.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(xlsx, salida)

    (destino / "course.json").write_text(
        json.dumps(arbol, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n"
    )
    return avisos


def huellas(carpeta: Path) -> dict[str, str]:
    return {
        p.relative_to(carpeta).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(carpeta.rglob("*"))
        if p.is_file()
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="sólo verifica, no escribe")
    args = parser.parse_args()

    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            nuevo = Path(tmp) / "curso"
            avisos = exportar(nuevo)
            actual = huellas(DESTINO) if DESTINO.exists() else {}
            esperado = huellas(nuevo)
        distintos = sorted(k for k in esperado.keys() | actual.keys() if esperado.get(k) != actual.get(k))
        for aviso in avisos:
            print("AVISO:", aviso)
        if distintos:
            print(f"Los assets de la app no coinciden con docs/ ({len(distintos)} archivos):")
            for k in distintos[:20]:
                print("  ", k)
            print("Corre: python src/app/exportar_contenido.py")
            return 1
        if avisos:
            return 1
        print(f"OK: {len(esperado)} archivos al día.")
        return 0

    avisos = exportar(DESTINO)
    for aviso in avisos:
        print("AVISO:", aviso)
    total = sum(p.stat().st_size for p in DESTINO.rglob("*") if p.is_file())
    print(f"Exportado a {DESTINO.relative_to(RAIZ)} ({total // 1024} KB)")
    return 1 if avisos else 0


if __name__ == "__main__":
    sys.exit(main())
