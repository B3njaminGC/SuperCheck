// Muestra la última versión publicada. Si falla (sin internet, límite de consultas de GitHub),
// la página queda igual y los botones siguen apuntando a /releases/latest/download/SuperCheck.apk.
(function () {
  var API = "https://api.github.com/repos/B3njaminGC/SuperCheck/releases/latest";
  var meta = document.getElementById("dl-meta");
  if (!meta || !window.fetch) return;

  fetch(API, { headers: { Accept: "application/vnd.github+json" } })
    .then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then(function (rel) {
      var apk = (rel.assets || []).filter(function (a) { return /\.apk$/i.test(a.name); })[0];
      if (!apk) return;
      ["dl", "dl2"].forEach(function (id) {
        var a = document.getElementById(id);
        if (a) a.href = apk.browser_download_url;
      });
      var mb = Math.round(apk.size / 1e6);
      var fecha = "";
      if (rel.published_at) {
        fecha = " · " + new Date(rel.published_at).toLocaleDateString("es-AR", {
          day: "numeric", month: "short", year: "numeric", timeZone: "America/Argentina/Buenos_Aires"
        });
      }
      meta.textContent = "Última versión: " + rel.tag_name + " · " + mb + " MB" + fecha;
    })
    .catch(function () { /* se queda el texto por defecto */ });
})();
