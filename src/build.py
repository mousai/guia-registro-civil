"""Genera un único documento estático. Python 3.9+, sin dependencias."""
from pathlib import Path
import json, unicodedata
from html import escape
from local import zonas, CITA, REGISTRO, EUS, AR_SEXO, DIRECTORIO
src = Path(__file__).resolve().parent
dest = src.parent/'dist'
dest.mkdir(exist_ok=True)
read = lambda file: (src/file).read_text(encoding="utf-8")
salud = json.loads(read('salud.json'))
salud['XX'] = ['Sistema Nacional de Salud','https://www.sanidad.gob.es/areas/saludDigital/tarjetaSanitariaSNS/home.htm','Información sobre la tarjeta sanitaria']
assert zonas.keys()==salud.keys()

def link(url, label):
    return f'<a href="{escape(url,quote=True)}" target="_blank" rel="noopener noreferrer">{label}<span aria-hidden="true" class="cg-ext">↗</span></a>'
def par(s): return f'<p>{s}</p>'
def note(s): return f'<p class="cg-note">{s}</p>'
def call(s): return f'<div class="cg-call">{s}</div>'
def listof(*items): return '<ul>'+''.join('<li>'+x+'</li>' for x in items)+'</ul>'
def task(key,title,body):
    return f'''<section class="cg-task" id="cg-{key}">
<h4><label><input type="checkbox" autocomplete="off"><span>{title}</span></label></h4>
<div class="cg-info">{body}</div></section>'''
def phase(s): return '<h3 class="cg-phase">'+s+'</h3>'

# El selector de cada fragmento se genera una sola vez. No hay un segundo
# motor de decisiones en JavaScript. Cada regla es un predicado sobre el formulario.
rules={}
def checked(*ids): return ':has('+','.join('#cg-'+i+':checked' for i in ids)+')'
def either(*conditions): return ':is('+','.join(conditions)+')'
def inv(condition): return ':not('+condition+')'
def when(cond, body):
    num=rules.setdefault(cond,len(rules)+1)
    return f'<div hidden class="cg-if cg-if-{num}">{body}</div>\n'
def region(code):return ':has(option[data-z="'+code+'"]:checked)'
name,sex,both,done=[checked(k) for k in ('nombre','sexo','ambos','hecho')]
kid,young,teen,older=[checked(k) for k in ('hasta11','a12','a14','a16')]
spanish,foreign,doubt=[checked(k) for k in ('es','otro','duda')]
ok,only,against,unknown=[checked(k) for k in ('acuerdo','unica','opone','incierto')]
hasid,noid=[checked(k) for k in ('dni','nodni')]
under16=checked('hasta11','a12','a14')
marker=checked('sexo','ambos')
request=checked('nombre','sexo','ambos')
limited=kid+marker
defer=kid+either(sex,both+checked('espera'))
namepath=either(name,kid+both+checked('ahora'))
court=young+marker
registry=checked('a14','a16')+marker
change=either(namepath,court,registry)
represented=under16+change
allowed=either(older,checked('acuerdo','unica'))
eligible=spanish+either(done,change+allowed)
blocked=spanish+represented+checked('opone','incierto')
family=spanish+either(change,done)
stage2=checked('nombre','sexo','ambos','hecho')
stage3=stage2+checked('hasta11','a12','a14','a16')+checked('es','otro','duda')+either(inv(kid+both+spanish),checked('ahora','espera'))
stage4=stage3+either(inv(family),checked('acuerdo','unica','opone','incierto'))
ready=stage4+':has(#cg-prov option[data-z]:checked)'+either(inv(eligible),checked('dni','nodni'))
# Iconos decorativos, sin activos ni peticiones externas.
paths={
'pen':'<path d="M5 19l4-1L20 7a2.83 2.83 0 0 0-4-4L5 14l-1 5ZM14 5l4 4M3 22h18"/>',
'id':'<rect x="2" y="4" width="20" height="16" rx="3"/><circle cx="8" cy="10" r="2"/><path d="M5 16c0-3 6-3 6 0M14 9h5m-5 4h4"/>',
'file':'<path d="M13 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V9l-7-7Zm0 0v7h7M8 13h8m-8 4h5"/>',
'check':'<path d="M20 11v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h10M8 11l4 4 9-11"/>',
'arrow':'<path d="M4 12h16m-7-7 7 7-7 7"/>',
'back':'<path d="M20 12H4m7 7-7-7 7-7"/>',
'lock':'<rect x="4" y="10" width="16" height="12" rx="3"/><path d="M7 10V7a5 5 0 0 1 10 0v3M12 15v2"/>',
'help':'<circle cx="12" cy="12" r="9.5"/><path d="M9 9a3 3 0 1 1 4.5 2.6C12 12.5 12 13 12 14m0 3h.01"/>',
'print':'<path d="M6 9V3h12v6M6 18H2v-8a2 2 0 0 1 2-2h16a2 2 0 0 1 2 2v8h-4M6 14h12v8H6zM17 11h1"/>',
'reset':'<path d="M3 5v6h6M3 11a9 9 0 1 1 2 7"/>',
}
def icon(k):return f'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths[k]}</svg>'
def opt(group,key,title,desc='',symbol=''):
    pic = f'<span class="cg-sym cg-{symbol}">{icon(symbol)}</span>' if symbol else ''
    desc = f'<small>{desc}</small>' if desc else ''
    return f'''<label class="cg-option">{pic}<span class="cg-txt"><strong>{title}</strong>{desc}</span>
<input autocomplete="off" type="radio" name="cg-{group}" id="cg-{key}" value="{key}"></label>\n'''
def group(title,options,desc='',columns=False,sub=False):
    return f'''<fieldset class="cg-field{' cg-sub' if sub else ''}"><legend>{title}</legend>
{par(desc) if desc else ''}<div class="cg-opts{' cg-grid' if columns else ''}">{options}</div></fieldset>'''
def panel(n,tag,body):
    return f'''<section class="cg-page" data-n="{n}" aria-label="{tag}" tabindex="-1">
<div class="cg-stage"><span>Paso {n} de 4</span><span>{tag}</span></div>
<div class="cg-bars" aria-hidden="true">{''.join('<i class="cg-lit"></i>' if i<=n else '<i></i>' for i in range(1,5))}</div>
{body}</section>'''
def sortkey(s):return unicodedata.normalize("NFD",s[0]).encode("ascii","ignore").lower()
provinces=sorted([(p,c) for c,(_,ps,*_) in zonas.items() if c!='XX' for p in ps.split('|')],key=sortkey)
assert len(provinces)==len(set(p for p,_ in provinces))==52
options=''.join(f'<option data-z="{c}" value="{p}">{p}</option>' for p,c in provinces+[('Prefiero no indicarla','XX')])
p1=panel(1,'Trámite',group('¿Qué quiere cambiar?',
    opt('via','nombre','Solo el nombre','Mantener el sexo que figura en el Registro Civil.','pen')+
    opt('via','ambos','El nombre y el sexo registral','Solicitar los dos cambios a la vez.','id')+
    opt('via','sexo','Solo el sexo registral','Conservar el nombre actual.','file')+
    opt('via','hecho','El cambio ya está inscrito','Actualizar el DNI, la tarjeta sanitaria y otros datos.','check'),
    'Elige la opción que quiere la persona menor de edad.')+
    '<div class="cg-sample cg-js"><button type="button" class="cg-link" data-sample>Ver el ejemplo de Madrid</button><small>14 o 15 años · Nacionalidad española · Ambos cambios · Acuerdo familiar · Con DNI</small></div>')
p2=when(stage2,panel(2,'Edad y nacionalidad',
    group('¿Qué edad tiene?',opt('edad','hasta11','Menos de 12 años')+opt('edad','a12','12 o 13 años')+opt('edad','a14','14 o 15 años')+opt('edad','a16','16 o 17 años'),'Indica la edad actual. Si cumple años entre trámites, vuelve a comprobar los pasos pendientes.',True)+
    group('¿Tiene nacionalidad española?',opt('nac','es','Sí')+opt('nac','otro','No')+opt('nac','duda','No lo sé'),'Si tiene doble nacionalidad y una es española, marca «Sí».',True,True)+
    when(kid+both+spanish, group('¿Quiere cambiar solo el nombre por ahora?',opt('ahora','ahora','Sí, solo el nombre')+opt('ahora','espera','No o aún hay dudas'),'Antes de los 12, la Ley 4/2023 no prevé la rectificación del sexo registral por esta vía.',True,True))))
p3=when(stage3,panel(3,'Familia',
    when(family,
       when(under16+change,note('La custodia, incluso si es exclusiva, no determina por sí sola quién puede decidir. Revisa la patria potestad o la tutela.'))+
       when(older+change,note('A los 16 o 17 años puede hacer esta solicitud en el Registro Civil por sí misma. Esta pregunta solo afecta a trámites posteriores, como el pasaporte.'))+
       when(done,note('El cambio ya consta en el Registro. Esta pregunta sirve para el DNI y el pasaporte, que tienen sus propias reglas.'))+
       group('¿Hay acuerdo con lo que quiere la persona menor?',
       opt('familia','acuerdo','Sí, hay acuerdo','Quienes deben intervenir apoyan la decisión de la persona menor.')+
       opt('familia','unica','Una sola persona puede decidir','Tiene esa facultad para este trámite y puede acreditarla.')+
       opt('familia','opone','Hay oposición','Al menos una de las personas que deben intervenir se opone.')+
       opt('familia','incierto','Falta alguien o no está claro','No contesta, no se puede contactar o hay dudas sobre quién decide.')))+
    when(foreign,'<h3>Documentos de otro país</h3>'+par('La vía depende del país de nacionalidad y de los documentos que se quieran actualizar. La guía te indicará qué consultar en España. No hace falta detallar la situación familiar aquí.'))+
    when(doubt,'<h3>Primero, confirma la nacionalidad</h3>'+par('No hace falta indicar datos de la familia. En la guía encontrarás dónde consultar qué vía corresponde.'))+
    when(spanish+defer,'<h3>El cambio de sexo registral tendrá que esperar</h3>'+par('Antes de los 12 años la vía ordinaria no está prevista, incluso si hay acuerdo familiar. Puedes continuar para ver qué opciones habrá más adelante.'))))
p4=when(stage4,panel(4,'Lugar y documentos',
    f'''<label class="cg-q" for="cg-prov">¿En qué provincia vivís?</label>
<p>Usamos la provincia o ciudad autónoma para mostrar los servicios de vuestra comunidad.</p>
<select autocomplete="off" id="cg-prov"><option value="">Elige una provincia o ciudad</option>{options}</select>'''+
    when(eligible,group('¿Tiene ya DNI español?',opt('doc','dni','Sí, ya tiene')+opt('doc','nodni','Todavía no'),'Así distinguimos la renovación de la primera expedición.',True,True))+
    when(blocked,note('La guía se centrará en cómo resolver la situación familiar antes de preparar la solicitud.'))+
    when(eligible+hasid,note('No hace falta indicar el número de DNI.'))+
    when(eligible+noid+checked('a14','a16'),note('Desde los 14 años el DNI es obligatorio para quien tiene nacionalidad española y reside en España. Consulta con la Policía si aún no lo tiene.'))))
# Fuentes y enlaces prácticos
boe='https://www.boe.es/buscar/act.php?id=BOE-A-'
ley=boe+'2023-5366'
instr=boe+'2023-13287'
lrc=boe+'2011-12628'
ljv=boe+'2015-7391'
cc=boe+'1889-4763'
lo=boe+'2025-76'
cert='https://sede.mjusticia.gob.es/es/tramites/certificado-nacimiento'
cb='https://chrysallis.org/'
forms=cb+'wp-content/uploads/2023/06/Modelo-solicitud-'
judicial=cb+'procedimiento-de-jurisdiccion-voluntaria-para-personas-de-12-a-14/'
contact=link('mailto:legal@chrysallis.org','legal@chrysallis.org')
courtloc=link(DIRECTORIO,'Buscar tribunal por municipio')
localrc=link(REGISTRO,'Localizar el Registro Civil')
interior='https://www.interior.gob.es/opencms/es/servicios-al-ciudadano/tramites-y-gestiones/'
dnidoc=interior+'dni/documentacion-necesaria-para-su-tramitacion/'
citapol='https://www.citapreviadnie.es/'
ss='https://www.seg-social.es/wps/portal/wss/internet/'
inss=ss+'OficinaSeguridadSocial'
def model(path,txt):return link(forms+path+'-Instruccion.pdf',txt+' (PDF)')
def loclinks():
    s=''
    for k,(nombre,_,url,etiqueta) in zonas.items():
        local=par(link(url,etiqueta))
        if k=='PV':
            local=when(either(namepath,court),local)+when(registry,par('Para la primera comparecencia, pide cita por correo electrónico en la dirección de la oficina elegida. '+link(EUS,'Correos oficiales de JustiziaEus')))
        if k=='AR':local+=when(registry,par(link(AR_SEXO,'Indicaciones de Aragón para la rectificación del sexo')))
        if k=='CT':local+=when(either(registry,namepath),par('Si no figura un modelo para su edad y trámite, consultad con la oficina antes de reservar.'))
        if k=='CN':local+=par('Comprueba qué formulario debes preparar antes de reservar.')
        if k=='MD':
            local+=par('El Registro Civil Único de Madrid y el Registro Civil Central son oficinas distintas. Comprueba el nombre de la oficina, la dirección y el trámite en el justificante. Si no aparece la opción que necesitas, pregunta a la oficina antes de reservar otra categoría.')+par(link(CITA,'Cita del Ministerio de Justicia para las oficinas disponibles'))
            local+=when(teen+both,par('Si el formulario pide los datos de quien solicita el cambio, indica los de la persona menor tal como figuran en su DNI actual. En el campo «Motivo» puedes escribir <strong>Rectificación registral del sexo y cambio de nombre de una persona de 14 o 15 años (Ley 4/2023)</strong>. Guarda el justificante y confirma si la cita es para entregar el escrito o también para comparecer.'))
        if k=='CB':local+=par('Comprueba si la oficina elegida admite cita en línea. Si no aparece, consulta su teléfono en el directorio.')
        s+=when(region(k),local)
    return s
healthlinks=''.join(when(region(k),par(f'{serv}. '+link(url,title))) for k,(serv,url,title) in salud.items())
ubicacion=''.join(when(region(k),f'<span>{t[0]}</span>') for k,t in zonas.items() if k!='XX')
# No se dan instrucciones ordinarias de presentación ante un conflicto sin resolver.
safety=par('<strong>Si hay violencia, riesgo o una prohibición de contacto,</strong> no intentes negociar ni localizar a la otra persona por tu cuenta. Pide ayuda jurídica por un canal seguro.')
opposition=when(blocked,
    when(unknown,call('<strong>Antes de pedir cita, confirma quién puede actuar.</strong> El silencio de la otra persona no equivale por sí solo a una autorización.')+
        task('revisar','Reúne la documentación familiar',par('Busca la resolución vigente, el convenio aprobado o el título de tutela. Revisa quién tiene la facultad de decidir sobre este trámite. La custodia exclusiva por sí sola no basta para saberlo.'))+
        task('aclarar','Consulta cómo acreditar la representación',par('Explica si falta una respuesta, hay una imposibilidad de contacto o no se conoce el paradero. Pide orientación jurídica para saber si puedes actuar, si hace falta una resolución o si hay un conflicto que deba resolverse. No presentes una firma en nombre de otra persona.')+safety))+
    when(against+namepath,call('<strong>Una sola firma puede no bastar.</strong> Si la patria potestad es compartida y hay oposición, no cuentes con que el Registro tramite el cambio de nombre a petición de un solo progenitor.')+
        task('facultad','Comprueba si ya existe una decisión judicial',par('Revisa la sentencia y el convenio aprobado. Busca si se atribuyó a una persona el ejercicio de la patria potestad o la decisión sobre este cambio concreto. La custodia exclusiva no lo demuestra por sí sola.'))+
        task('desacuerdo','Pide orientación sobre el desacuerdo',par('En el régimen común, cualquiera de los progenitores puede pedir al tribunal que atribuya a uno la facultad de decidir sobre este asunto. Escuchará a ambos y a la persona menor si tiene suficiente madurez y, en todo caso, a partir de los 12. <strong>No se puede anticipar a quién atribuirá la decisión</strong> ni garantizar el cambio.')+
             par('Antes de iniciar el expediente, consulta si hay que acreditar una negociación previa, qué derecho civil se aplica y si debe intervenir el tribunal que ya dictó las medidas familiares. Si se trata de una tutela, pide que revisen el nombramiento.')+
             safety+par(courtloc+' · '+link(cc+'#art156','Código Civil, art. 156')+' · '+link(ljv+'#a86','Ley 15/2015, art. 86')+' · '+link(lo+'#a5','Ley Orgánica 1/2025, art. 5'))))+
    when(against+marker+inv(kid),call('<strong>El primer paso es pedir un defensor judicial.</strong> Cuando hay desacuerdo, la ley prevé que una persona designada judicialmente asista a la persona menor. El nombramiento no garantiza que se apruebe la rectificación.')+
         task('defensor','Consulta dónde solicitar el nombramiento',par('Puede promoverlo la propia persona menor o alguien que actúe en su interés. Dirígete al Tribunal de Instancia del domicilio de la persona menor o, en su defecto, al de su residencia. Si el asunto ya está en un tribunal, consulta allí. Para este nombramiento no es obligatorio contar con abogado ni procurador. Explica qué quiere la persona menor, cuál es el desacuerdo y qué asistencia necesita. Prepara la documentación familiar y las resoluciones vigentes.')+safety+par(courtloc+' · '+link(ljv+'#a28','Ley 15/2015, art. 28')))+
         task('alcance','Comprueba qué permite la resolución',
              when(young,par('Con la asistencia acordada, a los 12 o 13 años hace falta además la aprobación judicial de la rectificación. El nombramiento por sí solo no cambia la inscripción. '+link(ljv+'#a2-3','Art. 26 ter')))+
              when(teen,par('A los 14 o 15 años la persona menor podrá presentar su solicitud en el Registro Civil con la asistencia que se haya acordado. '+link(ley+'#a4-5','Ley 4/2023, art. 43')))+
              when(both,par('Si hay acuerdo solo para el nombre y la persona menor quiere cambiarlo por separado, vuelve a la primera pregunta y selecciona «Solo el nombre».'))))+
    task('consulta','Prepara la consulta antes de seguir',par('Pregunta qué documento acredita quién puede intervenir y con qué alcance. Cuando lo sepas, vuelve a esta guía. Si se ha nombrado un defensor, sigue el alcance de su nombramiento y consulta cómo adaptar los modelos.')+par('Puedes escribir a '+contact+'. En el primer mensaje evita nombres, DNI e informes.')))
special=when(spanish+defer,
    call('<strong>Antes de los 12 años no hay una vía ordinaria para rectificar el sexo registral por la Ley 4/2023.</strong> El acuerdo de la familia no elimina este límite.')+
    task('opciones','Hablad de lo que quiere hacer ahora',par('Puede conservar su nombre. Si quiere cambiarlo por separado, vuelve al inicio y elige «Solo el nombre». También podéis preguntar en el centro educativo y en el de salud qué opciones hay para usar el nombre elegido antes de la inscripción.'))+
    task('luego','Revisad la vía cuando cumpla años',par('Con 12 o 13 años puede pedir aprobación judicial. Con 14 o 15 puede acudir al Registro con asistencia. Si hay desacuerdo en esas edades, la ley prevé un defensor judicial. Desde los 16 puede solicitar la rectificación por sí misma. '+link(ley+'#a4-5','Ver art. 43')))) + when(doubt,
    call('<strong>Confirma la nacionalidad antes de elegir la vía.</strong> El lugar de nacimiento o el empadronamiento por sí solos no la determinan.')+
    task('nacionalidad','Consulta la documentación y el Registro Civil',par('Revisa si tiene nacionalidad española, incluida la doble nacionalidad. Si hay dudas, pide orientación sobre cómo acreditarla y vuelve a la guía con la respuesta.')+par(localrc))) + when(foreign,
    call('<strong>La vía ordinaria española puede no corresponderos.</strong> Conviene revisar la nacionalidad, el país de inscripción y los documentos que queréis modificar antes de pedir cita.')+
    task('origen','Aclara qué cambio se ha inscrito y dónde',par('Si ya se rectificaron los datos en el país de origen y la situación administrativa en España es regular, pide a cada autoridad española que adapte los documentos que ha expedido. Comprueba los requisitos de cada documento.')+
    par('Si el cambio aún está pendiente, consulta con un servicio jurídico especializado en extranjería. Si hay asilo o riesgo de persecución, asesórate antes de contactar con el consulado.'))+
    task('extranjeria','Pregunta por la adaptación de documentos españoles',par('Si se acredita que es imposible de hecho o de derecho rectificar el sexo en el país de origen y se reúnen los demás requisitos, el art. 50 permite solicitar la adecuación del sexo y, en su caso, del nombre ante la autoridad que expide el documento. Para un cambio solo de nombre, pide que estudien la vía aplicable por separado.')+
    par(link(ley+'#a5-2','Ley 4/2023, art. 50')+' · '+contact)))
# El texto contextual no convierte una recomendación práctica en un requisito.
namecheck=par('<strong>Elección del nombre.</strong> Se admiten hasta dos nombres simples o uno compuesto. Debe respetar la dignidad, evitar confusiones de identidad y no repetir el de un hermano o hermana con idénticos apellidos que viva. La falta de correspondencia con el sexo registral no basta para rechazarlo.')
nameflow=when(namepath,
    task('modelo-nombre','Prepara la solicitud de cambio de nombre',
         when(under16,par('Quienes representan legalmente a la persona menor presentan la solicitud por razón de identidad sexual. La instrucción sexta permite este cambio sin exigir que se demuestre el uso previo del nombre elegido.')+
              par(model('cambio-de-nombre-Menor-de-16','Modelo de Chrysallis para menores de 16')))+
         when(older,par('La persona de 16 o 17 años presenta y firma su solicitud. Puede invocar el art. 48. Chrysallis entiende que tampoco se debe exigir uso previo a esta edad. La instrucción sexta menciona expresamente a los representantes de menores de 16. Si la oficina pide pruebas, solicita el fundamento por escrito.')+
              par(model('cambio-de-nombre-Mayor-de-16','Modelo de Chrysallis para 16 y 17 años')))+
         par('Indica el nombre que figura en la inscripción y el que quiere usar. No hay que pedir también la rectificación del sexo.')+namecheck+
         par(link(instr+'#se-2','Instrucción sexta')+' · '+link(lrc+'#a51','Límites del nombre')))+
    task('oficina-nombre','Contacta con el Registro Civil',
         par('Puedes presentar la solicitud y los documentos en cualquier oficina. La oficina que recibe los documentos y la que resuelve pueden ser distintas. Para evitar desplazamientos, Chrysallis recomienda empezar por la del domicilio. Pregunta por «cambio de nombre de una persona menor por razón de identidad sexual, artículo 48 de la Ley 4/2023».')+
         par('Confirma si necesitan la certificación literal de nacimiento, los documentos de identidad disponibles y, en su caso, la acreditación de la representación. Guarda el justificante de presentación.')+
         loclinks()+par('Si no aparece el trámite, consulta directamente con la oficina antes de elegir otra categoría. '+localrc+' · '+link(cert,'Certificado de nacimiento')))+
    task('oir','Acudid a la audiencia',par('El Registro debe escuchar a la persona menor, adaptando la conversación a su edad y madurez. Confirmad quién debe acudir y esperad la resolución. Para cambiar solo el nombre no se aplica el calendario de dos comparecencias de la rectificación del sexo.')))
judicialflow=when(court,
    task('juzgado','Prepara el expediente de jurisdicción voluntaria',
         par('A los 12 o 13 años la persona menor solicita la aprobación judicial con asistencia de su representación legal. Se presenta ante el Tribunal de Instancia de su domicilio, en la sección civil o de familia que corresponda. Si no tiene domicilio en España, se atiende a su residencia aquí. No se exige abogado ni procurador para este expediente.')+
         when(both,par('Incluid en la petición el nuevo nombre. Usad el modelo «y cambio de nombre».')+namecheck)+
         when(sex,par('Indicad expresamente que quiere conservar el nombre. Usad el modelo «conservando nombre».'))+
         par(courtloc+' · '+link(judicial,'Modelos judiciales de Chrysallis al pie de la página')))+
    task('pruebas','Adjunta documentación o propone testigos',
         par('Hay que mostrar que la disconformidad con el sexo inscrito se ha mantenido en el tiempo. Sirven, por ejemplo, documentos escolares o testimonios de personas adultas, incluidas amistades o familiares. No se exige un diagnóstico ni un tratamiento.')+
         par('Prepara la literal de nacimiento, el padrón que acredite el domicilio, la identificación de los representantes y el DNI de la persona menor si lo tiene. Comprueba la lista del modelo elegido. '+link(cert,'Solicitar la literal')))+
    task('resolucion','Acudid a la audiencia judicial',
         par('El tribunal oirá a la persona menor, valorará su madurez y la estabilidad de su voluntad, y podrá pedir otras pruebas. Interviene el Ministerio Fiscal. Esperad la resolución antes de iniciar la actualización de documentos.')+
         par(link(ljv+'#a2-2','Ley 15/2015, arts. 26 bis a 26 quinquies')))+
    task('testimonio','Confirma que el Registro ha recibido la resolución',
         par('Si la resolución es favorable, el tribunal enviará testimonio al Registro Civil. Pide una copia y confirma con la oficina si falta una solicitud, identificación o comparecencia para completar la inscripción. La instrucción registral contempla el testimonio de la resolución para esta edad.')+
         when(noid,par('Si todavía no tiene DNI, consulta cómo identificarla ante el Registro antes de acudir.'))+loclinks()+par(localrc+' · '+link(instr+'#se','Documentación registral'))))
sexflow=when(registry,
    task('modelo-sexo','Prepara la solicitud de rectificación del sexo',
         when(teen,par('A los 14 o 15 años la persona menor solicita el cambio con asistencia de sus representantes legales. Deben acompañarla en el procedimiento.')+par(model('rectificacion-sexo-registral-14-a-16','Modelo de Chrysallis para 14 y 15 años')))+
         when(older,par('A los 16 o 17 años la persona interesada solicita y firma el cambio por sí misma. Puede ir acompañada si lo desea.')+par(model('rectificacion-sexo-registral-mayor-16','Modelo de Chrysallis para 16 y 17 años')))+
         when(both,par('Incluye el nuevo nombre en la misma solicitud. No necesitáis abrir un expediente separado de cambio de nombre.')+namecheck)+
         when(sex,par('Indica que quiere conservar su nombre actual, siempre que respete los límites legales. '+link(lrc+'#a51','Artículo 51 de la Ley del Registro Civil')))+
         listof('Escrito con los datos de identidad y la petición.', 'DNI de la persona solicitante.'+when(teen,'También los documentos de identidad de quienes la asisten.'), 'Certificación literal de nacimiento, salvo que la oficina la pueda obtener. '+link(cert,'Pedir certificado'))+
         when(noid,note('La instrucción pide DNI. Si aún no lo tiene, consulta con el Registro y la Policía cómo obtenerlo antes de presentar la solicitud. A partir de 14 años es obligatorio para residentes españoles. '+link(dnidoc,'Primer DNI')))+
         par('No se exige empadronamiento, informe médico o psicológico ni tratamiento. '+link(instr+'#se','Documentación según la instrucción segunda')))+
    task('cita','Elige la oficina y presenta la solicitud',
         par('Podéis acudir a cualquier oficina del Registro Civil. La que reciba la solicitud tramitará el expediente. Elegid una a la que sea fácil volver. El escrito se puede entregar en persona o por correo certificado. Conservad el justificante.')+loclinks()+
         par('Buscad «Rectificación de la mención registral del sexo». Si no aparece, contactad con la oficina para saber cómo presentarla. '+localrc))+
    task('primera','Acude a la primera comparecencia',par('La persona menor expresa su voluntad en privado. Deben dirigirse a ella por el nombre solicitado y explicarle los efectos del cambio, la reversión y los apoyos disponibles. Antes de firmar, revisad el nombre y la petición en el acta.')+
         par('Si el modelo menciona el «traslado total del folio registral», preguntad si procede. Es opcional y solo se aplica cuando la inscripción de nacimiento se rige por la Ley de 1957. '+link(instr+'#te','Instrucción tercera')))+
    task('segunda','Vuelve para ratificar la solicitud',par('El Registro debe volver a citar a la persona solicitante en un máximo de <strong>tres meses desde la primera comparecencia</strong>. Tras ratificar, el plazo para resolver es de <strong>un mes desde la segunda</strong>. Estos plazos no incluyen la espera para la primera cita ni garantizan la fecha de inscripción.')))
# Las comprobaciones posteriores son independientes. No se presupone que una
# base de datos se actualice al modificar otra.
post=phase('Documentos y servicios')+task('inscripcion','Comprueba la inscripción y pide el certificado',
    par('Verifica que los datos ya figuran corregidos en el Registro Civil. Para el DNI pide un certificado actualizado que refleje el cambio, indicando para qué lo necesitas.')+
    par('En la sede de Justicia, usa la solicitud general de certificado de nacimiento para otra persona o para un fin concreto. La opción de un solo clic sirve para el certificado propio. '+link(cert,'Solicitar certificado de nacimiento'))+
    when(namepath,par('Tras la inscripción, la documentación debe recoger el nuevo nombre aunque no cambie el sexo registral. '+link(ley+'#a5-3','Ley 4/2023, art. 51')))+
    when(marker+inv(kid),par('La rectificación tiene efectos desde su inscripción. Se puede pedir la reexpedición de documentos, títulos y certificados. '+link(ley+'#a4-11','Ley 4/2023, art. 49')))) + when(hasid,task('renovacion','Renueva el DNI por variación de datos',
    par('No esperéis a que caduque. Preparad el DNI anterior, una fotografía reciente en color de 32 × 26 mm sobre fondo blanco y un certificado del Registro Civil que acredite el cambio, expedido como máximo seis meses antes de la cita.')+
    par('El número se mantiene. La renovación por cambio de datos es gratuita si el DNI está vigente. '+link(interior+'tasas/dni/index.html','Consultar tasas')))) + when(noid,
    task('primero','Prepara el primer DNI',
        when(checked('hasta11','a12'),par('Antes de los 14 años es voluntario. Si preferís esperar, podéis continuar con las demás comprobaciones.'))+
        when(checked('a14','a16'),par('Desde los 14 años es obligatorio para las personas españolas residentes en España. Si sigue pendiente, tramitadlo cuanto antes.'))+
        par('Llevad una fotografía reciente en color de 32 × 26 mm sobre fondo blanco. Confirmad si la Policía puede consultar el Registro y el padrón. Si no puede, preparad la certificación literal específica para primer DNI (máximo seis meses) y un volante o certificado de empadronamiento (máximo tres meses). Si obtuvo el primer DNI mientras se resolvía el expediente, vuelve a la guía y selecciona «El cambio ya está inscrito» y «Sí, ya tiene».')))+task('policia','Acudid a la cita de la Policía',
    par('La persona menor debe acudir en persona, también con 16 o 17 años. Debe acompañarla quien ejerza la patria potestad o tutela, o una persona apoderada. Llevad la identificación y la acreditación correspondiente.')+
    when(checked('opone','incierto'),par('Si está emancipada o nadie puede acompañarla con esa facultad, consultad con la unidad de documentación y pedid asesoramiento antes de la cita.'))+
    par(link(citapol,'Cita para DNI o pasaporte')+' · '+link(dnidoc,'Requisitos de Interior')))+task('tgss','Revisa los datos de afiliación en la TGSS',
    par('Si ya tiene número de la Seguridad Social y siguen los datos antiguos, solicita una variación de datos en la Tesorería General. En el modelo TA.1, marca «Variación de datos» y explica el cambio en el apartado 2.1. Rellena los apartados 1.1, 1.3, 1.4 y 1.5 con el mismo número de la Seguridad Social. Si ha cambiado el sexo, completa también el 1.2. Adjunta el documento de identidad actualizado. Si no tiene DNI ni pasaporte, pregunta cómo acreditar su identidad.')+
    par(link(ss+'Trabajadores/Afiliacion/10817/31190/572/?changeLanguage=es','Modelo TA.1 de la Seguridad Social')))+task('inss','Comprueba la asistencia sanitaria en el INSS',
    par('Si figura como beneficiaria, pide a la persona titular que compruebe los datos. Si aún son incorrectos, consulta al Instituto Nacional de la Seguridad Social para rectificarlos. No hace falta solicitar una nueva alta solo para corregir estos datos.')+
    par('Si figura como beneficiaria y ya tiene DNI pero aún no consta en el INSS, la persona titular puede comunicarlo antes de los 14 años y debe hacerlo a partir de esa edad. Esa comunicación solo añade el DNI. La corrección del nombre o del sexo se pide aparte. '+link(ss+'HerramientasWeb/8ab57381-fb6f-4b5e-a081-1d0832c94107/inss_as21','Cómo comunicar el DNI')+' · '+link(inss,'Oficinas y citas')))+task('tarjeta','Pide la actualización de la tarjeta sanitaria',
    par('En administración del centro de salud, pide que revisen la ficha y emitan otra tarjeta si procede. Ten a mano la actual, el DNI actualizado si lo tiene y la certificación registral. Comprueba también las citas pendientes y las recetas.')+
    when(region('MD'),par('En Madrid, elige «Modificación de datos». La ficha de la sede incluye un volante de empadronamiento expedido hace menos de 90 días. Si haces el trámite en su nombre, acredita la representación o el vínculo familiar. El anexo I se reserva para un nombre distinto del inscrito. Si la inscripción ya recoge el nuevo nombre, pide que la tarjeta coincida con ella.')+par(link('https://sede.comunidad.madrid/prestacion-social/tarjeta-sanitaria','Modificar datos de la tarjeta sanitaria en Madrid')))+healthlinks)+task('colegio','Revisa el centro educativo y otros registros',
    par('Acordad con la persona menor cómo comunicar el cambio con discreción. En secretaría, pedid revisar el expediente, listas, correo, aula virtual, títulos y certificados. Indicad que no se difunda el nombre anterior.')+
    par('Según corresponda, comprobad también el padrón municipal, Hacienda, transporte, actividades, seguros y banco. Preguntad qué justificante necesitan antes de enviar documentos.'))+task('pasaporte','Actualiza el pasaporte si lo necesita',
    par('<strong>El pasaporte tiene una regla propia, también a los 16 y 17 años.</strong> Si está sujeta a patria potestad o tutela, hace falta el consentimiento expreso de todas las personas que la ejerzan. Se puede prestar por separado. Si falta, se requiere autorización judicial.')+
    when(only,par('Comprueba que la facultad de decidir en solitario alcanza también al pasaporte.'))+
    when(checked('opone','incierto'),par('Que la inscripción se haya obtenido no resuelve por sí solo el desacuerdo sobre el pasaporte. Consulta este punto antes de organizar viajes.'))+
    par('La persona menor debe acudir. Llevad el DNI actualizado, el pasaporte vigente si lo tiene, la identificación de quienes consienten y la prueba de filiación o tutela. Llevad una fotografía salvo si el DNI se expidió o renovó ese día. Si es menor de 14 años y no tiene DNI, consulta cómo pedir la literal específica para pasaporte.')+par(link(interior+'pasaporte/procedimiento-de-expedicion/index.html','Requisitos para el pasaporte')))
overview=(
    when(spanish+limited+both+checked('ahora'),note('De momento, la guía cubre solo el nombre. A los 12 o 13 años la rectificación del sexo requiere aprobación judicial. A partir de los 14 cambia la vía.'))+
    when(eligible+request+only+under16,note('Aporta el documento que acredita que puedes intervenir en solitario en este trámite. Confirma su alcance si hay una resolución judicial.'))+
    when(spanish+older+request,call('<strong>Puede solicitarlo por sí misma.</strong> A los 16 y 17 años la persona menor no necesita autorización parental para esta solicitud en el Registro. El DNI y el pasaporte tienen requisitos distintos.'))+
    when(eligible+request+under16+namepath,call('<strong>Empezad por el Registro Civil.</strong> Para cambiar solo el nombre no hay que esperar a los 12 años ni iniciar la rectificación del sexo.'))+
    when(eligible+court,call('<strong>El primer paso es judicial.</strong> A los 12 o 13 años se necesita la aprobación del tribunal antes de rectificar el sexo en el Registro.'))+
    when(eligible+teen+marker,call('<strong>Empezad por el Registro Civil.</strong> La persona de 14 o 15 años hace la solicitud con asistencia de su representación legal.'))+
    when(eligible+done,call('<strong>Ya podéis revisar los documentos.</strong> Comprobad cada organismo por separado. El orden que sigue es orientativo.'))+
    when(eligible+under16+checked('acuerdo')+request,note('Si hay acuerdo pero alguien no puede asistir, pregunta cómo acreditar su intervención antes de acudir.'))+
    when(eligible+request,phase('Antes de la inscripción')+nameflow+judicialflow+sexflow+
      note('Si falta documentación o hay una denegación, pide la decisión por escrito y guarda la fecha de notificación. Comprueba cuanto antes la vía y el plazo para recurrir. Una queja no sustituye al recurso.'))+
    opposition+special+when(eligible,post))
# Textos de la portada, controles y fuentes de consulta
sources=f'''<details class="cg-sources"><summary>Alcance y fuentes</summary>
<p>Orientación para familias de personas trans menores de 18 años en España. Parte de la voluntad de la persona menor y cubre una primera solicitud o los trámites posteriores. Si hay una reversión, un expediente anterior pendiente, una tutela compleja o residencia en el extranjero, pide asesoramiento individual. Para recuperar la mención anterior han de transcurrir seis meses desde la inscripción. Una nueva rectificación después de esa reversión exige aprobación judicial (art. 47).</p>
<p>El trámite se rige por la normativa estatal. El derecho civil aplicable a la familia puede variar. La provincia sirve para localizar oficinas y servicios de salud. La disponibilidad de citas y formularios cambia según la oficina.</p>
{listof(link(ley+'#a4-5','Ley 4/2023, arts. 43 a 51')+' · Edad, procedimiento y documentos',link(instr,'Instrucción de 26 de mayo de 2023')+' · Criterios del Registro Civil',link(lrc+'#a20','Ley del Registro Civil, arts. 20, 51, 52 y 57')+' · Presentación y nombre',link(ljv+'#a2-2','Ley 15/2015, arts. 26 bis a 26 quinquies, 28 y 86')+' · Vía judicial',link(cc+'#art156','Código Civil, arts. 156, 235 y 236')+' · Familia y representación',link(lo+'#a5','Ley Orgánica 1/2025, arts. 4 y 5')+' · Negociación previa y excepciones',link(boe+'2025-6601#a6','Real Decreto 255/2025, arts. 4, 6 y 8')+' · DNI',link(cb+'rectificacion-registral-de-la-mencion-relativa-al-sexo/','Chrysallis, modelos de rectificación registral'),link(cb+'procedimiento-de-cambio-de-nombre/','Chrysallis, solicitudes de cambio de nombre'),link(boe+'2003-13978#a4','Real Decreto 896/2003, art. 4')+' · Pasaporte')}
<p>Información consultada el 27 de diciembre de 2026. Prototipo independiente pendiente de revisión jurídica. Empezamos por Madrid. Las demás rutas son preliminares.</p></details>'''
feedback='''<details class="cg-feedback"><summary>Notas para la revisión</summary>
<p>Probamos la guía con casos ficticios. Para proponer una mejora al equipo, copia esta ficha en vuestro canal habitual. No incluyas datos de menores, documentos ni capturas con información personal.</p>
<div class="cg-template">Guía v0.1 · Paso o título del apartado<br>Caso ficticio probado<br>Qué aparece y qué debería aparecer<br>Fuente o enlace, si lo hay</div>
<button type="button" class="cg-js cg-link" data-copy>Copiar ficha en blanco</button><span class="cg-copymsg" role="status"></span></details>'''
intro=f'''<div class="cg-left"><div class="cg-intro"><div class="cg-kicker">Registro Civil <span>·</span> España</div>
<h1>Cambio de nombre y <em>sexo registral</em></h1>
<p>Guía para familias de menores trans. Descubre dónde acudir, qué llevar y qué hacer después de la inscripción.</p></div>
<div class="cg-art">{read("alas.svg")}</div></div>'''
printname='''<div class="cg-printname">Guía para familias · Registro Civil · España · Borrador v0.1</div>'''
panelnav=f'''<p class="cg-error" role="alert"></p>
<div class="cg-nav cg-js"><button type="button" data-back class="cg-link">{icon('back')} Atrás</button>
<button type="button" class="cg-btn" data-next><span>Continuar</span>{icon('arrow')}</button></div>'''
planlabels=''.join(when(checked(x),'<span>'+t+'</span>') for x,t in [('nombre','Solo nombre'),('ambos','Nombre y sexo registral'),('sexo','Solo sexo registral'),('hecho','Cambio inscrito'),('hasta11','Menos de 12 años'),('a12','12 o 13 años'),('a14','14 o 15 años'),('a16','16 o 17 años')])
result=when(ready,f'''<section class="cg-plan" tabindex="-1" aria-label="Guía personalizada">
{printname}<div class="cg-action cg-js"><button class="cg-link" type="button" data-edit>{icon('back')} Revisar respuestas</button>
<button class="cg-btn" type="button" data-print>{icon('print')} Imprimir o guardar PDF</button></div>
<h2>Vuestros próximos pasos</h2><div class="cg-summary">{planlabels}{ubicacion}</div>
<p class="cg-example" hidden>Ejemplo de Madrid para revisión. La persona tiene 14 o 15 años, nacionalidad española y DNI. Quiere cambiar el nombre y el sexo registral y hay acuerdo familiar. Para adaptar la guía a vuestro caso, pulsa «Revisar respuestas».</p>
<p class="cg-guidance">Marca lo que ya hayáis hecho. La guía no guarda las marcas al salir.</p>
<p class="cg-plain">Si cambias las respuestas, revisa las marcas o pulsa «Empezar de nuevo». Puedes imprimir la guía desde el navegador.</p>
{overview}
<div class="cg-contact"><strong>¿Necesitáis ayuda?</strong> Para una consulta individual, escribid a {contact} sin adjuntar documentación personal de entrada.</div>
<p class="cg-fine">Borrador para revisión · 27/12/2026. Orientación general para España. Confirmad el procedimiento en la oficina que corresponda.</p>
<div class="cg-action cg-js"><button type="button" class="cg-link" data-edit>{icon("back")} Revisar respuestas</button><button type="button" class="cg-btn" data-print>{icon("print")} Imprimir o guardar PDF</button></div>
</section>''')
fragment=f'''<div id="ch-guia" lang="es">
<div class="cg-fallback">Esta guía necesita un navegador actualizado y estilos activos. Para recibir orientación, escribe a {contact}.</div>
<div class="cg-main" hidden>
<div class="cg-top"><span class="cg-title"><span class="cg-mark" aria-hidden="true"><i></i><i></i><i></i><i></i></span> Guía para familias</span><span class="cg-draft">Borrador para revisión · v0.1</span></div>
<form autocomplete="off" method="dialog" class="cg-form">
<div class="cg-card">{intro}<div class="cg-right">
{p1}{p2}{p3}{p4}{panelnav}
</div></div>
<div class="cg-results">{result}</div>
<div class="cg-base"><span>{icon('lock')} La guía no guarda ni envía tus respuestas.</span>
<button type="reset" class="cg-link cg-reset">{icon('reset')} Empezar de nuevo</button></div>
</form>
<footer class="cg-foot">{sources}{feedback}
<div class="cg-help">{icon("help")}{link(cb+'contacto_chrysallis_familias_menores_trans/','Contacto de Chrysallis')}</div></footer>
</div></div>'''
# Las variantes de WordPress usan los mismos datos, enlaces y reglas.
selected='\n'.join(f'#ch-guia:where({c}) .cg-if-{i}[hidden]{{display:block!important}}' for c,i in rules.items())
style=read('style.css')+'\n@supports selector(:has(input:checked)){\n'+selected+'\n}'
js=read('steps.js')
header='''<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex,nofollow,noarchive">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light">
<title>Guía para familias · Registro Civil · Borrador</title>
<link rel="icon" href="data:,">
<style>body{margin:0;background:#faf8f5}main{display:grid;align-content:center;min-height:100vh;min-height:100svh;padding:24px;box-sizing:border-box}@media(max-width:640px){main{padding:10px}}@media print{body{background:white}main{display:block;min-height:0;padding:0}}</style>'''
def build():
    def put(name,s): (dest/name).write_text(s,encoding='utf-8')
    css='<style>\n'+style+'\n</style>'
    script='<script>\n'+js+'\n</script>'
    page=header+css+'</head><body><main>'+fragment+'</main>'
    put('index.html',page+script+'</body></html>\n')
    put('sin-js.html',page+'</body></html>\n')
    wp=fragment.replace('<h1>','<h2 class="cg-wptitle">').replace('</h1>','</h2>')
    put('bloque-sin-js.txt',css+'\n'+wp)
    put('bloque.txt',css+'\n'+wp+'\n'+script)
    put('contenido.html',wp)
    put('estilos.css',style)
    put('pasos.js',js)
if __name__=='__main__':build()
