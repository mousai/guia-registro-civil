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
    // Los contenedores CSS deciden qué preguntas hacen falta. La navegación
    // solo busca la siguiente o la anterior que corresponda a esta familia.
    function adjacent(delta) {
      let i = pos + delta;
      while (i > 0 && i < pages.length &&
             getComputedStyle(pages[i].parentElement).display === 'none') i += delta;
      return Math.max(0,i);
    }
    function updateNext() {
      const ready = getComputedStyle(plan.parentElement).display !== 'none';
      const last = pos === pages.length-1 || (ready && adjacent(1) === pages.length);
      one('[data-next] span').textContent = last ? 'Ver mi guía' : 'Continuar';
    }
    function show(i, focus = true) {
      pos = i;
      if (i !== pages.length) root.classList.remove('cg-demo');
      const end = pos === pages.length;
      root.classList.toggle('cg-final',end);
      root.classList.toggle('cg-start',pos === 0);
      pages.forEach((section,j) => section.classList.toggle('cg-off',pos !== j));
      updateNext();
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
      show(adjacent(1));
    }
    form.addEventListener('submit',e=>e.preventDefault());
    form.addEventListener('change',e=>{
      if (e.target.type === 'checkbox') return;
      if (e.target.id === 'cg-demo-prov' && root.classList.contains('cg-demo')) {
        one('#cg-prov').value=e.target.value;
      }
      error.textContent = '';
      all('.cg-task input').forEach(el => {el.checked=false});
      if (['cg-via','cg-edad','cg-nac'].includes(e.target.name)) {
        all('[name="cg-ahora"]').forEach(el=>{el.checked=false});
      }
      if (['cg-via','cg-edad','cg-nac','cg-ahora'].includes(e.target.name)) {
        all('[name="cg-familia"]').forEach(el=>{el.checked=false});
      }
      updateNext();
    });
    const sample = one('[data-sample]');
    if (sample) sample.addEventListener('click', () => {
      all('input').forEach(el => {el.checked=false});
      ['ambos','a14','es','acuerdo','dni'].forEach(id => {one('#cg-'+id).checked=true});
      const demo=one('#cg-demo-prov');
      const province=one('#cg-prov');
      demo.value = province.selectedOptions[0]?.dataset.p ? province.value : 'Madrid';
      province.value = demo.value;
      root.classList.add('cg-demo');
      show(pages.length);
    });
    one('[data-next]').addEventListener('click',next);
    one('[data-back]').addEventListener('click',()=>show(adjacent(-1)));
    all('[data-edit]').forEach(btn=>btn.addEventListener('click',()=>show(0)));
    all('[data-print]').forEach(btn=>btn.addEventListener('click',()=>window.print()));
    form.addEventListener('reset',()=>{
      all('details').forEach(el=>{el.open=false});
      setTimeout(()=>show(0),0);
    });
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
