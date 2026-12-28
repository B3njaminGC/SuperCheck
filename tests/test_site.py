"""Pruebas de la página web (site/): que no tenga enlaces rotos hacia adentro y
que siga apuntando a lo que la publicación de versiones realmente genera."""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
PAGES = ROOT / ".github" / "workflows" / "pages.yml"
APK = ROOT / ".github" / "workflows" / "apk.yml"


class _Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []      # href/src
        self.ids = set()
        self.lang = None
        self.title = ""
        self._in_title = False
        self.alts_missing = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html":
            self.lang = a.get("lang")
        if tag == "title":
            self._in_title = True
        if "id" in a:
            self.ids.add(a["id"])
        for k in ("href", "src"):
            if k in a:
                self.refs.append(a[k])
        if tag == "img" and "alt" not in a:
            self.alts_missing.append(a.get("src"))

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


def _parse():
    p = _Links()
    p.feed((SITE / "index.html").read_text(encoding="utf-8"))
    return p


class SiteTest(unittest.TestCase):
    def test_tiene_los_archivos_basicos(self):
        for name in ("index.html", "style.css", "app.js", "logo.png", "favicon.png"):
            self.assertTrue((SITE / name).is_file(), name)

    def test_idioma_y_titulo(self):
        p = _parse()
        self.assertTrue(p.lang and p.lang.startswith("es"))
        self.assertIn("SuperCheck", p.title)

    def test_enlaces_internos_existen(self):
        p = _parse()
        for ref in p.refs:
            if re.match(r"^(https?:|mailto:)", ref):
                continue
            if ref.startswith("#"):
                if len(ref) > 1:
                    self.assertIn(ref[1:], p.ids, f"ancla sin destino: {ref}")
                continue
            self.assertTrue((SITE / ref).is_file(), f"archivo inexistente: {ref}")

    def test_enlaces_externos_son_https(self):
        p = _parse()
        for ref in p.refs:
            if ref.startswith("http:"):
                self.fail(f"enlace sin https: {ref}")

    def test_imagenes_tienen_alt(self):
        self.assertEqual(_parse().alts_missing, [])

    def test_boton_de_descarga_apunta_al_apk_que_publica_el_flujo(self):
        # El flujo de releases sube el archivo con este nombre (lo vigila test_release_workflow).
        html = (SITE / "index.html").read_text(encoding="utf-8")
        self.assertIn("releases/latest/download/SuperCheck.apk", html)
        self.assertIn("SuperCheck.apk", APK.read_text(encoding="utf-8"))

    def test_el_script_lee_la_misma_etiqueta_que_la_app(self):
        js = (SITE / "app.js").read_text(encoding="utf-8")
        self.assertIn(r"/^app-(\d+)$/", js)

    def test_sin_restos_de_trabajo(self):
        for name in ("index.html", "style.css", "app.js"):
            text = (SITE / name).read_text(encoding="utf-8")
            for marker in ("[FALTA]", "TODO", "FIXME", "lorem ipsum"):
                self.assertNotIn(marker, text, f"{name}: {marker}")

    def test_sin_servicios_de_seguimiento(self):
        text = "".join((SITE / n).read_text(encoding="utf-8") for n in ("index.html", "app.js"))
        for host in ("google-analytics", "googletagmanager", "facebook.net", "hotjar"):
            self.assertNotIn(host, text)

    def test_la_pagina_declara_el_uso_de_ia(self):
        html = (SITE / "index.html").read_text(encoding="utf-8")
        self.assertIn("con ayuda de Claude", html)

    def test_workflow_publica_la_carpeta_site(self):
        wf = PAGES.read_text(encoding="utf-8")
        self.assertRegex(wf, r"upload-pages-artifact@v\d+")
        self.assertRegex(wf, r"path:\s*site\b")
        self.assertRegex(wf, r"deploy-pages@v\d+")
        self.assertRegex(wf, r"pages:\s*write")
        self.assertRegex(wf, r"id-token:\s*write")


if __name__ == "__main__":
    unittest.main()
