# guia-registro-civil

[Guía para familias](https://mousai.github.io/guia-registro-civil/) · [Versión sin JavaScript](https://mousai.github.io/guia-registro-civil/sin-js.html)

Prototipo independiente en español para revisar con familias y profesionales. Explica cómo cambiar el nombre o el marcador de género en el Registro Civil en España. Está pensado para familias de peques y adolescentes trans. El contenido está pendiente de revisión jurídica. No es una publicación oficial de Chrysallis ni de la Administración.

En las preguntas usamos **marcador de género** y explicamos cómo identificar ese dato en el certificado de nacimiento. En el paso de rellenar la solicitud mostramos también la etiqueta «Sexo registral» que aparece en los [modelos de Chrysallis](https://chrysallis.org/rectificacion-registral-de-la-mencion-relativa-al-sexo/).

## Primera revisión en Madrid

En la portada, pulsa **Ver el ejemplo de Madrid**. Imagina que tu hijo, hija o hije tiene 14 o 15 años, nacionalidad española y DNI. Quiere cambiar el nombre y el marcador de género en el Registro Civil. En casa estáis de acuerdo. La guía explica cómo pedirlo, qué pasará en las dos citas y qué documentos habrá que cambiar después. Los enlaces de otras comunidades y las situaciones más complejas son preliminares.

## Pruebas con familias ficticias

Las [13 situaciones simuladas](test_familias.py) sirven para comprobar qué preguntas, tareas y enlaces aparecen en cada caso. Todavía hace falta probar la guía con familias que no conozcan estos trámites.

Para repetir algunas pruebas, pulsa **Empezar de nuevo** y elige las respuestas de cada caso.

| Situación | Qué debería pasar |
| --- | --- |
| Como en el ejemplo de Madrid, pero una persona no puede ir a la cita. | Al elegir **Sí, estamos de acuerdo** se ven las mismas doce tareas y una frase para preguntar en la oficina cómo hacerlo. |
| Tengo la custodia y mi expareja no contesta. | **No me contestan o tengo dudas** indica qué buscar en la sentencia y qué preguntar antes de pedir cita. |
| Tiene 14 años, quiere cambiar el marcador de género y en casa hay desacuerdo. | **No hay acuerdo** explica qué es un defensor judicial y dónde preguntar. |
| Tiene 11 años y quiere hacer los dos cambios. | Puede elegir si quiere empezar por el nombre o esperar. |
| Tiene 16 años y quiere hacer el trámite por su cuenta. | La guía se salta la pregunta sobre el acuerdo familiar. Distingue la cita del Registro de la del DNI. |
| El cambio ya figura en el certificado de nacimiento. | **El Registro ya ha anotado el cambio** lleva a los pasos para actualizar los documentos. |

En una prueba con alguien que nunca haya hecho el trámite, deja que elija sin darle pistas. Pídele que te cuente con sus palabras qué haría mañana, quién tendría que ir y qué llevaría. Anota dónde dudó y qué palabra le hizo detenerse.

Para proponer correcciones, utiliza la ficha de **Notas para la revisión**. Usa solo casos ficticios. El repositorio es público. No publiques datos de menores, documentos ni capturas de expedientes.

## Privacidad

La página no pide nombres, fechas de nacimiento ni números de documento. Las respuestas y las marcas se mantienen en el formulario de la pestaña. La guía no las guarda en el navegador, en la URL ni en un servidor. No incorpora analítica, fuentes remotas ni recursos externos de carga automática. El alojamiento y los sitios enlazados aplican sus propias políticas. Un PDF guardado o impreso puede revelar el itinerario elegido.

## Generar y comprobar

Se necesita Python 3.9 o posterior, sin dependencias externas. Desde la raíz del proyecto ejecuta lo siguiente.

```sh
python3 src/build.py
python3 -m unittest -v
```

Abre `dist/index.html` en un navegador moderno. El archivo funciona también sin conexión salvo los enlaces externos. El contenido y las decisiones se generan en `src/build.py`. Los datos territoriales se mantienen en `src/local.py` y `src/salud.json`. La navegación de `src/steps.js` es opcional. Los estilos usan el selector CSS `:has()`.

Las pruebas comparan las reglas de visibilidad con una tabla de decisiones independiente, comprueban las tareas, las opciones territoriales y la selección de modelos. No certifican la vigencia de las normas ni la disponibilidad de las citas. Revisa los enlaces y los cambios de criterio antes de cada publicación.

## Publicación y WordPress

La rama `main` contiene las fuentes y las pruebas. GitHub Pages sirve la raíz de la rama `gh-pages`, que contiene `index.html`, `sin-js.html` y `.nojekyll`. Para actualizar la web, genera ambas páginas, pruébalas y copia los dos HTML de `dist/` a esa rama. Una actualización de `main` por sí sola no cambia la web pública.

El generador produce también `dist/bloque-sin-js.txt` para un bloque HTML personalizado y `dist/bloque.txt` con navegación opcional. Si el editor filtra etiquetas, integra por separado `contenido.html`, `estilos.css` y, si se desea, `pasos.js` a través del tema. Prueba primero en un entorno de ensayo. Verifica que el editor conserva el formulario, los atributos y los estilos, y que solo hay una instancia por página.
