# guia-registro-civil

[Guía para familias](https://mousai.github.io/guia-registro-civil/) · [Versión sin JavaScript](https://mousai.github.io/guia-registro-civil/sin-js.html)

Prototipo independiente en español para revisar con familias y profesionales. Trata el cambio de nombre y la rectificación del sexo registral de menores trans en España. El contenido está pendiente de revisión jurídica. No es una publicación oficial de Chrysallis ni de la Administración.

## Primera revisión en Madrid

En la portada, pulsa **Ver el ejemplo de Madrid**. El ejemplo ficticio corresponde a una persona de 14 o 15 años con nacionalidad española y DNI, acuerdo familiar y solicitud de ambos cambios. Recorre la presentación, las comparecencias, la inscripción y las gestiones posteriores. Los enlaces de otras comunidades y las situaciones más complejas son preliminares.

- Prueba también el recorrido normal con las mismas respuestas. Debe mostrar las mismas doce tareas.
- Cambia la respuesta sobre el acuerdo familiar a **Hay oposición**. La guía debe pasar a la consulta sobre el defensor judicial sin dar por resuelto el desacuerdo.
- Selecciona **El cambio ya está inscrito** para ir directamente a la actualización de la documentación.

Para proponer correcciones, utiliza la ficha de **Notas para la revisión**. Usa solo casos ficticios. El repositorio es público. No publiques datos de menores, documentos ni capturas de expedientes.

## Privacidad

La página no pide nombres, fechas de nacimiento ni números de documento. Las respuestas y las marcas se mantienen en el formulario de la pestaña. La guía no las guarda en el navegador, en la URL ni en un servidor. No incorpora analítica, fuentes remotas ni recursos externos de carga automática. El alojamiento y los sitios enlazados aplican sus propias políticas. Un PDF guardado o impreso puede revelar el itinerario elegido.

## Generar y comprobar

Se necesita Python 3.9 o posterior, sin dependencias externas. Desde la raíz del proyecto ejecuta lo siguiente.

```sh
python3 src/build.py
python3 test_routes.py
```

Abre `dist/index.html` en un navegador moderno. El archivo funciona también sin conexión salvo los enlaces externos. El contenido y las decisiones se generan en `src/build.py`. Los datos territoriales se mantienen en `src/local.py` y `src/salud.json`. La navegación de `src/steps.js` es opcional. Los estilos usan el selector CSS `:has()`.

Las pruebas comparan las reglas de visibilidad con una tabla de decisiones independiente, comprueban las tareas, las opciones territoriales y la selección de modelos. No certifican la vigencia de las normas ni la disponibilidad de las citas. Revisa los enlaces y los cambios de criterio antes de cada publicación.

## Publicación y WordPress

La rama `main` contiene las fuentes y las pruebas. GitHub Pages sirve la raíz de la rama `gh-pages`, que contiene `index.html`, `sin-js.html` y `.nojekyll`. Para actualizar la web, genera ambas páginas, pruébalas y copia los dos HTML de `dist/` a esa rama. Una actualización de `main` por sí sola no cambia la web pública.

El generador produce también `dist/bloque-sin-js.txt` para un bloque HTML personalizado y `dist/bloque.txt` con navegación opcional. Si el editor filtra etiquetas, integra por separado `contenido.html`, `estilos.css` y, si se desea, `pasos.js` a través del tema. Prueba primero en un entorno de ensayo. Verifica que el editor conserva el formulario, los atributos y los estilos, y que solo hay una instancia por página.
