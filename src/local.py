# Códigos territoriales internos. Las URL cambian con frecuencia.
CITA = 'https://sede.mjusticia.gob.es/es/tramites/cita-previa-registro-civil'
DIRECTORIO = 'https://www.mjusticia.gob.es/BUSCADIR/ServletControlador?apartado=buscadorGeneral&lang=es_es'
REGISTRO = DIRECTORIO+'&tipo=RC'
EUS = 'https://www.justizia.eus/comparecencia-inicial-rectificacion-registral-sexo-acuerdo-ley-4-2023/webjus00-contentgen/es/'
AR_SEXO = 'https://sedejudicial.aragon.es/registro-civil/rectificacion-mencion-sexo/'
zonas = {
'AN': ('Andalucía', 'Almería|Cádiz|Córdoba|Granada|Huelva|Jaén|Málaga|Sevilla', 'https://www.juntadeandalucia.es/justicia/citaprevia/?idCliente=4', 'Cita previa de la Junta de Andalucía'),
'AR': ('Aragón','Huesca|Teruel|Zaragoza','https://sedejudicial.aragon.es/registro-civil/', 'Oficinas y trámites de Aragón'),
'AS': ('Principado de Asturias','Asturias', CITA, 'Consultar cita en la sede de Justicia'),
'IB': ('Illes Balears','Illes Balears', CITA, 'Consultar cita en la sede de Justicia'),
'CN': ('Canarias','Las Palmas|Santa Cruz de Tenerife','https://www.gobiernodecanarias.org/justicia/registrocivil/Cita/index.html','Cita y formularios de Canarias'),
'CB': ('Cantabria','Cantabria','https://sedejudicial.cantabria.es/tramites-y-servicios','Trámites y citas de Cantabria'),
'CM': ('Castilla-La Mancha','Albacete|Ciudad Real|Cuenca|Guadalajara|Toledo',CITA,'Consultar cita en la sede de Justicia'),
'CL': ('Castilla y León','Ávila|Burgos|León|Palencia|Salamanca|Segovia|Soria|Valladolid|Zamora',CITA,'Consultar cita en la sede de Justicia'),
'CT': ('Cataluña','Barcelona|Girona|Lleida|Tarragona','https://seujudicial.gencat.cat/es/que-cal-fer-si/vull-fer-gestions-al-registre-civil/altres-tramits/canvi-de-sexe-io-nom-llei-42023-de-28-de-febrer','Modelos y cita de la Generalitat de Catalunya'),
'EX': ('Extremadura','Badajoz|Cáceres',CITA,'Consultar cita en la sede de Justicia'),
'GA': ('Galicia','A Coruña|Lugo|Ourense|Pontevedra','https://www.xustiza.gal/servizos/para-a-cidadania/rexistro-civil/cita-previa-no-rexistro-civil','Cita previa de la Xunta de Galicia'),
'MD': ('Comunidad de Madrid','Madrid','https://www.comunidad.madrid/justicia/cita-previa-registros-civiles','Citas por oficina en la Comunidad de Madrid'),
'MC': ('Región de Murcia','Murcia',CITA,'Consultar cita en la sede de Justicia'),
'NC': ('Comunidad Foral de Navarra','Navarra','https://www.navarra.es/es/tramites/on/-/line/cita-previa-para-las-oficinas-del-registro-civil-en-navarra','Cita previa de Navarra'),
'PV': ('País Vasco','Araba / Álava|Bizkaia|Gipuzkoa','https://www.justizia.eus/registro-civil-cita-previa/webjus00-contentgen/es/','Cita previa en Euskadi'),
'RI': ('La Rioja','La Rioja','https://www.larioja.org/registro-civil/es','Oficinas y citas en La Rioja'),
'VC': ('Comunitat Valenciana','Alicante / Alacant|Castellón / Castelló|Valencia / València','https://registrocivil.gva.es/es/cita-previa','Cita previa de la Generalitat Valenciana'),
'CE': ('Ceuta','Ceuta',CITA,'Consultar cita en la sede de Justicia'),
'ML': ('Melilla','Melilla',CITA,'Consultar cita en la sede de Justicia'),
'XX': ('Sin provincia','Prefiero no indicarla',CITA,'Consultar cita en la sede de Justicia')
}

# Orden provincial del directorio del Ministerio. No deducirlo de la lista
# alfabética de la pantalla (hay nombres bilingües).
provincias_ine = (
    'Araba / Álava', 'Albacete', 'Alicante / Alacant', 'Almería', 'Ávila',
    'Badajoz', 'Illes Balears', 'Barcelona', 'Burgos', 'Cáceres',
    'Cádiz', 'Castellón / Castelló', 'Ciudad Real', 'Córdoba', 'A Coruña',
    'Cuenca', 'Girona', 'Granada', 'Guadalajara', 'Gipuzkoa',
    'Huelva', 'Huesca', 'Jaén', 'León', 'Lleida',
    'La Rioja', 'Lugo', 'Madrid', 'Málaga', 'Murcia',
    'Navarra', 'Ourense', 'Asturias', 'Palencia', 'Las Palmas',
    'Pontevedra', 'Salamanca', 'Santa Cruz de Tenerife', 'Cantabria', 'Segovia',
    'Sevilla', 'Soria', 'Tarragona', 'Teruel', 'Toledo',
    'Valencia / València', 'Valladolid', 'Bizkaia', 'Zamora', 'Zaragoza', 'Ceuta', 'Melilla',
)
ine = {p: f'{i:02d}' for i, p in enumerate(provincias_ine, 1)}
def directorio(codigo):
    return ('https://www.mjusticia.gob.es/BUSCADIR/ServletControlador?URL_ORIGEN='
            '&apartado=buscadorMunicipios&lang=es_es&origen=G&provincia='+codigo+'&tipo=RC')

# Contenido de contacto público de Chrysallis. Para las demás zonas, el
# canal general de la asociación. No reproducir teléfonos personales.
delegaciones = {
    'AN': 'andalucia', 'AR': 'aragon', 'CL': 'castillayleon', 'CM': 'castillalamancha',
    'VC': 'valencia', 'GA': 'galicia', 'CN': 'canarias', 'RI': 'larioja',
    'MD': 'madrid', 'ML': 'melilla', 'MC': 'murcia',
}

# Indicaciones para pedir cita. Las instrucciones que dependen del tipo de
# solicitud, la edad o una oficina concreta se añaden en el generador.
citas = {
    'AN': 'En la web de la Junta, elegid la oficina y el trámite. Después veréis las fechas. Tened a mano un correo electrónico para confirmar la cita. Revisad los datos de quien la pide antes de terminar.',
    'AR': 'En la página de Aragón buscad «Citas Registros Civiles de Zaragoza, Huesca y Teruel». Debajo de los trámites explican cuándo se abren las citas en cada ciudad. Para otras localidades, consultad el directorio.',
    'AS': 'Buscad el concejo que os interese y mirad el campo «Localidad». Por ejemplo, al elegir Allande sale la oficina de Tineo. Buscad esa oficina en la web de citas del Ministerio.',
    'IB': 'En el directorio, Ibiza y Mahón aparecen como Eivissa y Maó. Mirad dónde está la oficina y buscadla en la web de citas del Ministerio. Confirmad la dirección antes de desplazaros.',
    'CN': 'Antes de reservar, la web de Canarias pide que leáis las instrucciones y descarguéis el formulario. En «Ámbitos disponibles», elegid Las Palmas o Santa Cruz de Tenerife. Después buscad la oficina y el trámite.',
    'CB': 'La web de Cantabria ofrece cita por internet para Torrelavega y Laredo. Si vais a otra oficina, por ejemplo a la de Santander, buscad su teléfono en el directorio y preguntad cómo pedir cita.',
    'CM': 'Elegid el municipio que os interese en el directorio. La oficina puede estar en otro pueblo. Mirad qué pone en «Localidad» y buscad esa oficina en la web de citas.',
    'CL': 'En el directorio, elegid el municipio que os interese. La oficina puede estar en otra localidad. Buscad la localidad de la oficina en la web de citas del Ministerio y comprobad la dirección antes de salir.',
    'CT': 'En la página de la Generalitat, abrid el apartado que os corresponde y pulsad «Pedir día y hora». La cita es personal. Comprobad a nombre de quién se reserva.',
    'EX': 'Elegid el municipio que os interese en el directorio y mirad «Localidad» para saber dónde está la oficina. Buscad la localidad de la oficina en la web de citas.',
    'GA': 'En la página de la Xunta, buscad la oficina que os interese en «Rexistro Civil». Leed sus instrucciones antes de pulsar «Solicitar cita previa». Algunas oficinas piden que les escribáis por correo electrónico.',
    'MD': 'Elegid la oficina en la lista de la Comunidad de Madrid y comprobad para qué trámites da cita. En la capital, el Registro Civil Único y el Registro Civil Central están en sitios distintos. Revisad la dirección.',
    'MC': 'Buscad el municipio que os interese en el directorio y mirad dónde está la oficina. Por ejemplo, si elegís Abanilla veréis la de Cieza. Buscad esa localidad en la web de citas del Ministerio.',
    'NC': 'En la web de Navarra, abrid «Hacer la solicitud» y pulsad «Solicitar cita». También podéis consultar los teléfonos y correos de las oficinas de Pamplona, Aoiz, Estella, Tafalla y Tudela.',
    'PV': 'En Justizia, consultad qué tipo de cita da la oficina que os interese. Si no veis una opción para la rectificación del nombre por identidad sexual, preguntad antes de reservar.',
    'RI': 'En la web de La Rioja, buscad Logroño, Calahorra o Haro. Cada oficina tiene su horario y su forma de atender. Si necesitáis cita, seguid el enlace «Petición on-line de cita previa».',
    'VC': 'Buscad la oficina que os interese en el portal de la Generalitat. Fijaos en el nombre del trámite. Si no lo encontráis, llamad a la oficina antes de reservar otra cita.',
    'CE': 'La ficha de la oficina de la plaza de España incluye los teléfonos y, en «Información adicional», el correo electrónico. Si no veis el trámite en la web de citas, preguntad a la oficina cómo pedirla.',
    'ML': 'En la ficha del edificio V Centenario, torre norte, buscad el teléfono que dice «Registro». Si no encontráis el trámite en la web de citas, llamad a ese número.',
    'XX': 'En el directorio podéis escribir el municipio. En la web de citas del Ministerio elegid «Tramitación On-line sin Certificado Digital». Si no aparece la oficina o el trámite, preguntad a la oficina cómo pedir cita.',
}

# Ejemplos dentro de la provincia seleccionada, comprobados en el directorio.
ejemplos = {
    '02': ('Abengibre', 'Casas-Ibáñez'), '09': ('Abajas', 'Briviesca'),
    '06': ('Acedera', 'Villanueva de la Serena'), '10': ('Abadía', 'Plasencia'),
}
