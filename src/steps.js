/* Navegación opcional. El contenido y las decisiones también funcionan sin JS. */
(function () {
  'use strict';
  function iniciar() {
    const root = document.getElementById('ch-guia');
    if (!root || root.classList.contains('cg-active') || !window.CSS ||
        !CSS.supports('selector(:has(input:checked))')) return;
    const one = selector => root.querySelector(selector);
    const all = selector => Array.from(root.querySelectorAll(selector));
    const form = one('form');
    const pages = all('.cg-page');
    const plan = one('.cg-plan');
    const error = one('.cg-error');
    const visible = el => el.getClientRects().length > 0;
    if (!form || pages.length !== 4 || !plan || !one('[data-next]') ||
        !one('#cg-nombre') || !one('#cg-prov') || !visible(pages[0])) return;
    let pos = 0;
    function show(i, focus = true) {
      pos = i;
      if (i !== pages.length) root.classList.remove('cg-demo');
      const end = pos === pages.length;
      root.classList.toggle('cg-final',end);
      root.classList.toggle('cg-start',pos === 0);
      pages.forEach((section,j) => section.classList.toggle('cg-off',pos !== j));
      one('[data-next] span').textContent = pos === 3 ? 'Ver mi guía' : 'Continuar';
      error.textContent = '';
      if (!focus) return;
      const panel = end ? plan : pages[pos];
      if (!visible(panel)) {
        // Si un editor ha modificado la estructura, volver a la versión continua.
        root.classList.remove('cg-active','cg-start','cg-final');
        pages.forEach(el => el.classList.remove('cg-off'));
        return;
      }
      panel.focus({preventScroll:true});
      const box = panel.getBoundingClientRect();
      if (end || box.top < 8 || box.bottom > window.innerHeight - 80)
        panel.scrollIntoView({block:'start'});
    }
    function next() {
      if (pos >= pages.length) return;
      const fields=Array.from(pages[pos].querySelectorAll('fieldset,select')).filter(visible);
      for (const field of fields) {
        const select=field.tagName === 'SELECT';
        if (select ? !field.value : !field.querySelector('input:checked')) {
          error.textContent=select ? 'Elige una provincia o «Prefiero no indicarla».' :
            'Elige una opción para continuar. '+field.querySelector('legend').textContent;
          (select ? field : field.querySelector('input')).focus();
          return;
        }
      }
      show(pos+1);
    }
    form.addEventListener('submit',e=>e.preventDefault());
    form.addEventListener('change',e=>{
      if (e.target.type === 'checkbox') return;
      error.textContent = '';
      all('.cg-task input').forEach(el => {el.checked=false});
      if (['cg-via','cg-edad','cg-nac'].includes(e.target.name)) {
        all('[name="cg-ahora"]').forEach(el=>{el.checked=false});
      }
      if (['cg-via','cg-edad','cg-nac','cg-ahora'].includes(e.target.name)) {
        all('[name="cg-familia"]').forEach(el=>{el.checked=false});
      }
    });
    const sample = one('[data-sample]');
    if (sample) sample.addEventListener('click', () => {
      all('input').forEach(el => {el.checked=false});
      ['ambos','a14','es','acuerdo','dni'].forEach(id => {one('#cg-'+id).checked=true});
      one('#cg-prov').value = 'Madrid';
      root.classList.add('cg-demo');
      show(pages.length);
    });
    one('[data-next]').addEventListener('click',next);
    one('[data-back]').addEventListener('click',()=>show(Math.max(0,pos-1)));
    all('[data-edit]').forEach(btn=>btn.addEventListener('click',()=>show(0)));
    all('[data-print]').forEach(btn=>btn.addEventListener('click',()=>window.print()));
    form.addEventListener('reset',()=>{setTimeout(()=>show(0),0)});
    const copy = one('[data-copy]');
    if (copy) copy.addEventListener('click',async ()=>{
      const msg=one('.cg-copymsg');
      try {
        await navigator.clipboard.writeText(one('.cg-template').innerText);
        msg.textContent='Ficha copiada. No incluye respuestas.';
      } catch {
        msg.textContent='Selecciona y copia el texto de la ficha.';
      }
    });
    root.classList.add('cg-active');
    show(0,false);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded',iniciar,{once:true});
  else iniciar();
})();
