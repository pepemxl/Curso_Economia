// Prepara cada lección: tema, fórmulas (KaTeX), diagramas (mermaid) y el
// visor de figuras. Todo corre sin conexión con las copias de assets/web/.
(function () {
  "use strict";

  var params = new URLSearchParams(location.search);
  var oscuro = params.get("tema") === "oscuro";
  if (oscuro) document.documentElement.setAttribute("data-tema", "oscuro");

  // arithmatex (modo generic) deja \( ... \) en <span> y \[ ... \] en <div>.
  document.querySelectorAll(".arithmatex").forEach(function (el) {
    var tex = el.textContent.trim();
    var bloque = el.tagName === "DIV";
    tex = tex.replace(/^\\[\(\[]/, "").replace(/\\[\)\]]$/, "");
    try {
      katex.render(tex, el, { displayMode: bloque, throwOnError: false, strict: "ignore" });
    } catch (e) {
      el.textContent = tex;
    }
  });

  if (window.mermaid) {
    mermaid.initialize({
      startOnLoad: false,
      theme: oscuro ? "dark" : "default",
      securityLevel: "strict",
      flowchart: { useMaxWidth: true, htmlLabels: true }
    });
    mermaid.run({ querySelector: "div.mermaid" });
  }

  // Visor: tocar una figura la muestra ampliada y con desplazamiento libre.
  document.querySelectorAll(".leccion img").forEach(function (img) {
    img.addEventListener("click", function () {
      var visor = document.createElement("div");
      visor.className = "visor";
      var grande = document.createElement("img");
      grande.src = img.src;
      grande.alt = img.alt;
      visor.appendChild(grande);
      visor.addEventListener("click", function () { visor.remove(); });
      document.body.appendChild(visor);
    });
  });
})();
