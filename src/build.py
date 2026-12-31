"""Genera un único documento estático. Python 3.9+, sin dependencias."""
from pathlib import Path
import base64, json, unicodedata
from html import escape
from local import zonas, CITA, REGISTRO, EUS, AR_SEXO, DIRECTORIO, ine, directorio, delegaciones, citas, ejemplos
src = Path(__file__).resolve().parent
dest = src.parent/'dist'
dest.mkdir(exist_ok=True)
read = lambda file: (src/file).read_text(encoding="utf-8")
salud = json.loads(read('salud.json'))
salud['XX'] = ['Sistema Nacional de Salud','https://www.sanidad.gob.es/areas/saludDigital/tarjetaSanitariaSNS/home.htm','Información sobre la tarjeta sanitaria','En el mostrador de vuestro centro de salud podéis preguntar dónde actualizar sus datos y qué documentos llevar.']
educacion=json.loads(read('educacion.json'))
assert educacion.keys()==zonas.keys()-{'XX'}
assert set(delegaciones) <= educacion.keys()
assert citas.keys()==zonas.keys()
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
family=spanish+represented
stage2=checked('nombre','sexo','ambos','hecho')
stage3=stage2+checked('hasta11','a12','a14','a16')+checked('es','otro','duda')+either(inv(kid+both+spanish),checked('ahora','espera'))
stage4=stage3+either(inv(family),checked('acuerdo','unica','opone','incierto'))
ready=stage4+either(inv(eligible),':has(#cg-prov option[data-z]:checked)'+checked('dni','nodni'))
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
<div class="cg-stage"><span class="cg-count"><b class="cg-full">Paso {n} de 4</b><b class="cg-short">Paso {min(n,3)} de 3</b><b class="cg-brief">Paso {min(n,2)} de 2</b></span><span>{tag}</span></div>
<div class="cg-bars" aria-hidden="true">{''.join('<i class="cg-lit"></i>' if i<=n else '<i></i>' for i in range(1,5))}</div>
{body}</section>'''
def sortkey(s):return unicodedata.normalize("NFD",s[0]).encode("ascii","ignore").lower()
provinces=sorted([(p,c) for c,(_,ps,*_) in zonas.items() if c!='XX' for p in ps.split('|')],key=sortkey)
assert len(provinces)==len(ine)==52 and {p for p,_ in provinces}==ine.keys()
sampleoptions=''.join(f'<option value="{p}">{p}</option>' for p,_ in provinces)
options=''.join(f'<option data-z="{c}" data-p="{ine.get(p,"")}" value="{p}">{p}</option>' for p,c in provinces+[('Prefiero no indicarla','XX')])
p1=panel(1,'Por dónde empezar',group('¿Qué datos quiere rectificar tu hijo, hija o hije?',
    opt('via','nombre','Solo el nombre','El sexo registral puede seguir igual, ahora y más adelante.','pen')+
    opt('via','ambos','El nombre y el sexo registral','Pedir las dos cosas a la vez.','id')+
    opt('via','sexo','Solo el sexo registral','Mantener el nombre que ya tiene.','file')+
    opt('via','hecho','El Registro ya ha actualizado los datos','Ahora podéis poner al día el DNI y otros documentos.','check'),
    'Rectificar es corregir los datos que figuran en el Registro Civil. El sexo registral es el dato «Sexo» que aparece en el certificado de nacimiento.')+
    '<div class="cg-sample cg-js"><button type="button" class="cg-link" data-sample>Ver un ejemplo</button><small>14 o 15 años · Nombre y sexo registral · Con DNI<br>Podrás elegir la provincia o ciudad del ejemplo.</small></div>')
p2=when(stage2,panel(2,'Edad y nacionalidad',
    group('¿Cuántos años tiene?',opt('edad','hasta11','Menos de 12 años')+opt('edad','a12','12 o 13 años')+opt('edad','a14','14 o 15 años')+opt('edad','a16','16 o 17 años'),'Elige la edad que tiene hoy. Así sabrás quién puede hacer el trámite y quién tiene que acompañarle.',True)+
    group('¿Tiene nacionalidad española?',opt('nac','es','Sí')+opt('nac','otro','No')+opt('nac','duda','No lo sé'),'Si tiene dos nacionalidades y una es la española, marca «Sí».',True,True)+
    when(kid+both+spanish, group('¿Quiere rectificar solo el nombre de momento?',opt('ahora','ahora','Sí, solo el nombre')+opt('ahora','espera','No o aún hay dudas'),'Para rectificar el sexo registral hay que esperar a que cumpla 12 años. Para el nombre, podéis empezar ya.',True,True))))

def helptext(question, answer):
    return '<details class="cg-tip"><summary>'+question+'</summary>'+answer+'</details>'

# El acuerdo se refiere al cambio solicitado. No se pregunta al hacer otros trámites.
family_intro=(
    when(namepath,par('Si tu hijo, hija o hije aún no ha cumplido 16 años, sois sus madres, padres o tutores quienes pedís la rectificación del nombre. El Registro también escuchará lo que quiere.'))+
    when(court,par('Con 12 o 13 años, tu hijo, hija o hije pide permiso al juzgado para rectificar el sexo registral. Como madre, padre o tutor, tú le acompañas.'))+
    when(teen+marker,par('Con 14 o 15 años, tu hijo, hija o hije firma y presenta su propia solicitud. Como madre, padre o tutor, tú le acompañas al Registro Civil.')))
p3=when(stage3+family,panel(3,'En familia',
    '<fieldset class="cg-field"><legend>¿Estáis de acuerdo con lo que quiere hacer?</legend>'+
    family_intro+
    par('Si os habéis separado, tener la custodia no siempre significa que puedas decidir por tu cuenta. Si no lo tienes claro, marca «No me contestan o tengo dudas».')+
    '<div class="cg-opts">'+
    opt('familia','acuerdo','Sí, estamos de acuerdo','También si una de las dos personas no puede ir a la cita.')+
    opt('familia','unica','Solo me corresponde a mí y estoy de acuerdo','Solo yo figuro como madre o padre, o el juzgado me permite hacer este trámite sin la otra persona.')+
    opt('familia','opone','No hay acuerdo','Por ejemplo, mi expareja se opone a todo o a una parte de lo que quiere hacer.')+
    opt('familia','incierto','No me contestan o tengo dudas','No consigo hablar con la otra persona o no sé si puedo hacerlo por mi cuenta.')+
    '</div></fieldset>'+
    helptext('¿Y si tengo la custodia en exclusiva?',
        par('La custodia se refiere a quién se ocupa del cuidado diario de tu hijo, hija o hije. Podéis seguir compartiendo las decisiones importantes aunque viva solo contigo. A esa responsabilidad se la llama <strong>patria potestad</strong>.')+
        par('Si hay una sentencia, busca el apartado «Patria potestad». Si no sabes qué significa en vuestro caso, marca «No me contestan o tengo dudas».'))))
p4=when(stage4+eligible,panel(4,'Dónde vivís y DNI',
    when(either(namepath,registry),call(
        '<strong>Podéis elegir la oficina del Registro Civil.</strong> ¿No conseguís cita o no os han tratado bien? Si aún no habéis presentado la solicitud, podéis probar en otra oficina, incluso en otra provincia.'+
        when(older,par('Desde los 16 años puede presentar la solicitud por su cuenta. Para el DNI sí tendrá que ir con alguien. En los siguientes pasos te explicamos con quién.'))))+
    when(court,call('<strong>Para rectificar el sexo registral con 12 o 13 años, primero hay que pedir permiso al juzgado.</strong> Os corresponde el del domicilio de tu hijo, hija o hije.'))+
    when(done,call('<strong>Ya habéis pasado por el Registro.</strong> Vamos a ver qué documentos os quedan por actualizar.'))+
    f'''<label class="cg-q" for="cg-prov">¿En qué provincia o ciudad autónoma vivís?</label>
<p>Usamos la provincia para mostrarte oficinas cercanas y los trámites de salud y educación de vuestra zona. Si prefieres ver solo los pasos generales, elige «Prefiero no indicarla».</p>
<select autocomplete="off" id="cg-prov"><option value="">Elige una provincia o ciudad</option>{options}</select>'''+
    group('¿Tiene ya DNI español?',opt('doc','dni','Sí, ya tiene')+opt('doc','nodni','Todavía no'),'Los pasos son distintos si es su primer DNI. No te pediremos el número.',True,True)+
    when(noid+checked('a14','a16'),note('A partir de los 14 años, el DNI es obligatorio si tiene nacionalidad española y vive en España. Consultad con la Policía cómo pedirlo cuanto antes.'))))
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
def place(code):
    return ':has(option[data-p="'+code+'"]:checked)'

def localbox(title, body):
    return '<div class="cg-local"><strong class="cg-local-title">'+escape(title)+'</strong>'+body+'</div>'

def offices(code):
    parts=[]
    if code=='XX':
        return par(localrc)
    for label in zonas[code][1].split('|'):
        n=ine[label]
        prefix='Teléfonos del Registro Civil de ' if code in ('CE','ML') else 'Buscar oficina por municipio · '
        example=''
        if n in ejemplos:
            pueblo,sede=ejemplos[n]
            example=par(f'Por ejemplo, si buscáis {pueblo}, veréis la oficina de {sede}.')
        parts.append(when(place(n),example+par(link(directorio(n),prefix+label))))
    return ''.join(parts)

def loclinks(route):
    # La oficina puede variar por provincia. Nunca pedir una segunda solicitud
    # de cambio cuando ya ha intervenido el juzgado.
    boxes=[]
    marker_request = route=='registro'
    for k,(zona,_,url,etiqueta) in zonas.items():
        name='Registro Civil · '+zona if k!='XX' else 'Cómo localizar la oficina'
        if route=='juzgado':
            boxes.append(when(region(k),localbox(name,offices(k))))
            continue
        description=citas[k]
        tip=''
        if marker_request and k=='PV':
            description='Para la primera cita, escribid al correo de la oficina que elijáis. Buscad el municipio en la lista de Justizia. Os responderán por teléfono o por correo electrónico.'
            url,etiqueta=EUS,'Correos de las oficinas de Euskadi'
            tip=par('En el asunto podéis poner «Cita para la primera comparecencia. Ley 4/2023». Preguntad cómo entregar la solicitud antes de enviar documentación personal.')
        if k=='AN' and marker_request:
            tip=par('En la información de la Junta, este trámite se llama «Rectificación registral de sexo».')
        if k=='AR':
            if marker_request:
                tip=par('En la ficha del trámite, bajad hasta «Solicitar cita». Aragón indica que llevéis los originales y una fotocopia. Si vais a llevar el certificado de nacimiento, comprobad la fecha. La ficha indica tres meses.')+par(link(AR_SEXO,'Cómo pedir la rectificación en Aragón'))
            else:
                tip=par('Si en «Cambio de nombre y/o apellidos» solo veis el cambio por «uso habitual», preguntad cómo pedir el de la Ley 4/2023 antes de reservar.')
        if k=='CN':
            if marker_request:
                tip=par('En «Otros trámites» hay un formulario para 14 y 15 años y otro a partir de los 16. Elegid el que corresponde a su edad.')+par(link('https://www.gobiernodecanarias.org/justicia/registrocivil/OtrosTramites/','Formularios de Canarias por edad'))+helptext('¿Y si la web me pide el padrón?',
                    par('La página de Canarias lo menciona si ha cambiado el domicilio. Para la rectificación, la instrucción estatal dice que no hace falta el padrón y permite presentar la solicitud en cualquier Registro Civil. Si tenéis dudas, preguntad a la oficina antes de ir. '+link(instr+'#se','Instrucción segunda del Registro Civil')))
            else:
                tip=par('Si veis «Cambio de nombre propio por uso habitual», preguntad en la oficina qué formulario usar para rectificar el nombre según la Ley 4/2023.')
        if k=='CT':
            if marker_request:
                tip=par('Abrid «Rectificación registral de la mención relativa al sexo». Ahí encontraréis la solicitud. La Generalitat indica que llevéis el original y una fotocopia del DNI.')
            else:
                tip=par('Buscad «Cambio de nombre de personas menores». Si no encontráis el formulario para su edad, consultadlo con la oficina antes de reservar.')
        if k=='GA':
            tip=when(place('15'),par('En la oficina de la ciudad de A Coruña, la cita para este trámite se pide por correo. En la web de la Xunta buscad «Cambio de nome e/ou sexo» para ver las instrucciones y la hoja de datos. En otros municipios, comprobad la forma de pedir cita.'))
        if k=='MD':
            tip=par(link(CITA,'Consultar también las citas del Ministerio de Justicia'))
            if marker_request:
                tip+=when(both,par('Por ejemplo, en '+link('https://www.comunidad.madrid/justicia/cita-previa-gratuita-registro-civil-torrejon-ardoz','Torrejón de Ardoz')+' la opción «Apertura de otros expedientes» incluye el «cambio de nombre y sexo». Esa web solo da cita a personas empadronadas en el municipio.'))
        if k=='VC':
            tip=when(place('46'),par('Si vais al Registro Civil n.º 2 de València, la oficina agrupa estos trámites en la misma cita. '+link('https://registrocivil.gva.es/documents/62834898/0/NOTA%2BACLARATORIA%2BRC2%2BVALENCIA.pdf/288c5c94-65ed-454c-a4ef-5576f5abef1b#page=1','Opciones de la oficina n.º 2 de València (PDF)')))
        if url==CITA and k not in ('XX','CE','ML'):
            tip+=par('En la web del Ministerio, pulsad «Tramitación On-line sin Certificado Digital». Si no aparece la oficina o vuestro trámite, llamad al número del directorio.')
        lines=par(description)
        if url==CITA:
            lines+=offices(k)+par(link(url,etiqueta))+tip
        else:
            lines+=par(link(url,etiqueta))+tip+offices(k)
        boxes.append(when(region(k),localbox(name,lines)))
    return ''.join(boxes)

def healthbox(code, info):
    service,url,title,advice,*extra=info
    lines=par(escape(advice))
    if code=='MD':
        lines+=helptext('¿Y si lo hacemos por internet en Madrid?',
             par('Elegid «Modificación de datos». La web pide un volante de empadronamiento de hace menos de 90 días. Si haces el trámite en su nombre, necesitarás demostrar que eres de su familia o que puedes representarle.')+
             par('Si el nombre que queréis en la tarjeta ya figura en el Registro Civil, no necesitáis el anexo I. Es para pedir que aparezca un nombre distinto.'))
    lines+=par(link(url,title))
    if extra:
        lines+=par(link(*extra))
    return when(region(code),localbox(service,lines))

healthlinks=''.join(healthbox(k,info) for k,info in salud.items())
schooltips={
    'IB': 'Si usáis GestIB, podéis ver el nombre en «Dades personals» (datos personales).',
    'MC': 'Si usáis Mirador y no podéis entrar, pedid a secretaría que compruebe qué nombre aparece en la ficha.'
}
schoollinks=''.join(when(region(k),par(schooltips.get(k,'Si vuestro centro lo usa, podéis consultar este recurso.')+' '+link(url,title))) for k,(url,title) in educacion.items())
def contact_area(code):
    address=delegaciones.get(code,'contacto')+'@chrysallis.org'
    label='Para hablar con familias de tu zona, escribe a ' if code in delegaciones else 'Para hablar con otras familias, escribe a '
    return par(label+link('mailto:'+address,address)+'.')
# Una ruta que no ha solicitado provincia no hereda la de un recorrido anterior.
local_contacts=''.join(when(eligible+region(k),contact_area(k)) for k in zonas)
local_contacts+=when(inv(eligible),contact_area('XX'))
ubicacion=''.join(when(eligible+region(k),f'<span>{t[0]}</span>') for k,t in zonas.items() if k!='XX')
# No se dan instrucciones ordinarias de presentación ante un conflicto sin resolver.
safety=par('<strong>Si hay violencia, peligro o una orden que prohíbe el contacto,</strong> no intentes hablar con la otra persona por tu cuenta. Busca ayuda jurídica de forma segura.')
opposition=when(blocked,
    when(unknown,call('<strong>Si no te contestan, no des por hecho que hay acuerdo.</strong> Antes de pedir cita, averigua si puedes hacer este trámite sin la otra persona.')+
        task('revisar','Busca los documentos que tengas en casa',
             par('Si os habéis separado, mira la sentencia o el acuerdo que aprobó el juzgado. Busca el apartado «Patria potestad». Ahí puedes ver quién toma las decisiones importantes. Tener la custodia en exclusiva no siempre te permite decidir por tu cuenta.')+
             par('Si eres tutor o tutora, busca el documento en el que el juzgado te nombró.'))+
        task('aclarar','Apunta lo que necesitas saber',
             par('Por ejemplo, «Tengo la custodia y mi expareja no me contesta. ¿Puedo presentar la solicitud sin su firma? ¿Qué papel tendría que llevar?». Si no sabes dónde está, coméntalo también.')+
             par('No firmes por otra persona. Si tienes dudas, pide orientación antes de presentar la solicitud.')+safety))+
    when(against+namepath,call('<strong>Si compartís las decisiones importantes y una persona se opone, tu firma puede no bastar.</strong> Hay formas de pedir ayuda. Nadie puede garantizarte que el Registro acepte la solicitud.')+
        task('facultad','Mira si el juzgado ya ha decidido quién puede hacerlo',
             par('Si hay una sentencia o un acuerdo aprobado por el juzgado, busca «Patria potestad». Comprueba si puedes decidir sobre la rectificación del nombre sin la otra persona. Tener la custodia en exclusiva no siempre te da ese permiso.'))+
        task('desacuerdo','Pide ayuda para saber si tienes que acudir al juzgado',
             par('En general, si no os ponéis de acuerdo, cualquiera de los dos puede pedir al juzgado que decida a quién le corresponde tomar esta decisión. No se puede saber de antemano a quién se la dará.')+
             helptext('¿Qué conviene preguntar antes de empezar?',
                par('Pregúntale a un profesional si tenéis que intentar llegar a un acuerdo antes de ir al juzgado y cómo se demuestra. Si ya hay sentencia, comprueba si debéis volver al mismo juzgado. También pueden influir las normas de familia que se apliquen en vuestro caso.')+
                par('Según el Código Civil, el juzgado os escuchará a los dos. También escuchará a tu hijo, hija o hije si tiene madurez suficiente y siempre a partir de los 12 años. Si eres tutor o tutora, pide que revisen el documento que te nombra.')+
                par(courtloc+' · '+link(cc+'#art156','Código Civil, art. 156')+' · '+link(ljv+'#a86','Ley 15/2015, art. 86')+' · '+link(lo+'#a5','Ley Orgánica 1/2025, art. 5')))+safety))+
    when(against+marker+inv(kid),call('<strong>Tu hijo, hija o hije puede pedir que le acompañe un defensor judicial.</strong> Es alguien que el juzgado elige para ayudarle en este trámite cuando hay desacuerdo. Tener un defensor judicial no significa que la rectificación esté aprobada.')+
         task('defensor','Pregunta dónde pedir un defensor judicial',
              when(teen,par('Empieza por el Registro Civil. Puedes decir «Mi hijo, hija o hije quiere pedir la rectificación de su sexo registral y en casa no estamos de acuerdo. ¿Dónde podemos pedir un defensor judicial?».'))+
              when(young,par('Preguntad en el juzgado que llevará el trámite. Explicad qué quiere hacer y en qué no estáis de acuerdo.'))+
              par('Puede pedirlo tu hijo, hija o hije o alguien que quiera ayudarle, por ejemplo tú. Para pedir este nombramiento no es obligatorio contratar a un abogado ni a un procurador.')+
              helptext('¿A qué juzgado me dirijo?',
                  par('Si ya hay un juzgado que lleva este asunto, pregunta allí. Si no, consulta en el Tribunal de Instancia de su domicilio o, si no tiene domicilio, del lugar donde vive. Ten a mano los documentos familiares y las decisiones anteriores del juzgado.')+
                  par(courtloc+' · '+link(ljv+'#a28','Ley 15/2015, art. 28')))+safety)+
         task('alcance','Averigua qué puede hacer el defensor',
              when(young,par('Con 12 o 13 años, después de que le nombren un defensor, el juzgado aún tiene que decidir si autoriza la rectificación. '+link(ljv+'#a2-3','Ley 15/2015, art. 26 ter')))+
              when(teen,par('Con 14 o 15 años podrá solicitar la rectificación en el Registro Civil con el apoyo que indique el juzgado. '+link(ley+'#a4-5','Ley 4/2023, art. 43')))+
              when(both,par('¿Hay acuerdo para rectificar el nombre? Si quiere dar ese paso por separado, vuelve al principio y marca «Solo el nombre».'))))+
    task('consulta','Pide ayuda para resolver tus dudas',
         par('Puedes escribir al equipo jurídico de Chrysallis en '+contact+' o consultar a un abogado o abogada de familia. En el primer mensaje explica la situación sin dar nombres ni enviar documentos.')+
         when(against,par('Puedes preguntar «¿Quién tiene que firmar? ¿Quién tiene que ir a la cita? ¿Qué documento tengo que enseñar?».'))+
         when(against+marker+inv(kid),par('Si ya hay un defensor judicial, pregunta cómo rellenar la solicitud con su ayuda.'))))
special=when(spanish+defer,
    call('<strong>Para rectificar el sexo registral hay que esperar a los 12 años.</strong> Mientras tanto, podéis dar otros pasos si eso es lo que quiere tu peque.')+
    task('opciones','Hablad de lo que le gustaría hacer ahora',par('Podéis preguntar en el cole y en el centro de salud cómo usar el nombre que ha elegido. Si quiere rectificar solo el nombre en el Registro, vuelve al principio y marca «Solo el nombre». También puede esperar.'))+
    task('luego','Volved a la guía cuando cumpla años',par('Con 12 o 13 años se pide permiso al juzgado. Con 14 o 15, puede solicitar la rectificación en el Registro con vuestra ayuda. Si no hay acuerdo entre los 12 y los 15 años, se puede pedir que el juzgado nombre a alguien para acompañarle. Desde los 16 puede hacerlo por su cuenta. '+link(ley+'#a4-5','Ley 4/2023, art. 43')))) + when(doubt,
    call('<strong>Primero hay que confirmar si tiene nacionalidad española.</strong> Nacer o vivir en España no siempre significa tenerla.')+
    task('nacionalidad','Pregunta en el Registro Civil',par('Revisad sus documentos. Si tenéis dudas, preguntad cómo comprobar si tiene la nacionalidad española. Si la tiene, aunque también tenga otra, volved a la guía y marcad «Sí».')+par(localrc))) + when(foreign,
    call('<strong>Vamos a ver qué podéis hacer en España.</strong> Depende de su nacionalidad, de dónde se registró su nacimiento y de los documentos que queréis actualizar.')+
    task('origen','Comprobad si el trámite ya está resuelto en su país',par('Si su país ya reconoce la rectificación del nombre, del sexo registral o de ambos y su situación en España es regular, pedid a cada organismo español que actualice los documentos que os ha dado. Preguntad qué papeles tenéis que llevar.')+
    par('Si el trámite está pendiente, buscad a alguien que os asesore sobre extranjería. Si habéis pedido asilo o hay riesgo de persecución, pedid ayuda antes de contactar con el consulado.'))+
    task('extranjeria','Preguntad por los documentos que se expiden en España',par('Si podéis demostrar que en su país es imposible rectificar el sexo registral porque la ley no lo permite o porque en la práctica no se puede, preguntad por el artículo 50. Permite pedir que se actualice el dato «Sexo» y, si corresponde, el nombre en los documentos españoles. Hay que cumplir los demás requisitos, entre ellos los de edad.')+
    par('Si solo quiere rectificar el nombre, preguntad qué opciones hay para ese caso. '+link(ley+'#a5-2','Ley 4/2023, art. 50'))))
# Dejamos los términos oficiales del formulario junto a su explicación.
namecheck=helptext('¿Qué nombres se pueden elegir?',
    par('Podéis poner hasta dos nombres simples o uno compuesto. El nombre tiene que respetar su dignidad y no puede dar lugar a confusión sobre quién es. Tampoco puede coincidir con el de un hermano o hermana que viva y tenga los mismos apellidos.')+
    par('No pueden rechazarlo solo porque crean que es «de niño» o «de niña» y no coincida con su sexo registral. '+link(lrc+'#a51','Ley del Registro Civil, art. 51')))
name_rights=par(link(ley+'#a4-10','Ley 4/2023, art. 48')+' · '+link(ley+'#a5-3','Ley 4/2023, art. 51.1'))
name_proof=(
    par('<strong>No hace falta demostrar que ya usa ese nombre.</strong> Es el criterio que explica '+link(cb+'procedimiento-de-cambio-de-nombre/','Chrysallis')+' para menores trans que piden la rectificación del nombre por identidad sexual.')+
    helptext('¿Y si piden testigos o un papel del cole?',
        when(under16,par('Podéis decir «Pedimos la rectificación del nombre por identidad sexual. La instrucción sexta dice “sin necesidad de acreditar el uso previo del nombre solicitado”. ¿La revisamos?».'))+
        when(older,par('Puede decir «Solicito la rectificación del nombre por identidad sexual, conforme al artículo 48 de la Ley 4/2023. Según la instrucción sexta de 26 de mayo de 2023, no tengo que demostrar que ya uso este nombre».'))+
        par('El artículo 52 de la Ley del Registro Civil pide demostrar el uso habitual en el trámite general. Para la rectificación por identidad sexual, enseñad también la instrucción sexta. Si insisten, pedid por escrito qué norma exige esas pruebas.')+
        par(link(instr+'#se-2','Instrucción de 26 de mayo de 2023, sexta')+' · '+link(lrc+'#a52','Ley del Registro Civil, art. 52'))))
# Solo para solicitudes nuevas que se presentan directamente en el Registro.
# Sin provincia, el directorio nacional ya aparece en el recuadro de citas.
def elegir_oficina(siguiente, fuente):
    return (
        par('<strong>Podéis presentar la solicitud en cualquier oficina del Registro Civil</strong>, incluso en otra provincia. '+siguiente)+
        when(inv(region('XX')),par(link(REGISTRO,'Buscar otra oficina en cualquier provincia')))+
        par('Si os dicen «id a los juzgados», preguntad por la oficina del Registro Civil. A veces comparten edificio.')+
        helptext('¿Y si no hay cita o no nos han tratado bien?',
            par('Si aún no habéis presentado la solicitud, podéis probar en otra oficina. Algunas webs solo dan cita a quienes están empadronados en el municipio. Antes de ir, llamad y preguntad «Vivimos en otro municipio. ¿Cómo podemos presentar aquí la solicitud?».')+
            par('Si ya la habéis presentado, guardad el justificante y preguntad en esa oficina cómo va el trámite. Evitad presentar la misma solicitud dos veces.')+
            par(fuente)))

nameflow=when(namepath,
    task('modelo-nombre','Rellenad la solicitud para rectificar el nombre',
         when(under16,par('Si tiene menos de 16 años, la solicitud la presentan sus madres, padres o tutores. En el formulario os llaman «representantes legales».')+
              par(model('cambio-de-nombre-Menor-de-16','Solicitud de Chrysallis para menores de 16 años')))+
         when(older,par('Con 16 o 17 años puede firmar y presentar la solicitud por su cuenta. '+link(lrc+'#a57','Ley del Registro Civil, art. 57.3'))+
              par(model('cambio-de-nombre-Mayor-de-16','Solicitud de Chrysallis para 16 y 17 años')))+
         par('En el formulario van el nombre que figura ahora en el certificado de nacimiento y el que ha elegido. El sexo registral se queda como está. En los formularios y en el artículo 48 de la Ley 4/2023, este trámite se llama «cambio de nombre».')+
         name_proof+namecheck)+
    task('oficina-nombre','Elegid el Registro Civil y preguntad cómo entregar la solicitud',
         elegir_oficina('Para rectificar solo el nombre, Chrysallis recomienda empezar por la oficina de donde vivís. La oficina que recibe los papeles puede enviarlos a otra para que decida.',
                        link(lrc+'#a20','Ley del Registro Civil, art. 20.3'))+
         when(under16,par('Podéis decir «Queremos rectificar solo el nombre por identidad sexual. ¿Qué cita tenemos que pedir?». Preguntad cómo demostrar que podéis hacer el trámite en su nombre.'))+
         when(older,par('Puede decir «Quiero rectificar solo mi nombre por identidad sexual. ¿Qué cita tengo que pedir?».'))+
         helptext('¿Y si dicen que también hay que rectificar el sexo registral?',
              par('«El artículo 48 de la Ley 4/2023 permite pedir solo el cambio de nombre. El artículo 51.1 explica cómo deben quedar los documentos cuando el sexo registral sigue igual».')+name_rights)+
         par('Preguntad si hace falta llevar el certificado literal de nacimiento y qué documentos de identidad piden. Al entregar la solicitud, guardad el justificante.')+
         loclinks('nombre')+par(link(cert,'Pedir el certificado de nacimiento')))+
    task('oir','La cita para hablar de la rectificación del nombre',
         par('En el Registro tienen que escuchar a tu hijo, hija o hije y hablarle de forma que lo entienda. Preguntad quién tiene que ir. Después tendréis que esperar a que os comuniquen la decisión.')+
         par('Si solo se rectifica el nombre, no hacen falta las dos citas que se piden para rectificar el sexo registral.')))
judicialflow=when(court,
    task('juzgado','Preparad la solicitud para el juzgado',
         par('Con 12 o 13 años, tu hijo, hija o hije pide permiso para rectificar su sexo registral con vuestra ayuda. Este trámite se llama <strong>jurisdicción voluntaria</strong>. No necesitáis contratar a un abogado ni a un procurador.')+
         par('<strong>El Registro Civil y el juzgado a veces comparten edificio.</strong> Para pedir este permiso tenéis que acudir al juzgado que corresponde al domicilio de tu hijo, hija o hije. Si no tiene domicilio en España, cuenta el lugar donde reside en España.')+
         par('Buscad el Tribunal de Instancia que corresponde a ese municipio y preguntad por la sección de familia o la civil. '+link(ljv+'#a2-3','Ley 15/2015, art. 26 ter.1'))+
         when(both,par('Incluid el nombre que ha elegido. En la web de Chrysallis buscad el modelo «y cambio de nombre».')+namecheck)+
         when(sex,par('Indicad que quiere seguir usando su nombre. En la web de Chrysallis buscad el modelo «conservando nombre».'))+
         par(courtloc+' · '+link(judicial,'Formularios de Chrysallis al final de la página')))+
    task('pruebas','Buscad documentos o personas que puedan contar su historia',
         par('El juzgado necesita saber que lleva tiempo sintiendo que su sexo registral no le corresponde. Podéis aportar documentos del cole o del instituto o proponer que hablen personas adultas que le conozcan, incluidas amistades y familiares. No hace falta un diagnóstico ni haber seguido un tratamiento.')+
         par('Revisad la lista del formulario. Preparad el certificado literal de nacimiento, el padrón que indica dónde vive, vuestros documentos de identidad y su DNI si lo tiene. '+link(cert,'Pedir el certificado de nacimiento')))+
    task('resolucion','Acudid a la cita en el juzgado',
         par('El juez o la jueza hablará con tu hijo, hija o hije para saber si entiende qué supone la rectificación y si lleva tiempo queriéndola. También participa la Fiscalía. Pueden pediros más pruebas. Después os comunicarán la decisión por escrito.')+
         par(link(ljv+'#a2-2','Ley 15/2015, arts. 26 bis a 26 quinquies')))+
    task('testimonio','Comprobad que el Registro ha recibido la decisión',
         par('Si el juzgado autoriza la rectificación, enviará una copia oficial al Registro Civil. En los formularios la llaman «testimonio». Pedid una copia para vosotros y preguntad en el Registro si tenéis que ir o entregar algo más.')+
         when(noid,par('Si todavía no tiene DNI, preguntad antes de ir cómo puede identificarse.'))+loclinks('juzgado')+par(link(instr+'#se','Documentos que pide el Registro'))))
sexflow=when(registry,
    task('modelo-sexo','Rellenad la solicitud y reunid los documentos',
         when(teen,par('<strong>Tu hijo, hija o hije firma la solicitud.</strong> Le acompañáis al Registro quienes podéis tomar las decisiones importantes en su nombre. En el formulario os llaman «representantes legales».')+par(model('rectificacion-sexo-registral-14-a-16','Solicitud de Chrysallis para 14 y 15 años')))+
         when(older,par('Con 16 o 17 años puede firmar, entregar la solicitud e ir a las citas del Registro por su cuenta. También puede pedirte que le acompañes.')+par(model('rectificacion-sexo-registral-mayor-16','Solicitud de Chrysallis para 16 y 17 años')))+
         listof('<strong>En la primera página</strong>, donde dice «Sexo registral», marcad el dato que aparece ahora en el certificado de nacimiento.',
                '<strong>Más adelante</strong>, donde dice «rectificación del sexo», elegid la opción que empieza por el sexo registral que quiere tener a partir de ahora.')+
         when(both,par('Escribid también el nombre que ha elegido. Así podéis pedir ambas cosas en la misma solicitud.')+namecheck)+
         when(sex,par('Indicad que quiere mantener su nombre actual. También se aplican las reglas sobre los nombres.')+namecheck)+
         par('<strong>¿Qué hay que llevar?</strong>')+
         listof('El formulario de solicitud, ya relleno.',
                'Su DNI.'+when(teen,'También el DNI de sus representantes legales. Si alguno de vosotros no tiene DNI español, preguntad en la oficina qué documento llevar.'),
                'El certificado literal de nacimiento, una copia completa de los datos de nacimiento. Si el Registro puede obtenerlo, no hace falta que lo llevéis. '+link(cert,'Pedir el certificado'))+
         when(noid,note('Si aún no tiene DNI, preguntad en el Registro y en la Policía cómo conseguirlo antes de presentar la solicitud. '+link(dnidoc,'Cómo pedir el primer DNI')))+
         par('Para pedir la rectificación en el Registro no hace falta llevar el padrón ni informes médicos o psicológicos. Tampoco hace falta haber seguido un tratamiento. '+link(instr+'#se','Lista oficial de documentos')))+
    task('cita','Elegid el Registro Civil y entregad la solicitud',
         elegir_oficina('La oficina que elijáis se encargará del trámite. Buscad una a la que os resulte fácil volver para las dos citas.',
                        link(ley+'#a4-6','Ley 4/2023, arts. 44.2 y 45'))+
         par('Podéis entregar la solicitud en persona o enviarla por correo certificado. Guardad el justificante.')+
         par('El nombre de la cita varía según la oficina. Si no podéis reservar o no veis una opción clara, llamad a la oficina. Podéis decir «Queremos pedir la rectificación del sexo que figura en el Registro Civil, según la Ley 4/2023. ¿Qué cita elegimos?».')+
         loclinks('registro')+
         helptext('¿Qué escribimos si nos piden el motivo de la cita?',
              par('Si os preguntan quién presenta la solicitud, poned los datos de tu hijo, hija o hije tal como aparecen ahora en su documento de identidad.')+
              when(both,par('Podéis escribir «Rectificación registral del nombre y de la mención del sexo (Ley 4/2023)».'))+
              when(sex,par('Podéis escribir «Rectificación registral de la mención del sexo sin modificar el nombre (Ley 4/2023)».'))+
              when(teen,par('Podéis añadir su edad para que sepan que vais a acompañarle.')))+
         par('Preguntad si ese día solo vais a entregar papeles o si también vais a hablar con la persona que lleva el trámite. Esa conversación es la primera «comparecencia».'))+
    task('primera','La primera cita',
         par('En el Registro le preguntarán a tu hijo, hija o hije qué datos quiere rectificar. La conversación debe ser en un lugar donde no os oigan otras personas. Deben llamarle por el nombre que ha elegido y explicarle qué supone la rectificación, qué apoyos hay y qué podría hacer si más adelante quisiera volver atrás.')+
         when(teen,par('Tu papel es acompañarle. Deja que lo cuente con sus propias palabras.'))+
         par('Lo que se hable quedará por escrito en un documento llamado <strong>acta</strong>. Antes de firmar, comprobad que el acta recoge bien lo que ha solicitado, incluido el nombre si quiere rectificarlo.')+
         par('<strong>Apuntad el día de esta conversación.</strong> Ese día empieza el plazo de tres meses para que os vuelvan a citar. Si solo habéis entregado los papeles, el plazo aún no ha empezado.')+
         helptext('¿Qué significa «traslado total del folio registral»?',
             par('Es pasar la inscripción de nacimiento a una hoja nueva del Registro. Es opcional y solo se puede pedir si esa inscripción se rige por la ley de 1957. Si lo veis en el formulario, preguntad en la primera cita si se aplica a vuestro caso. '+link(instr+'#te','Instrucción tercera'))))+
    task('segunda','La segunda cita para confirmar su decisión',
         par('Le preguntarán si mantiene su decisión. A esto lo llaman «ratificar».')+
         listof('El Registro tiene <strong>hasta tres meses desde la primera conversación</strong> para volver a citarle. Puede hacerlo antes.',
                'Si mantiene su decisión, el Registro tiene <strong>un mes desde la segunda cita</strong> para resolver la solicitud.')+
         par('Antes de pedir el DNI, comprobad que la rectificación ya figura en el Registro.')))
# Cada organismo mantiene sus propios datos.
post=phase('Actualizar los documentos')+task('inscripcion','Pedid el certificado de nacimiento actualizado',
    par('Comprobad que el certificado ya recoge los datos actualizados. Si es para el DNI, decidlo al pedirlo.')+
    helptext('¿Cómo lo pido por internet?',par('En la web de Justicia, elegid la solicitud general si pedís el certificado para otra persona o para un trámite concreto. La opción de un solo clic sirve para pedir el certificado propio.'))+
    par(link(cert,'Pedir el certificado de nacimiento'))+
    when(namepath,par('Aunque solo se rectifique el nombre, los nuevos documentos tienen que llevar el que ya figura en el Registro. '+link(ley+'#a5-3','Ley 4/2023, art. 51')))+
    when(marker+inv(kid),par('Una vez que la rectificación consta en el Registro, podéis pedir que vuelvan a emitir documentos, títulos y certificados con los datos nuevos. '+link(ley+'#a4-11','Ley 4/2023, art. 49')))) + when(hasid,task('renovacion','Preparad lo que hace falta para renovar el DNI',
    par('No esperéis a que caduque. Pedid la renovación por «variación de datos». Tendrá el mismo número. Si el DNI está en vigor, esta renovación es gratuita. '+link(interior+'tasas/dni/index.html','Consultar las tasas'))+
    listof('El DNI que tiene ahora.', 'Una foto reciente en color de 32 × 26 mm, con fondo blanco.', 'El certificado del Registro Civil con los datos actualizados. El día de la cita no puede tener más de seis meses.'))) + when(noid,
    task('primero','Preparad su primer DNI',
        when(checked('hasta11','a12'),par('Hasta los 14 años el DNI es voluntario. Si preferís esperar, podéis saltar directamente al paso de la Seguridad Social.'))+
        when(checked('a14','a16'),par('Si tiene nacionalidad española y vive en España, necesita DNI desde los 14 años. Si aún no lo tiene, pedidlo cuanto antes.'))+
        par('Llevad una foto reciente en color de 32 × 26 mm, con fondo blanco. Preguntad si la Policía puede consultar los datos del Registro y del padrón. Si no puede, llevad también estos documentos.')+
        listof('El certificado literal de nacimiento para el primer DNI, de hace seis meses como máximo.',
               'Un volante o certificado de empadronamiento, de hace tres meses como máximo.')+
        par('Si recibió el primer DNI mientras esperabais la resolución, volved al inicio y elegid «El Registro ya ha actualizado los datos» y «Sí, ya tiene».')))+task('policia','Pedid cita en la Policía para el DNI',
    when(noid+checked('hasta11','a12'),par('<strong>Solo si vais a pedir el DNI ahora.</strong>'))+
    par('Tu hijo, hija o hije tiene que ir en persona, también con 16 o 17 años. Tiene que acompañarle una de las personas que pueden tomar decisiones en su nombre, normalmente su madre, padre o tutor. También puede ir alguien a quien hayan dado un poder para este trámite.')+
    par('Quien le acompañe debe llevar su documento de identidad y un documento que demuestre que puede acompañarle. Si nadie puede ir o si se ha emancipado, preguntad en la Policía antes de la cita.')+
    par(link(citapol,'Pedir cita para el DNI o el pasaporte')+' · '+link(dnidoc,'Qué llevar a la Policía')))+task('tgss','Comprobad sus datos en la Seguridad Social',
    par('Si ya tiene número de la Seguridad Social, mirad si sigue apareciendo el nombre o el sexo registral de antes. Si es así, pedid a la Tesorería General de la Seguridad Social (TGSS) que actualice los datos. El número se mantiene.')+
    helptext('¿Cómo se rellena el formulario TA.1?',
        par('Marcad «Variación de datos». Rellenad estas casillas en mayúsculas.')+
        listof('<strong>1.1.</strong> Apellidos y nombre actualizados.',
               '<strong>1.2.</strong> Si se ha rectificado el sexo registral, indicad en «Sexo» el dato que figura ahora en el Registro Civil.',
               '<strong>1.3 y 1.4.</strong> Tipo de documento y su número.',
               '<strong>1.5.</strong> El número de la Seguridad Social que ya tiene.',
               '<strong>2.1.</strong> En el motivo escribid «Rectificación del nombre en el Registro Civil», «Rectificación del sexo registral» o ambos, según vuestro caso.')+
        par('Adjuntad el documento de identidad actualizado. Si todavía no tiene DNI, preguntad en la Tesorería cómo demostrar su identidad.'))+
    par(link(ss+'Trabajadores/Afiliacion/10817/31190/572/?changeLanguage=es','Descargar el formulario TA.1')))+task('inss','Revisad los datos de la asistencia sanitaria',
    par('Si tu hijo, hija o hije tiene la asistencia sanitaria a través de ti, en la Seguridad Social tú figuras como «titular». Si la tiene a través de otra persona, pedidle que revise los datos.')+
    par('Si siguen mal, pedid que los corrijan en el Instituto Nacional de la Seguridad Social (INSS). No hace falta volver a darle de alta.')+
    helptext('¿Y si el INSS aún no tiene su número de DNI?',
        par('Si ya tiene DNI, la persona titular puede comunicarlo antes de los 14 años y debe hacerlo a partir de esa edad. Comunicar el DNI solo añade ese número. Si el nombre o el sexo registral están mal, hay que pedir que los corrijan aparte. '+link(ss+'HerramientasWeb/8ab57381-fb6f-4b5e-a081-1d0832c94107/inss_as21','Cómo comunicar el DNI')))+
    par(link(inss,'Oficinas y citas de la Seguridad Social')))+task('tarjeta','Pasad por vuestro centro de salud',
    par('Podéis decir «El Registro Civil ya ha actualizado sus datos. ¿Podéis revisar su ficha y decirnos si hace falta una tarjeta nueva?». Tened a mano la tarjeta actual, el certificado del Registro y su DNI actualizado si ya lo tiene. Revisad también las citas pendientes y las recetas.')+
    healthlinks)+task('colegio','Hablad con el cole o el instituto',
    par('Pregúntale primero a tu hijo, hija o hije cómo quiere contarlo y a quién. En secretaría, pedid que revisen las listas de clase, el correo, el aula virtual, el expediente, los títulos y los certificados. Pedid que no se comparta su nombre anterior.')+
    when(inv(region('XX')),par('Cuando secretaría os confirme que ha actualizado los datos, revisad también el nombre en la aplicación o la web que usáis para el cole. Si sigue saliendo el anterior, avisad al centro.')+schoollinks)+
    par('Repasad también dónde sigue apareciendo el dato anterior. Puede ser en el padrón, Hacienda, el abono de transporte, las actividades, el seguro o el banco. Preguntad qué necesitan antes de enviar documentación.'))+task('pasaporte','Si necesita pasaporte, comprobad quién tiene que dar permiso',
    par('Para el pasaporte, incluso con 16 o 17 años, tienen que dar permiso todas las personas que tengan la patria potestad o la tutela. Podéis darlo por separado. Si falta algún permiso, hace falta autorización del juzgado.')+
    when(family+only,par('Comprobad que el documento que te permite hacer el trámite en el Registro también te permite pedir el pasaporte sin otra firma.'))+
    par('Tu hijo, hija o hije tiene que acudir a la cita. Si hay dudas o alguien se opone, consultad antes de organizar el viaje.')+
    helptext('¿Qué llevamos a la cita del pasaporte?',
         when(noid+checked('hasta11','a12'),par('Si aún no tiene DNI y no ha cumplido 14 años, pedid el certificado literal de nacimiento específico para pasaporte. Si ya tiene DNI, llevadlo actualizado.'))+
         when(either(hasid,checked('a14','a16')),par('Llevad el DNI actualizado.'))+
         par('Llevad también el pasaporte en vigor si lo tiene, los documentos de identidad de quienes dan permiso y un documento que demuestre que son sus madres, padres o tutores. Hace falta una foto salvo que ese mismo día le hayan hecho o renovado el DNI.'))+
    par(link(interior+'pasaporte/procedimiento-de-expedicion/index.html','Qué pide la Policía para el pasaporte')))
overview=(
    when(spanish+limited+both+checked('ahora'),note('Estos pasos son para rectificar solo el nombre ahora. Si más adelante quiere rectificar el sexo registral, podéis volver a la guía cuando cumpla 12 años.'))+
    when(eligible+family+only,note('Lleva el documento que demuestra que puedes hacer este trámite sin que tenga que intervenir otra persona adulta. Si tienes dudas, pregúntalo antes de ir.'))+
    when(spanish+older+request,call('<strong>Con 16 o 17 años puede presentar la solicitud sin permiso de la familia.</strong> Si quiere que le acompañes, podéis ir juntos. Más abajo veréis quién tiene que ir para el DNI y el pasaporte.'))+
    when(spanish+name,call('<strong>Se puede pedir solo la rectificación del nombre a cualquier edad.</strong> No hace falta rectificar el sexo registral ni comprometerse a hacerlo más adelante.'+
         par('Una persona no binaria puede elegir esta vía si ninguna de las dos opciones del Registro la representa. En sus documentos figurará el nombre que ha elegido y el sexo registral seguirá igual.')+name_rights))+
    when(eligible+court,call('<strong>El primer paso es pedir permiso al juzgado.</strong> Con 12 o 13 años, el juzgado tiene que autorizar la rectificación del sexo registral antes de que el Registro pueda anotarla.'))+
    when(eligible+teen+marker,call('<strong>Empezad por el Registro Civil.</strong> Con 14 o 15 años, tu hijo, hija o hije presenta su solicitud. Tu papel es acompañarle.'))+
    when(eligible+done,call('<strong>Ya podéis poner al día sus documentos.</strong> No siempre se actualizan todos a la vez. Comprobadlos uno a uno.'))+
    when(eligible+family+ok,par('<strong>¿Estáis de acuerdo, pero no podéis ir a la vez?</strong> Antes de pedir cita, llamad a la oficina. Podéis preguntar «¿Puede acompañarle solo uno de los dos? ¿Tiene que firmar algo la otra persona? ¿Necesita otra cita?».'))+
    when(eligible+request,phase('En el Registro Civil o el juzgado')+nameflow+judicialflow+sexflow+
      note('Si os falta algún papel o si os dicen que no, pedid que os lo expliquen por escrito. Guardad la fecha en la que os lo comunican. Si queréis que revisen la decisión, preguntad enseguida cómo recurrir y cuánto tiempo tenéis. Poner una queja no sustituye al recurso.'))+
    opposition+special+when(eligible,post))
# Textos de la portada, controles y fuentes de consulta
sources=f'''<details class="cg-sources"><summary>Sobre esta guía y sus fuentes</summary>
<p>Esta guía es para familias de peques y adolescentes trans en España. Os ayuda a rectificar el nombre, el sexo registral o ambas cosas, y a actualizar los documentos después. Lo primero es escuchar qué quiere hacer tu hijo, hija o hije y respetar sus tiempos.</p>
<p>Si ya hay una solicitud en marcha, vivís fuera de España, hay dudas sobre la tutela o queréis revertir una rectificación anterior, pedid ayuda para vuestro caso. Para volver al sexo registral anterior hay que esperar seis meses desde que se anotó la rectificación. Si después se quiere volver a rectificar el sexo registral, hace falta permiso del juzgado (art. 47 de la Ley 4/2023).</p>
<p>La ley es estatal. La forma de pedir cita puede cambiar de una oficina a otra. Usamos la provincia para mostrarte oficinas cercanas, el servicio de salud y un recurso para familias del centro educativo. Consultad en la oficina si tenéis dudas sobre qué cita pedir. Las normas de familia que se aplican a vuestro caso pueden variar.</p>
{listof(link(ley+'#a4-5','Ley 4/2023, arts. 43 a 51')+' · Edad, procedimiento y documentos',link(instr,'Instrucción de 26 de mayo de 2023')+' · Criterios del Registro Civil',link(lrc+'#a20','Ley del Registro Civil, arts. 20, 51, 52 y 57')+' · Presentación y nombre',link(lrc+'#a91','Ley del Registro Civil, art. 91.2')+' · Rectificación del nombre y del sexo registral',link(ljv+'#a2-2','Ley 15/2015, arts. 26 bis a 26 quinquies, 28 y 86')+' · Vía judicial',link(cc+'#art156','Código Civil, arts. 156, 235 y 236')+' · Familia y representación',link(lo+'#a5','Ley Orgánica 1/2025, arts. 4 y 5')+' · Negociación previa y excepciones',link(boe+'2025-6601#a6','Real Decreto 255/2025, arts. 4, 6 y 8')+' · DNI',link(cb+'rectificacion-registral-de-la-mencion-relativa-al-sexo/','Chrysallis, modelos de rectificación registral'),link(cb+'procedimiento-de-cambio-de-nombre/','Chrysallis, solicitudes de cambio de nombre'),link(boe+'2003-13978#a4','Real Decreto 896/2003, art. 4')+' · Pasaporte')}
<p>Versión 1.0.4 · 31 de diciembre de 2026. Esta guía ofrece orientación general para las 17 comunidades autónomas, Ceuta y Melilla. Si tenéis dudas sobre vuestro caso, pedid asesoramiento jurídico. Los enlaces llevan a las páginas de los servicios y a guías de ayuda. Los formularios y las citas pueden cambiar.</p></details>'''
logo=base64.b64encode((src/'chrysallis-logo.png').read_bytes()).decode('ascii')
intro=f'''<div class="cg-left"><div class="cg-intro"><div class="cg-kicker">Registro Civil <span>·</span> España</div>
<h1><span>Rectificación de nombre</span> <span>y <em>sexo registral</em></span></h1>
<p>Cada familia tiene su ritmo. Te acompañamos paso a paso, desde la primera cita hasta que tenga sus documentos al día.</p></div>
<div class="cg-art"><img src="data:image/png;base64,{logo}" alt="Chrysallis" width="1785" height="1782"></div></div>'''
printname='''<div class="cg-printname">Guía para familias · Registro Civil · España · v1.0.4</div>'''
panelnav=f'''<p class="cg-error" role="alert"></p>
<div class="cg-nav cg-js"><button type="button" data-back class="cg-link">{icon('back')} Atrás</button>
<button type="button" class="cg-btn" data-next><span>Continuar</span>{icon('arrow')}</button></div>'''
planlabels=''.join(when(checked(x)+(inv(kid+spanish) if x=='ambos' else ''),'<span>'+t+'</span>') for x,t in [('nombre','Solo nombre'),('ambos','Nombre y sexo registral'),('sexo','Solo sexo registral'),('hecho','Datos ya actualizados'),('hasta11','Menos de 12 años'),('a12','12 o 13 años'),('a14','14 o 15 años'),('a16','16 o 17 años')])
planlabels=when(spanish+kid+both+checked('ahora'),'<span>Solo el nombre por ahora</span>')+when(spanish+kid+both+checked('espera'),'<span>Ambas cosas más adelante</span>')+planlabels
result=when(ready,f'''<section class="cg-plan" tabindex="-1" aria-label="Guía personalizada">
{printname}<div class="cg-action cg-js"><button class="cg-link" type="button" data-edit>{icon('back')} Revisar respuestas</button>
<button class="cg-btn" type="button" data-print>{icon('print')} Imprimir o guardar PDF</button></div>
<h2>Por dónde empezar</h2><div class="cg-summary" aria-live="polite">{planlabels}{ubicacion}</div>
<div class="cg-example" hidden><strong>Un ejemplo para orientarte</strong>
<p>Imagina que tu hijo, hija o hije tiene 14 o 15 años, nacionalidad española y DNI. Quiere rectificar su nombre y su sexo registral. En casa estáis de acuerdo. Para ver vuestro caso, pulsa «Revisar respuestas».</p>
<div class="cg-js cg-switch"><label for="cg-demo-prov">Provincia o ciudad del ejemplo</label><select autocomplete="off" id="cg-demo-prov">{sampleoptions}</select></div></div>
<p class="cg-guidance">Marca cada paso cuando lo hayáis hecho. Para conservar la lista, imprímela o guárdala como PDF antes de salir.</p>
<p class="cg-plain">Si cambias las respuestas, revisa las marcas o pulsa «Empezar de nuevo». Puedes imprimir la guía desde el navegador.</p>
{overview}
{when(inv(blocked),'<div class="cg-contact"><strong>¿Te han quedado dudas?</strong>'+local_contacts+par('Para dudas legales, puedes escribir a '+contact+'. En el primer mensaje cuéntales qué te preocupa sin incluir nombres, números de DNI ni documentos.')+'</div>')}
<p class="cg-fine">Orientación general para España · 31/12/2026. Confirmad el procedimiento en la oficina que corresponda.</p>
<div class="cg-action cg-js"><button type="button" class="cg-link" data-edit>{icon("back")} Revisar respuestas</button><button type="button" class="cg-btn" data-print>{icon("print")} Imprimir o guardar PDF</button></div>
</section>''')
fragment=f'''<div id="ch-guia" lang="es">
<div class="cg-fallback">Esta guía necesita un navegador actualizado y estilos activos. Si necesitas ayuda, escribe a {contact}.</div>
<div class="cg-main" hidden>
<div class="cg-top"><span class="cg-title"><span class="cg-mark" aria-hidden="true"><i></i><i></i><i></i><i></i></span> Guía para familias</span><span class="cg-date">31 de diciembre de 2026</span></div>
<form autocomplete="off" method="dialog" class="cg-form">
<div class="cg-card">{intro}<div class="cg-right">
{p1}{p2}{p3}{p4}{panelnav}
</div></div>
<div class="cg-results">{result}</div>
<div class="cg-base"><span>{icon('lock')} La guía no guarda ni envía tus respuestas.</span>
<button type="reset" class="cg-link cg-reset">{icon('reset')} Empezar de nuevo</button></div>
</form>
<footer class="cg-foot">{sources}
<div class="cg-help">{icon("help")}{link(cb+'contacto_chrysallis_familias_menores_trans/','Contacto de Chrysallis')}</div></footer>
</div></div>'''
# Las variantes de WordPress usan los mismos datos, enlaces y reglas.
selected='\n'.join(f'#ch-guia:where({c}) .cg-if-{i}[hidden]{{display:block!important}}' for c,i in rules.items())
# El indicador sigue la misma ruta que las preguntas, incluso sin JavaScript.
three=either(stage3+inv(family)+eligible,stage4+blocked)
two=stage4+inv(family)+inv(eligible)
def progress(cond, label, total):
    base=f'#ch-guia:where({cond})'
    return (
        f'{base} .cg-full{{display:none}}\n'
        f'{base} .cg-{label}{{display:inline}}\n'
        f'{base} .cg-bars{{grid-template-columns:repeat({total},1fr)}}\n'
        f'{base} .cg-bars i:nth-child(n+{total+1}){{display:none}}\n')
style=read('style.css')+'\n@supports selector(:has(input:checked)){\n'+selected+'\n'+progress(three,'short',3)+progress(two,'brief',2)+'}'
js=read('steps.js')
header='''<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="canonical" href="https://chrysallis.org/guia-registro-civil/">
<meta name="referrer" content="no-referrer">
<meta name="color-scheme" content="light">
<title>Rectificación de nombre y sexo registral en España · Guía para familias</title>
<meta name="description" content="Guía paso a paso para familias de menores trans. Consulta dónde pedir cita, qué documentos llevar al Registro Civil y cómo actualizar el DNI, la tarjeta sanitaria y los datos del cole.">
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
