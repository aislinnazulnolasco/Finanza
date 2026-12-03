/* Finanza. Front-end progresivo. Los saldos siempre vienen del servidor Django; no hay datos falsos. */
document.addEventListener('DOMContentLoaded', () => {
  const links = document.querySelectorAll('.nav-link');
  links.forEach(link => { if (new URL(link.href).pathname === location.pathname) link.classList.add('active'); });
  const menu = document.querySelector('.sidebar');
  document.querySelector('[data-toggle-menu]')?.addEventListener('click', () => menu?.classList.toggle('open'));
  document.addEventListener('click', event => {
    if (menu && menu.classList.contains('open') && !menu.contains(event.target) && !event.target.closest('[data-toggle-menu]')) menu.classList.remove('open');
  });
  document.querySelectorAll('[data-dismiss]').forEach(button => button.addEventListener('click', () => button.closest('.notice')?.remove()));
  function renderBars(data) {
    const map = {fijos:Number(data.fijos || 0), variables:Number(data.variables || 0), imprevistos:Number(data.imprevistos || 0)};
    const total = Object.values(map).reduce((a,b)=>a+b,0);
    const mx = Math.max(1,total);
    Object.entries(map).forEach(([k,v]) => {
      const el = document.querySelector(`[data-bar="${k}"]`);
      if (el) el.style.width = `${Math.min(100,Math.max(0,100*v/mx))}%`;
    });
  }
  const bars = document.querySelector('#grafica-gastos');
  if (bars) renderBars({fijos:bars.dataset.fijos,variables:bars.dataset.variables,imprevistos:bars.dataset.imprevistos});
  // Presupuestos: la fecha final se calcula sola según el periodo elegido y no se puede cambiar a mano.
  // Semanal: inicio + 6 días (7 días en total). Quincenal: inicio + 14 días (15 días en total).
  // Mensual: el día anterior al mismo día del mes siguiente; si el mes siguiente es más corto,
  // se usa su último día (ej. 31 de enero -> 28 de febrero, fin el 27). Mismas reglas que Presupuesto.clean().
  const periodoEl = document.querySelector('#id_periodo');
  const inicioEl = document.querySelector('#id_fecha_inicio');
  const finEl = document.querySelector('#id_fecha_fin');
  if (periodoEl && inicioEl && finEl) {
    const aISO = fecha => `${fecha.getFullYear()}-${String(fecha.getMonth() + 1).padStart(2, '0')}-${String(fecha.getDate()).padStart(2, '0')}`;
    const calcularFin = () => {
      if (!inicioEl.value || !periodoEl.value) return;
      const partes = inicioEl.value.split('-').map(Number);
      const inicio = new Date(partes[0], partes[1] - 1, partes[2]);
      if (Number.isNaN(inicio.getTime())) return;
      let fin;
      if (periodoEl.value === 'SEMANAL') fin = new Date(inicio.getFullYear(), inicio.getMonth(), inicio.getDate() + 6);
      else if (periodoEl.value === 'QUINCENAL') fin = new Date(inicio.getFullYear(), inicio.getMonth(), inicio.getDate() + 14);
      else if (periodoEl.value === 'MENSUAL') {
        const proximo = new Date(inicio.getFullYear(), inicio.getMonth() + 1, 1);
        const ultimoDia = new Date(proximo.getFullYear(), proximo.getMonth() + 1, 0).getDate();
        proximo.setDate(Math.min(inicio.getDate(), ultimoDia));
        fin = new Date(proximo.getFullYear(), proximo.getMonth(), proximo.getDate() - 1);
      } else return;
      finEl.value = aISO(fin);
    };
    // readonly (NO disabled): el valor sí se envía al guardar, pero no se puede escribir a mano.
    finEl.readOnly = true;
    finEl.setAttribute('aria-readonly', 'true');
    finEl.title = 'La fecha final se calcula sola según el periodo elegido.';
    if (!document.querySelector('#nota-fecha-fin')) {
      const nota = document.createElement('small');
      nota.id = 'nota-fecha-fin';
      nota.className = 'hint';
      nota.textContent = 'La fecha final se calcula sola según el periodo elegido y no se puede cambiar a mano.';
      finEl.insertAdjacentElement('afterend', nota);
    }
    periodoEl.addEventListener('change', calcularFin);
    inicioEl.addEventListener('change', calcularFin);
    finEl.addEventListener('change', calcularFin);
    calcularFin();
  }
  const money = amount => new Intl.NumberFormat('es-MX',{style:'currency',currency:'MXN',minimumFractionDigits:2}).format(Number(amount));
  // Las peticiones GET no necesitan CSRF; Django protege por sesión y dueño del recurso.
  document.querySelector('#rango-form')?.addEventListener('submit', async event => {
    event.preventDefault();
    const form = event.currentTarget;
    const qs = new URLSearchParams(new FormData(form));
    const url = `${location.pathname}?${qs}`;
    const boton = form.querySelector('button[type="submit"]');
    if (boton) boton.disabled = true;
    try {
      // Datos JSON para métricas y gráficas; HTML nuevo para tarjetas dependientes del periodo.
      const [response,htmlResponse] = await Promise.all([
        fetch(`/api/resumen/?${qs}`,{credentials:'same-origin',headers:{'Accept':'application/json'}}),
        fetch(url,{credentials:'same-origin',headers:{'Accept':'text/html'}})
      ]);
      if (!response.ok || !htmlResponse.ok) throw new Error('Respuesta no disponible');
      const datos = await response.json();
      const documento = new DOMParser().parseFromString(await htmlResponse.text(),'text/html');
      const anteriores = document.querySelectorAll('.dashboard-columns');
      const nuevos = documento.querySelectorAll('.dashboard-columns');
      if (anteriores.length !== nuevos.length) throw new Error('Secciones no encontradas');
      anteriores.forEach((anterior,i) => anterior.replaceWith(nuevos[i]));
      Object.keys(datos).forEach(k => {
        document.querySelectorAll(`[data-metric="${k}"]`).forEach(el => el.textContent = money(datos[k]));
        document.querySelectorAll(`[data-bar-value="${k}"]`).forEach(el => el.textContent = money(datos[k]));
      });
      renderBars(datos);
      history.replaceState(null,'',url);
    } catch(e) {
      // Degradación progresiva: el formulario también funciona sin JavaScript.
      location.assign(url);
    } finally {
      if (boton) boton.disabled = false;
    }
  });
});
