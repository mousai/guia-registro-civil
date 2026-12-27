"""Casos ficticios de familias en España. Ejecutar python3 test_familias.py."""
import unittest

import test_routes as rutas


NOMBRE = ["modelo-nombre", "oficina-nombre", "oir"]
JUZGADO = ["juzgado", "pruebas", "resolucion", "testimonio"]
REGISTRO = ["modelo-sexo", "cita", "primera", "segunda"]
SERVICIOS = ["policia", "tgss", "inss", "tarjeta", "colegio", "pasaporte"]
PRIMER_DNI = ["inscripcion", "primero"] + SERVICIOS
RENOVACION = ["inscripcion", "renovacion"] + SERVICIOS


class Familias(unittest.TestCase):
    lector = rutas.RouteTests()

    def comprobar(self, respuestas, pasos, zona=None):
        """Comprueba que se pide solo lo que ha respondido la familia."""
        radios = respuestas.split()
        estado = rutas.answers(zona, *radios)
        grupos = {opcion: grupo for grupo, valores in rutas.GROUPS.items()
                  for opcion in valores}
        preguntas = {grupos[opcion] for opcion in radios}
        if zona:
            preguntas.add("prov")
        visibles = self.lector.visible
        self.assertEqual(set(visibles(self.lector.form.controls, estado)), preguntas)
        self.assertEqual(visibles(self.lector.form.tasks, estado), pasos)
        return visibles(self.lector.result.links, estado)

    def test_nombre_ahora(self):
        """Tiene 9 años, quiere empezar por el nombre y puedo decidir sin otra firma."""
        enlaces = self.comprobar("ambos hasta11 es ahora unica nodni",
                                 NOMBRE + PRIMER_DNI, "AN")
        self.assertIn(rutas.guide["zonas"]["AN"][2], enlaces)
        self.assertNotIn(rutas.guide["judicial"], enlaces)

    def test_esperar(self):
        """Tiene 11 años y prefiere esperar para pedir los dos cambios juntos."""
        enlaces = self.comprobar("ambos hasta11 es espera", ["opciones", "luego"])
        self.assertNotIn(rutas.guide["citapol"], enlaces)

    def test_nombre_sin_acuerdo(self):
        """Mi hija de 13 años quiere cambiar solo el nombre y su otro progenitor se opone."""
        self.comprobar("nombre a12 es opone", ["facultad", "desacuerdo", "consulta"])

    def test_defensor_judicial(self):
        """Tiene 12 años y uno de nosotros se opone a que cambie el marcador de género."""
        enlaces = self.comprobar("sexo a12 es opone", ["defensor", "alcance", "consulta"])
        self.assertNotIn(rutas.guide["judicial"], enlaces)

    def test_sin_respuesta(self):
        """Mi hijo de 15 años pide los dos cambios y el otro progenitor no contesta."""
        self.comprobar("ambos a14 es incierto", ["revisar", "aclarar", "consulta"])

    def test_aprobacion_judicial(self):
        """Vivimos en Bilbao y apoyamos los dos cambios que pide nuestra hija de 13 años."""
        enlaces = self.comprobar("ambos a12 es acuerdo dni", JUZGADO + RENOVACION, "PV")
        self.assertIn(rutas.guide["judicial"], enlaces)
        self.assertNotIn(rutas.guide["EUS"], enlaces)

    def test_madrid(self):
        """En Madrid vamos a acompañar a nuestro hijo de 14 años a pedir los dos cambios."""
        enlaces = self.comprobar("ambos a14 es acuerdo dni", REGISTRO + RENOVACION, "MD")
        self.assertIn(rutas.guide["zonas"]["MD"][2], enlaces)
        self.assertIn(rutas.guide["citapol"], enlaces)
        self.assertIn("https://sede.comunidad.madrid/prestacion-social/tarjeta-sanitaria", enlaces)

    def test_solo_nombre(self):
        """En Zaragoza, nuestra hija de 15 años quiere cambiar el nombre sin tocar el marcador de género."""
        enlaces = self.comprobar("nombre a14 es acuerdo dni", NOMBRE + RENOVACION, "AR")
        self.assertNotIn(rutas.guide["AR_SEXO"], enlaces)

    def test_nombre_desde_los_16(self):
        """Mi hijo de 16 años quiere pedir solo el cambio de nombre y preferimos omitir la provincia."""
        self.comprobar("nombre a16 es dni", NOMBRE + RENOVACION, "XX")

    def test_sin_permiso_parental(self):
        """En Vitoria, nuestra hija de 17 años quiere cambiar el marcador de género por su cuenta."""
        enlaces = self.comprobar("sexo a16 es dni", REGISTRO + RENOVACION, "PV")
        self.assertIn(rutas.guide["EUS"], enlaces)

    def test_ya_inscrito(self):
        """En Barcelona ya inscribimos el cambio y queremos renovar el DNI de nuestra hija de 13 años."""
        enlaces = self.comprobar("hecho a12 es dni", RENOVACION, "CT")
        self.assertIn(rutas.guide["salud"]["CT"][1], enlaces)
        self.assertNotIn(rutas.guide["zonas"]["CT"][2], enlaces)

    def test_otra_nacionalidad(self):
        """Nuestro hijo de 15 años vive en España pero solo tiene la nacionalidad de otro país."""
        self.comprobar("ambos a14 otro", ["origen", "extranjeria"])

    def test_nacionalidad_por_confirmar(self):
        """Nuestra hija de 10 años quiere cambiar su nombre y no sabemos si tiene nacionalidad española."""
        self.comprobar("nombre hasta11 duda", ["nacionalidad"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
