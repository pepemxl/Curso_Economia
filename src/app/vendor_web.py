"""Descarga KaTeX y mermaid dentro de los assets de la app Android.

La app no pide permiso de INTERNET: las fórmulas y los diagramas se dibujan
con copias locales de estas librerías. Se corre una sola vez (o al subir de
versión) y el resultado se versiona junto con la app.

Uso:  python src/app/vendor_web.py
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

KATEX = "0.16.22"
MERMAID = "11.4.1"

RAIZ = Path(__file__).resolve().parents[2]
DESTINO = RAIZ / "android_native" / "app" / "src" / "main" / "assets" / "web"
CDN = "https://cdn.jsdelivr.net/npm"

def bajar(url: str, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=60) as r:
        destino.write_bytes(r.read())
    print(f"  {destino.relative_to(RAIZ)}  ({destino.stat().st_size // 1024} KB)")

def fuentes_katex() -> list[str]:
    """Lista los .woff2 de KaTeX; los .woff y .ttf no hacen falta en Android."""
    url = f"https://data.jsdelivr.com/v1/packages/npm/katex@{KATEX}?structure=flat"
    with urllib.request.urlopen(url, timeout=60) as r:
        archivos = json.load(r)["files"]
    return sorted(
        f["name"].removeprefix("/dist/")
        for f in archivos
        if f["name"].startswith("/dist/fonts/") and f["name"].endswith(".woff2")
    )

def main() -> int:
    print(f"KaTeX {KATEX}")
    for nombre in ["katex.min.css", "katex.min.js", *fuentes_katex()]:
        bajar(f"{CDN}/katex@{KATEX}/dist/{nombre}", DESTINO / "katex" / nombre)
    # El CSS pide también .woff y .ttf como respaldo; con woff2 basta, así que
    # se dejan sólo esas URLs para que el WebView no busque archivos ausentes.
    css = DESTINO / "katex" / "katex.min.css"
    texto = css.read_text(encoding="utf-8")

    texto = re.sub(r',url\(fonts/[^)]+\.woff\) format\("woff"\)', "", texto)
    texto = re.sub(r',url\(fonts/[^)]+\.ttf\) format\("truetype"\)', "", texto)
    css.write_text(texto, encoding="utf-8")

    print(f"mermaid {MERMAID}")
    bajar(f"{CDN}/mermaid@{MERMAID}/dist/mermaid.min.js", DESTINO / "mermaid" / "mermaid.min.js")
    for licencia, paquete in [("katex", f"katex@{KATEX}"), ("mermaid", f"mermaid@{MERMAID}")]:
        bajar(f"{CDN}/{paquete}/LICENSE", DESTINO / licencia / "LICENSE")
    return 0

if __name__ == "__main__":
    sys.exit(main())
