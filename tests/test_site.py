"""Comprueba que el sitio de site/ esté completo: archivos enlazados, metadatos y enlaces clave."""
from html.parser import HTMLParser
from pathlib import Path

import pytest

SITE = Path(__file__).resolve().parent.parent / "site"
URL = "https://b3njamingc.github.io/SuperCheck/"
APK = "https://github.com/B3njaminGC/SuperCheck/releases/latest/download/SuperCheck.apk"


class _Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []  # (tag, dict de atributos)
        self.title = ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        self._in_title = tag == "title"

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data


@pytest.fixture(scope="module")
def page():
    p = _Page()
    p.feed((SITE / "index.html").read_text(encoding="utf-8"))
    return p


def _local(ref):
    return ref and not ref.startswith(("http://", "https://", "#", "mailto:", "data:"))


def test_archivos_basicos_existen():
    for name in ["index.html", "styles.css", "app.js", "404.html", "robots.txt", "sitemap.xml",
                 "img/og.png", "img/logo-512.png", "img/icon-192.png", "img/favicon-48.png"]:
        assert (SITE / name).is_file(), f"falta site/{name}"


def test_todo_lo_enlazado_localmente_existe(page):
    for tag, attrs in page.tags:
        for key in ("src", "href"):
            ref = attrs.get(key)
            if tag == "a" or not _local(ref):
                continue
            assert (SITE / ref).is_file(), f"<{tag} {key}={ref}> apunta a un archivo que no está en site/"


def test_los_anclajes_internos_tienen_destino(page):
    ids = {attrs["id"] for _, attrs in page.tags if "id" in attrs}
    for tag, attrs in page.tags:
        href = attrs.get("href", "")
        if tag == "a" and href.startswith("#") and len(href) > 1:
            assert href[1:] in ids, f"el enlace {href} no tiene destino"


def test_metadatos_y_canonical(page):
    assert page.title.strip()
    metas = {a.get("name") or a.get("property"): a.get("content") for t, a in page.tags if t == "meta"}
    assert metas.get("description")
    assert metas.get("og:image") == URL + "img/og.png"
    canon = [a["href"] for t, a in page.tags if t == "link" and a.get("rel") == "canonical"]
    assert canon == [URL]


def test_las_imagenes_tienen_alt(page):
    for tag, attrs in page.tags:
        if tag == "img":
            assert "alt" in attrs, f"<img src={attrs.get('src')}> sin atributo alt"


def test_botones_de_descarga_apuntan_al_apk(page):
    ids = {a["id"]: a["href"] for t, a in page.tags if t == "a" and "id" in a}
    assert ids["dl"] == APK
    assert ids["dl2"] == APK


def test_el_formulario_coincide_con_el_readme(page):
    readme = (SITE.parent / "README.md").read_text(encoding="utf-8")
    forms = {a["href"] for t, a in page.tags if t == "a" and "docs.google.com/forms" in a.get("href", "")}
    assert forms, "el sitio no enlaza el formulario"
    for f in forms:
        assert f in readme, "el formulario del sitio no es el mismo que el del README"


def test_sin_rastreadores_ni_recursos_externos(page):
    permitido = ("github.com", "api.github.com", "world.openfoodfacts.org", "docs.google.com",
                 "opensource.org", "schema.org", "b3njamingc.github.io")
    for tag, attrs in page.tags:
        if tag in ("script", "link", "img", "iframe"):
            ref = attrs.get("src") or attrs.get("href") or ""
            if ref.startswith("http") and not (tag == "link" and attrs.get("rel") == "canonical"):
                assert any(h in ref for h in permitido), f"recurso externo no previsto: {ref}"
    js = (SITE / "app.js").read_text(encoding="utf-8")
    assert "api.github.com/repos/B3njaminGC/SuperCheck/releases/latest" in js
