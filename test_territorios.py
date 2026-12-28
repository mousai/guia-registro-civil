"""Direcciones del Registro, sanidad, centros y apoyo en las 52 zonas."""
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit
import unittest

from test_routes import RouteTests as _Tests, answers, guide

guide_tests = _Tests()
del _Tests  # Evitar que unittest repita las pruebas de test_routes.

# Tabla independiente del orden de las opciones, con códigos del directorio.
MAPA = {
    'AN': '04 Almería|11 Cádiz|14 Córdoba|18 Granada|21 Huelva|23 Jaén|29 Málaga|41 Sevilla',
    'AR': '22 Huesca|44 Teruel|50 Zaragoza',
    'AS': '33 Asturias', 'IB': '07 Illes Balears',
    'CN': '35 Las Palmas|38 Santa Cruz de Tenerife', 'CB': '39 Cantabria',
    'CM': '02 Albacete|13 Ciudad Real|16 Cuenca|19 Guadalajara|45 Toledo',
    'CL': '05 Ávila|09 Burgos|24 León|34 Palencia|37 Salamanca|40 Segovia|42 Soria|47 Valladolid|49 Zamora',
    'CT': '08 Barcelona|17 Girona|25 Lleida|43 Tarragona',
    'EX': '06 Badajoz|10 Cáceres', 'GA': '15 A Coruña|27 Lugo|32 Ourense|36 Pontevedra',
    'MD': '28 Madrid', 'MC': '30 Murcia', 'NC': '31 Navarra',
    'PV': '01 Araba / Álava|48 Bizkaia|20 Gipuzkoa', 'RI': '26 La Rioja',
    'VC': '03 Alicante / Alacant|12 Castellón / Castelló|46 Valencia / València',
    'CE': '51 Ceuta', 'ML': '52 Melilla',
}
PROVINCIAS = {p[3:]: (area, p[:2]) for area, group in MAPA.items() for p in group.split('|')}
EMAIL = dict(AN='andalucia', AR='aragon', CL='castillayleon', CM='castillalamancha',
             GA='galicia', CN='canarias', RI='larioja', VC='valencia', MD='madrid',
             MC='murcia', ML='melilla')


class Menus(HTMLParser):
    def __init__(self):
        super().__init__()
        self.options = {}
        self.menu = None
        self.feed(guide['fragment'])
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'select':
            self.menu = a['id']
            self.options[self.menu] = []
        if tag == 'option' and a.get('value'):
            self.options[self.menu].append((a['value'], a.get('data-z'), a.get('data-p')))


def enlaces(area, num, ruta):
    return guide_tests.visible(guide_tests.result.links, answers(area, *ruta.split(), ine=num))


def directorios(links):
    return [parse_qs(urlsplit(url).query).get('provincia') for url in links
            if 'apartado=buscadorMunicipios' in url]


def salud(area):
    return guide['salud'][area][1::3]


class Territorios(unittest.TestCase):
    def test_selectores_de_provincia(self):
        menus = Menus().options
        real = menus['cg-prov']
        demo = menus['cg-demo-prov']
        self.assertEqual(len(PROVINCIAS), 52)
        self.assertEqual(len(MAPA), 19)
        self.assertEqual(len(real), 53)
        self.assertEqual(real[-1], ('Prefiero no indicarla', 'XX', ''))
        self.assertEqual({p: (z, i) for p,z,i in real[:-1]}, PROVINCIAS)
        self.assertEqual(demo, [(p, None, None) for p,_,_ in real[:-1]])
        self.assertEqual({i for _,i in PROVINCIAS.values()}, {f'{i:02d}' for i in range(1,53)})

    def test_directorios_y_recursos(self):
        salud_total = {url for z in guide['salud'] for url in salud(z)}
        centros = {value[0] for value in guide['educacion'].values()}
        for p,(area,num) in PROVINCIAS.items():
            for route in ('ambos a14 es acuerdo dni', 'sexo a16 es dni',
                          'nombre hasta11 es unica nodni', 'ambos a12 es acuerdo dni',
                          'hecho a14 es dni'):
                with self.subTest(provincia=p, caso=route):
                    links = enlaces(area, num, route)
                    self.assertEqual(directorios(links), [] if route.startswith('hecho') else [[num]])
                    self.assertEqual([u for u in links if u in salud_total], salud(area))
                    self.assertEqual([u for u in links if u in centros], [guide['educacion'][area][0]])
                    alias=EMAIL.get(area, 'contacto')
                    self.assertEqual([u for u in links if u.startswith('mailto:') and 'legal@' not in u],
                                     ['mailto:'+alias+'@chrysallis.org'])
                    if route.startswith(('hecho','ambos a12')):
                        citas={z[2] for z in guide['zonas'].values()} | {guide['AR_SEXO'], guide['EUS']}
                        self.assertTrue(citas.isdisjoint(links))

    def test_sin_territorio_y_respuestas_anteriores(self):
        for area,num in PROVINCIAS.values():
            for case in ('ambos a14 es incierto dni','nombre a12 es opone dni',
                         'sexo a14 otro acuerdo dni', 'sexo hasta11 es acuerdo dni'):
                self.assertEqual(enlaces(area, num, case), enlaces(None, None, case))
        general=enlaces('XX',None,'ambos a14 es acuerdo dni')
        self.assertFalse(directorios(general))
        self.assertIn(guide['REGISTRO'],general)
        self.assertIn(guide['CITA'],general)
        self.assertIn('mailto:contacto@chrysallis.org',general)
        for area in MAPA:
            self.assertNotIn(guide['salud'][area][1],general)
            self.assertNotIn(guide['educacion'][area][0],general)

    def test_directorio_nacional(self):
        for area, num in [*PROVINCIAS.values(), ('XX', None)]:
            for caso in ('nombre a12', 'ambos a14', 'sexo a16'):
                with self.subTest(provincia=num, caso=caso):
                    links = enlaces(area, num, caso+' es acuerdo dni')
                    self.assertEqual(links.count(guide['REGISTRO']), 1)
                    self.assertIn(guide['salud'][area][1], links)
            for caso in ('ambos a12', 'hecho a16'):
                links = enlaces(area, num, caso+' es acuerdo dni')
                # Sin provincia se conserva el buscador para comprobar la resolución judicial.
                self.assertEqual(links.count(guide['REGISTRO']), int(area=='XX' and caso=='ambos a12'))

    def test_recursos_de_familias(self):
        fenicia = "https://ceipconstitucion.educacion.es/documents/d/ceip-constitucion/acceso_fenicia_tutor_legal"
        sescam = "https://sanidad.castillalamancha.es/ciudadanos/tarjetasanitaria/informacion/como-conseguir-la-tarjeta-sanitaria"
        for area, num in PROVINCIAS.values():
            links = enlaces(area, num, 'hecho a14 es dni')
            self.assertEqual(links.count(fenicia), int(area in ('CE', 'ML')))
            self.assertEqual(links.count(sescam), int(area == 'CM'))
            self.assertFalse(any('/printpdf/173' in u or 'Manual%2BFenicia' in u for u in links))
        self.assertNotIn('PDF', guide['salud']['CM'][2])

    def test_ayuda_escolar_por_territorio(self):
        destinos = {
            'AR': 'https://educa.aragon.es/-/video-sigad-didactica-familias',
            'IB': 'https://www.iessarenal.net/wp-content/uploads/sites/182/2024/03/MANUAL-DUS-DEL-GESTIB-Families.pdf#page=18',
            'MC': 'https://tiernogalvan.com/acceso-mirador/#accesomirador',
        }
        for area, num in PROVINCIAS.values():
            links = enlaces(area, num, 'hecho a14 es dni')
            for zona, destino in destinos.items():
                self.assertEqual(links.count(destino), int(area == zona))
            self.assertFalse(any('suportgestib.caib.es/' in u or 'EDUCARM_MIRADOR' in u for u in links))

    def test_casos_de_oficinas(self):
        for label,(area,num) in PROVINCIAS.items():
            links=enlaces(area,num,'ambos a14 es acuerdo dni')
            self.assertEqual(any('NOTA%2BACLARATORIA' in u for u in links), num=='46',label)
            self.assertEqual(any('torrejon-ardoz' in u for u in links), num=='28',label)
            self.assertEqual(any('OtrosTramites' in u for u in links),area=='CN',label)
            self.assertEqual(guide['EUS'] in links,area=='PV',label)
            self.assertEqual(guide['AR_SEXO'] in links,area=='AR',label)
            self.assertIn(guide['salud'][area][3],guide['fragment'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
