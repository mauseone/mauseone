{
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const all = () => window.PHOTOS.concat(window.EXTRAS || []);
  const byId = id => all().find(p => p.id === id);
  window.byId = byId; window.allPhotos = all;
  const year = p => p.date.split(' ')[1];

  // One print: photo on the front, the back of the print on the reverse.
  window.printHTML = (p, opts = {}) => `
    <figure class="print" tabindex="0" role="button" aria-pressed="false"
      aria-label="${esc(p.place)}, ${esc(year(p))}. Press to turn the print over." data-id="${esc(p.id)}">
      <div class="card">
        <div class="face front"><img src="${window.ASSET || ''}img/${esc(p.id)}.jpg${window.V ? '?v=' + window.V : ''}" width="${p.w}" height="${p.h}" alt="${esc(p.alt)}" loading="${opts.eager ? 'eager' : 'lazy'}" decoding="async"></div>
        <div class="face back" aria-hidden="true">
          <div>
            <div class="row"><div class="place">${esc(p.place)}</div><div class="date">${esc(p.date)}</div></div>
            ${p.title ? `<div class="title">“${esc(p.title)}”</div>` : ''}
          </div>
          <div class="note">${p.back ? esc(p.back) : '<span style="opacity:.45">(one-liner to come)</span>'}</div>
          <div>
            <div class="specs">${p.specs.map(s => `<span>${esc(s)}</span>`).join('')}</div>
            <div class="stamp">Proof of life · Mause</div>
          </div>
        </div>
      </div>
      <figcaption class="cap"><span>${esc(p.place)}, ${esc(year(p))}</span><span class="turn">↻ <span class="a">turn over</span><span class="b">turn back</span></span></figcaption>
    </figure>`;

  window.renderPrints = (el, ids, opts) => {
    if (!el) return;
    el.innerHTML = ids.map(byId).filter(Boolean).map(p => printHTML(p, opts)).join('');
  };

  const flip = el => {
    const on = el.classList.toggle('flipped');
    el.setAttribute('aria-pressed', on);
    el.querySelector('.back').setAttribute('aria-hidden', !on);
  };
  document.addEventListener('click', e => { const p = e.target.closest('.print'); if (p) flip(p); });
  document.addEventListener('keydown', e => {
    const p = e.target.closest && e.target.closest('.print');
    if (p && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); flip(p); }
  });

  // Hero: a different frame each visit, never the same one twice in a row.
  window.pickHero = () => {
    const pool = window.HERO_POOL;
    let last = null; try { last = localStorage.getItem('mause-hero'); } catch (e) {}
    const choices = pool.filter(id => id !== last);
    const id = choices[Math.floor(Math.random() * choices.length)];
    try { localStorage.setItem('mause-hero', id); } catch (e) {}
    return byId(id);
  };

  window.pickFront = (heroId, n = 3) => {
    const city = p => p.place.split(',').pop().trim();
    const pool = window.FRONT_POOL.filter(id => id !== heroId).map(byId).filter(Boolean);
    for (let i = pool.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [pool[i], pool[j]] = [pool[j], pool[i]]; }
    const out = [], seen = new Set();
    for (const p of pool) { if (!seen.has(city(p))) { out.push(p.id); seen.add(city(p)); } if (out.length === n) break; }
    return out;
  };

  // Light protection: no right-click menu or dragging on photos (text and links still work normally).
  document.addEventListener('contextmenu', e => { if (e.target.closest('img')) e.preventDefault(); });
  document.addEventListener('dragstart', e => { if (e.target.closest('img')) e.preventDefault(); });

  // Sign-up: posts to Buttondown in a new tab, which sends the confirmation email.
  document.querySelectorAll('.signup form').forEach(f => f.addEventListener('submit', e => {
    const msg = f.parentElement.querySelector('.msg');
    const v = f.querySelector('input[type=email]').value.trim();
    if (!/.+@.+\..+/.test(v)) { e.preventDefault(); msg.textContent = 'That doesn’t look like an email address.'; return; }
    msg.textContent = 'Almost there. Check your inbox to confirm.';
  }));
}
