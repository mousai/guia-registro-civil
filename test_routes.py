"""Comprobación estática de las rutas. Ejecutar python3 test_routes.py desde la raíz.

Solo usa la biblioteca estándar. Evalúa los selectores de decisión y los bloques
del HTML que activan. La maquetación y la navegación requieren pruebas aparte.
"""
import base64
import re
import runpy
import sys
import unittest
from html.parser import HTMLParser
from itertools import product
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
sys.path.insert(0, str(SRC))
try:
    guide = runpy.run_path(str(SRC / "build.py"))
finally:
    sys.path.pop(0)

GROUPS = {
    "via": ("nombre", "sexo", "ambos", "hecho"),
    "edad": ("hasta11", "a12", "a14", "a16"),
    "nac": ("es", "otro", "duda"),
    "ahora": ("ahora", "espera"),
    "familia": ("acuerdo", "unica", "opone", "incierto"),
    "doc": ("dni", "nodni"),
}


def compile_rule(css):
    """Analiza el subconjunto de CSS emitido por checked, either, inv y region."""
    pieces = re.findall(r":has\([^()]+\)|:is\(|:not\(|[),]", css)
    if "".join(pieces) != css:
        raise ValueError(f"Selector desconocido: {css}")
    tokens = iter(pieces)

    def parse(nested=False):
        branches, conjunction = [], []
        for token in tokens:
            if token == ")":
                if not nested:
                    raise ValueError(css)
                break
            if token == ",":
                branches.append(conjunction)
                conjunction = []
            elif token.startswith(":has("):
                atoms = set(token[5:-1].split(","))
                conjunction.append(lambda state, a=atoms: not a.isdisjoint(state))
            elif token == ":not(":
                inner = parse(True)
                conjunction.append(lambda state, fn=inner: not fn(state))
            else:
                conjunction.append(parse(True))
        else:
            if nested:
                raise ValueError(css)
        branches.append(conjunction)
        if not all(branches):
            raise ValueError(css)
        return lambda state: any(all(fn(state) for fn in branch) for branch in branches)
    return parse()


def answers(province, *radios, ine=None):
    state = {f"#cg-{r}:checked" for r in radios if r}
    if province:
        state.add("#cg-prov option[data-z]:checked")
        state.add(f'option[data-z="{province}"]:checked')
        if ine:
            state.add(f'option[data-p="{ine}"]:checked')
    return state


class Markup(HTMLParser):
    """Registra para cada bloque todos los filtros ancestros, incluidos los anidados."""
    def __init__(self, html):
        super().__init__()
        self.stack, self.tasks, self.links, self.texts = [], [], [], []
        self.options, self.radios, self.controls = [], [], []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = a.get("class", "").split()
        if tag == "div":
            key = next((int(c[6:]) for c in classes if c.startswith("cg-if-")), None)
            if key and "hidden" not in a:
                raise ValueError(f"Bloque de decisión visible por defecto: {key}")
            self.stack.append(key)
        chain = tuple(key for key in self.stack if key)
        if "cg-task" in classes:
            self.tasks.append((a["id"][3:], chain))
        if tag == "a":
            self.links.append((a["href"], chain))
        if tag == "option" and "data-z" in a:
            self.options.append((a["value"], a["data-z"]))
        if tag == "input" and a.get("type") == "radio":
            self.radios.append((a["name"], a["id"]))
            self.controls.append((a["name"][3:], chain))
        if tag == "select" and a.get("id") == "cg-prov":
            self.controls.append(("prov", chain))

    def handle_data(self, data):
        if data.strip():
            self.texts.append((data.strip(), tuple(key for key in self.stack if key)))

    def handle_endtag(self, tag):
        if tag == "div":
            self.stack.pop()


def expected(via, age, nation, now, family, doc, place):
    # Tabla de decisión independiente de los selectores. Incluye respuestas
    # antiguas que pueden conservarse al volver a un paso anterior.
    sex = via in ("sexo", "ambos")
    choice = age == "hasta11" and via == "ambos"
    name = via == "nombre" or (choice and now == "ahora")
    court = sex and age == "a12"
    registry = sex and age in ("a14", "a16")
    pending = name or court or registry
    done = via == "hecho"
    es = nation == "es"
    needs_family = es and pending and age in ("hasta11", "a12", "a14")
    independent = age == "a16" or done
    can_act = independent or family in ("acuerdo", "unica")
    eligible = es and (done or (pending and can_act))
    blocked = bool(age) and needs_family and not independent and family in ("opone", "incierto")
    age_ok = bool(via and age and nation and (not (es and choice) or now))
    family_ok = age_ok and (not needs_family or bool(family))
    return dict(stage2=bool(via), stage3=age_ok, stage4=family_ok,
                ready=family_ok and (not eligible or bool(place and doc)),
                family=needs_family, eligible=eligible, blocked=blocked,
                namepath=name, court=court, registry=registry, change=pending,
                defer=age == "hasta11" and (via == "sexo" or (choice and now == "espera")))


def expected_tasks(case, path):
    via, age, nation, now, family, doc, place = case
    if not path["ready"]:
        return []
    if nation == "duda":
        return ["nacionalidad"]
    if nation == "otro":
        return ["origen", "extranjeria"]
    if path["defer"]:
        return ["opciones", "luego"]
    if path["blocked"]:
        if family == "incierto":
            return ["revisar", "aclarar", "consulta"]
        if path["namepath"]:
            return ["facultad", "desacuerdo", "consulta"]
        return ["defensor", "alcance", "consulta"]
    if via == "hecho":
        tasks = []
    elif path["namepath"]:
        tasks = ["modelo-nombre", "oficina-nombre", "oir"]
    elif path["court"]:
        tasks = ["juzgado", "pruebas", "resolucion", "testimonio"]
    else:
        tasks = ["modelo-sexo", "cita", "primera", "segunda"]
    return tasks + ["inscripcion", "renovacion" if doc == "dni" else "primero",
                    "policia", "tgss", "inss", "tarjeta", "colegio", "pasaporte"]


class RouteTests(unittest.TestCase):
    form, result = Markup(guide["fragment"]), Markup(guide["result"])
    # Se leen las reglas CSS emitidas, no solo el diccionario que las originó.
    rules = {int(n): compile_rule(css) for css, n in re.findall(
        r"#ch-guia:where\((.+)\) \.cg-if-(\d+)\[hidden\]\{display:block!important\}",
        guide["selected"])}

    def visible(self, nodes, state):
        matches = {}

        def active(key):
            if key not in matches:
                matches[key] = self.rules[key](state)
            return matches[key]
        return [value for value, chain in nodes if all(active(key) for key in chain)]

    def test_selectores(self):
        self.assertEqual(set(self.rules), set(guide["rules"].values()))
        tests = {k: compile_rule(guide[k]) for k in expected(*([""] * 7))}
        groups = [("", *choices) for choices in GROUPS.values()]
        for case in product(*groups, ("", "MD")):
            state = answers(case[-1], *case[:-1])
            actual = {k: fn(state) for k, fn in tests.items()}
            path = expected(*case)
            self.assertEqual(actual, path, case)
            self.assertEqual(self.visible(self.form.tasks, state), expected_tasks(case, path), case)
            via, age, nation = case[:3]
            groups_shown = {"via"}
            if path["stage2"]:
                groups_shown.update(("edad", "nac"))
                if (via, age, nation) == ("ambos", "hasta11", "es"):
                    groups_shown.add("ahora")
            if path["stage3"] and path["family"]:
                groups_shown.add("familia")
            if path["stage4"] and path["eligible"]:
                groups_shown.update(("prov", "doc"))
            self.assertEqual(set(self.visible(self.form.controls, state)), groups_shown, case)

    def test_elegir_oficina_antes_de_indicar_provincia(self):
        pantalla = Markup(guide["p4"])
        aviso = "Podéis elegir la oficina del Registro Civil."
        provincia = "¿En qué provincia o ciudad autónoma vivís?"
        for caso in ("nombre a12 es acuerdo", "nombre a16 es", "ambos hasta11 es ahora unica",
                     "sexo a14 es acuerdo", "ambos a16 es"):
            with self.subTest(caso=caso):
                texto = " ".join(self.visible(pantalla.texts, answers(None, *caso.split())))
                self.assertLess(texto.index(aviso), texto.index(provincia))
                self.assertIn("incluso en otra provincia", texto)
                self.assertNotIn("primero hay que pedir permiso al juzgado", texto)
        for caso in ("ambos a12 es acuerdo", "sexo a12 es unica", "hecho a16 es",
                     "nombre a12 es opone", "ambos hasta11 es espera", "sexo a14 otro acuerdo"):
            with self.subTest(caso=caso):
                texto = " ".join(self.visible(pantalla.texts, answers(None, *caso.split())))
                self.assertNotIn(aviso, texto)
                self.assertEqual("primero hay que pedir permiso al juzgado" in texto,
                                 caso.startswith(("ambos a12", "sexo a12")))

    def test_oficina_y_juzgado_en_la_guia(self):
        for caso, norma, ancla in (("nombre a12", "lrc", "#a20"), ("nombre a16", "lrc", "#a20"),
                                  ("sexo a14", "ley", "#a4-6"), ("ambos a16", "ley", "#a4-6"),
                                  ("sexo a12", "ljv", "#a2-3"), ("ambos a12", "ljv", "#a2-3")):
            with self.subTest(caso=caso):
                estado = answers("MD", *caso.split(), "es", "acuerdo", "dni", ine="28")
                texto = " ".join(self.visible(self.result.texts, estado))
                enlaces = self.visible(self.result.links, estado)
                self.assertIn(guide[norma] + ancla, enlaces)
                self.assertIn("comparten edificio", texto)
                self.assertEqual("cualquier oficina del Registro Civil" in texto, norma != "ljv")
                self.assertEqual("Evitad presentar la misma solicitud" in texto, norma != "ljv")
                self.assertEqual("al juzgado que corresponde al domicilio" in texto, norma == "ljv")
                self.assertEqual("puede enviarlos a otra" in texto, norma == "lrc")
                self.assertEqual("solo da cita a personas empadronadas" in texto, caso == "ambos a16")

    def test_solo_nombre_sin_cambio_posterior(self):
        """El derecho y el criterio de uso son comunes. Cambia quién lo pide."""
        for age in GROUPS["edad"]:
            for place in ("XX", "AR", "CN", "MD"):
                with self.subTest(age=age, place=place):
                    # También cubre una respuesta familiar que quedó marcada al cambiar la edad.
                    state = answers(place, "nombre", age, "es", "dni",
                                    "opone" if age == "a16" else "acuerdo")
                    text = " ".join(self.visible(self.result.texts, state))
                    links = self.visible(self.result.links, state)
                    self.assertIn("ni comprometerse a hacerlo más adelante", text)
                    self.assertIn("Una persona no binaria", text)
                    self.assertIn("No hace falta demostrar que ya usa ese nombre.", text)
                    self.assertNotIn("por ahora", text)
                    self.assertNotIn("tampoco deberían", text)
                    for anchor in ("#a4-10", "#a5-3"):
                        self.assertIn(guide["ley"] + anchor, links)
                    self.assertIn(guide["instr"] + "#se-2", links)
                    self.assertIn(guide["lrc"] + "#a52", links)
                    self.assertEqual("Solicito la rectificación del nombre" in text, age == "a16")
                    self.assertEqual("Pedimos la rectificación del nombre" in text, age != "a16")
                    self.assertEqual(guide["lrc"] + "#a57" in links, age == "a16")
                    self.assertEqual("hacer el trámite en su nombre" in text, age != "a16")

    def test_limites_del_cambio_de_nombre(self):
        for route, solo, proof in (
                ("nombre a12 es opone", True, False),
                ("nombre hasta11 es incierto", True, False),
                ("ambos hasta11 es ahora acuerdo dni", False, True),
                ("ambos a12 es acuerdo dni", False, False),
                ("sexo a14 es acuerdo dni", False, False),
                ("nombre a16 otro", False, False),
                ("nombre a16 duda", False, False),
                ("hecho a16 es dni", False, False)):
            with self.subTest(route=route):
                state = answers("MD", *route.split())
                text = " ".join(self.visible(self.result.texts, state))
                self.assertEqual("Una persona no binaria" in text, solo)
                self.assertEqual("No hace falta demostrar que ya usa ese nombre." in text, proof)
                self.assertEqual("Solo el nombre por ahora" in text, "ahora" in route)

    def test_privacidad(self):
        class Privacy(HTMLParser):
            def __init__(self):
                super().__init__()
                self.ids = set()
                self.scripts = 0
                self.images = 0

            def handle_starttag(parser, tag, attrs):
                a = dict(attrs)
                if "id" in a:
                    self.assertNotIn(a["id"], parser.ids)
                    parser.ids.add(a["id"])
                if tag == "a":
                    if a["href"].startswith("mailto:"):
                        allowed = {"legal", "contacto", *guide["delegaciones"].values()}
                        self.assertIn(a["href"], {"mailto:"+alias+"@chrysallis.org" for alias in allowed})
                    else:
                        self.assertTrue(a["href"].startswith("https://"))
                    self.assertIn("noreferrer", a["rel"])
                if tag == "script":
                    parser.scripts += 1
                if tag == "form":
                    self.assertEqual(a["method"], "dialog")
                    self.assertNotIn("action", a)
                if tag == "input":
                    self.assertIn(a["type"], ("radio", "checkbox"))
                if tag == "img":
                    parser.images += 1
                    self.assertEqual(a["alt"], "Chrysallis")
                    self.assertEqual(a["src"], "data:image/png;base64," +
                                     base64.b64encode((SRC / "chrysallis-logo.png").read_bytes()).decode("ascii"))
                    self.assertNotIn("srcset", a)
                else:
                    self.assertNotIn("src", a)
                self.assertNotIn(tag, ("textarea", "iframe", "embed", "object"))

        for variant, scripts in (("index.html", 1), ("sin-js.html", 0)):
            file = SRC.parent / "dist" / variant
            if not file.exists():
                guide["build"]()
            html = file.read_text(encoding="utf-8")
            self.assertIn(guide["fragment"], html)
            self.assertIn(guide["style"], html)
            if scripts:
                self.assertIn(guide["js"], html)
            parser = Privacy()
            parser.feed(html)
            parser.close()
            self.assertEqual(parser.scripts, scripts)
            self.assertEqual(parser.images, 1)
            for term in ("localStorage", "sessionStorage", "sendBeacon", "fetch(",
                         "XMLHttpRequest", "document.cookie", "indexedDB", "@import"):
                self.assertNotIn(term, html)

    def test_publicacion(self):
        for nombre in ("index.html", "sin-js.html", "contenido.html",
                       "bloque.txt", "bloque-sin-js.txt"):
            with self.subTest(nombre=nombre):
                pagina = (SRC.parent / "dist" / nombre).read_text(encoding="utf-8")
                for texto in ("noindex", "borrador", "prototipo", "notas para la revisión",
                              "data-copy", "clipboard", "cg-feedback"):
                    self.assertNotIn(texto, pagina.casefold())
                self.assertIn("Sobre esta guía y sus fuentes", pagina)
                self.assertIn("Versión 1.0.4 · 31 de diciembre de 2026", pagina)
                self.assertNotIn("Propuesta de redacción", pagina)
                if nombre in ("index.html", "sin-js.html"):
                    self.assertIn('<meta name="referrer" content="no-referrer">', pagina)
                    self.assertIn('<link rel="canonical" href="https://chrysallis.org/guia-registro-civil/">', pagina)

    def test_lenguaje_familiar(self):
        portada = guide["intro"] + guide["p1"]
        self.assertIn("<span>Rectificación de nombre</span> <span>y <em>sexo registral</em></span>", portada)
        self.assertIn("¿Qué datos quiere rectificar tu hijo, hija o hije?", portada)
        self.assertNotIn("¿Qué quiere solicitar tu hijo", portada)
        self.assertIn("El sexo registral puede seguir igual, ahora y más adelante.", portada)
        self.assertIn("Pedir las dos cosas a la vez.", portada)
        self.assertIn("«Sexo» que aparece en el certificado de nacimiento", portada)
        self.assertNotIn("marcador", guide["fragment"].casefold())
        self.assertIn("Nombre y sexo registral", guide["planlabels"])
        self.assertIn("Solo sexo registral", guide["planlabels"])
        self.assertIn("Rectificar es corregir los datos que figuran en el Registro Civil.", guide["p1"])
        self.assertIn(guide["lrc"] + "#a91", guide["sources"])
        self.assertIn("este trámite se llama «cambio de nombre»", guide["nameflow"])
        self.assertIn("Rellenad la solicitud para rectificar el nombre", guide["nameflow"])
        self.assertIn("Quiere rectificar su nombre y su sexo registral.", guide["result"])
        self.assertNotIn("cambiar solo el nombre", guide["fragment"])
        self.assertNotIn("cambiar el sexo registral", guide["fragment"])
        self.assertNotIn("cambiar su sexo registral", guide["fragment"])
        self.assertNotIn("cambio de sexo registral", guide["fragment"])
        self.assertIn("«Sexo registral»", guide["sexflow"])
        self.assertIn("«rectificación del sexo»", guide["sexflow"])
        self.assertIn("¿Estáis de acuerdo con lo que quiere hacer?", guide["p3"])
        self.assertIn("no puede ir a la cita", guide["p3"])
        self.assertIn("No me contestan o tengo dudas", guide["p3"])

    def test_controles(self):
        self.assertCountEqual(self.form.radios, [
            ("cg-" + key, "cg-" + choice)
            for key, choices in GROUPS.items() for choice in choices])
        self.assertEqual(len(self.form.options), 53)
        self.assertEqual(len(dict(self.form.options)), 53)
        self.assertEqual({code for _, code in self.form.options}, set(guide["zonas"]))
        self.assertIn(("Prefiero no indicarla", "XX"), self.form.options)
        regions = {k: compile_rule(guide["region"](k)) for k in guide["zonas"]}
        for label, code in self.form.options:
            self.assertIn(label, guide["zonas"][code][1].split("|"))
            selected = [k for k, fn in regions.items() if fn(answers(code))]
            self.assertEqual(selected, [code], label)

    def test_modelos(self):
        examples = [
            ("nombre a12 es acuerdo", "cambio-de-nombre-Menor-de-16"),
            ("nombre a16 es opone", "cambio-de-nombre-Mayor-de-16"),
            ("ambos hasta11 es ahora unica", "cambio-de-nombre-Menor-de-16"),
            ("sexo a12 es unica", "judicial"),
            ("ambos a14 es acuerdo", "rectificacion-sexo-registral-14-a-16"),
            ("sexo a16 es incierto", "rectificacion-sexo-registral-mayor-16"),
            ("ambos hasta11 es espera acuerdo", None),
            ("ambos hasta11 es ahora opone", None),
            ("sexo a12 es opone", None),
            ("ambos a14 es incierto", None),
            ("nombre a14 otro acuerdo", None),
            ("nombre a14 duda unica", None),
            ("hecho a16 es acuerdo", None),
        ]
        for choices, model in examples:
            urls = self.visible(self.result.links, answers("XX", "dni", *choices.split()))
            actual = [u for u in urls if u == guide["judicial"] or u.startswith(guide["forms"])]
            target = []
            if model == "judicial":
                target = [guide["judicial"]]
            elif model:
                target = [guide["forms"] + model + "-Instruccion.pdf"]
            self.assertEqual(actual, target, choices)

    def test_enlaces_locales(self):
        rc = {z[2] for z in guide["zonas"].values()} | {guide["EUS"], guide["AR_SEXO"]}
        health = {z[1] for z in guide["salud"].values()}
        for label, code in self.form.options:
            for via, family in product(GROUPS["via"], ("opone", "acuerdo")):
                state = answers(code, via, "a14", "es", family, "dni")
                urls = self.visible(self.result.links, state)
                ok = family == "acuerdo" or via == "hecho"
                medical = [guide["salud"][code][1]] if ok else []
                offices = []
                if ok and via != "hecho":
                    if code == "PV" and via != "nombre":
                        offices.append(guide["EUS"])
                    else:
                        offices.append(guide["zonas"][code][2])
                    if code == "MD":
                        offices.append(guide["CITA"])
                    if code == "AR" and via != "nombre":
                        offices.append(guide["AR_SEXO"])
                case = (label, via, family)
                self.assertEqual([u for u in urls if u in rc], offices, case)
                self.assertEqual([u for u in urls if u in health], medical, case)


if __name__ == "__main__":
    unittest.main(verbosity=2)
