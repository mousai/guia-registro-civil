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
