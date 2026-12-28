// Muestra cuál es la última versión publicada. Es un detalle: si la consulta
// falla (sin internet, límite de GitHub), la página funciona igual.
(function () {
  var el = document.getElementById("version");
  if (!el) return;
  fetch("https://api.github.com/repos/B3njaminGC/SuperCheck/releases/latest", {
    headers: { Accept: "application/vnd.github+json" },
  })
    .then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    })
    .then(function (rel) {
      var tag = rel.tag_name || "";
      var m = /^app-(\d+)$/.exec(tag);
      var asset = (rel.assets || []).filter(function (a) {
        return a.name === "SuperCheck.apk";
      })[0];
      if (!m || !asset) return;
      var mb = (asset.size / (1024 * 1024)).toFixed(1).replace(".", ",");
      var fecha = new Date(rel.published_at).toLocaleDateString("es-AR", {
        day: "numeric", month: "long", year: "numeric",
      });
      el.textContent = "Última versión: " + m[1] + " · " + mb + " MB · publicada el " + fecha;
    })
    .catch(function () { /* se deja sin mostrar */ });
})();
