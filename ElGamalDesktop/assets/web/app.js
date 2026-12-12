const $ = i => document.getElementById(i), $$ = s => document.querySelectorAll(s);
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const short = v => v.length <= 40 ? v : `${v.slice(0,14)}...${v.slice(-8)} (${v.length} digit)`;
let activeKeys = null, last = null;

async function api(name, ...args) {
  const r = await window.pywebview.api.call(name, args);
  if (r.error) throw new Error(r.error);
  return r;
}
const fail = (el, e) => el.innerHTML = `<div class="err">${esc(e.message)}</div>`;
const tex = () => $$('[data-tex]').forEach(e => katex.render(e.dataset.tex, e, {displayMode: true, throwOnError: false}));
const table = (head, rows) => `<div class="scroll"><table><tr>${head.map(h => `<th>${esc(h)}</th>`).join('')}</tr>${rows.map(r => `<tr>${r.map(c => `<td>${esc(c)}</td>`).join('')}</tr>`).join('')}</table></div>`;
const checks = l => `<ul class="checks">${l.map(([v, m]) => `<li class="chk-${v}">${esc(m)}</li>`).join('')}</ul>`;
const result = (label, v, kind) => `<div class="result result-${kind}"><span>${label}</span><code>${esc(v)}</code></div>`;
const details = lines => `<details><summary>Lihat perhitungan tiap blok</summary><pre>${esc(lines.join('\n\n'))}</pre></details>`;
const save = (label, name, text) => { const b = document.createElement('button'); b.textContent = label;
  b.onclick = async () => { try { const r = await api('save', name, text); if (r.saved) b.textContent = 'Tersimpan: ' + label; } catch (e) { alert(e.message); } }; return b; };

function show(page) {
  $$('section').forEach(s => s.hidden = s.id !== page);
  $$('nav button').forEach(b => b.classList.toggle('on', b.dataset.page === page));
  document.querySelector('main').scrollTop = 0;
}
function tab(id) {
  $$('.tab').forEach(t => t.hidden = t.id !== id);
  $$('[data-tab]').forEach(b => b.classList.toggle('on', b.dataset.tab === id));
}
$$('[data-page]').forEach(b => b.onclick = () => show(b.dataset.page));
$$('[data-tab]').forEach(b => b.onclick = () => tab(b.dataset.tab));
show('about'); tab('t1'); tex();

/* Pembangkitan kunci */
const BITS = [16, 32, 64, 128, 256];
$('bits').oninput = () => $('bitv').textContent = BITS[$('bits').value];
$('kg_mode').onchange = () => ['auto','manual','json'].forEach(m => $('m_' + m).hidden = $('kg_mode').value !== m);

function setKeys(k) {
  activeKeys = k;
  $('status').textContent = `Kunci aktif: p berukuran ${k.bits} bit`;
  $('status').className = 'on';
  const card = (t, kind, fields, note) => `<div class="key-card key-${kind}"><h4>${t}</h4><dl>${fields.map(f => `<dt>${f}</dt><dd>${k[f]}</dd>`).join('')}</dl><p>${note}</p></div>`;
  $('kg_out').innerHTML = `<h2>Kunci aktif</h2>${checks(k.checks)}<div class="key-grid">${card('Kunci publik','public',['y','g','p'],'Boleh dibagikan ke pengirim.')}${card('Kunci privat','secret',['x','p'],'Simpan sendiri.')}</div>
    <pre>y = g^x mod p\n  = ${short(k.g)}^${short(k.x)} mod ${short(k.p)}\n  = ${short(k.y)}</pre><div class="actions"></div>`;
  const a = $('kg_out').querySelector('.actions');
  a.append(save('Simpan publik', 'elgamal_public.json', k.json.public), save('Simpan privat', 'elgamal_private.json', k.json.private), save('Simpan keduanya', 'elgamal_keys.json', k.json.all));
  const next = document.createElement('button'); next.className = 'main'; next.textContent = 'Lanjut ke Enkripsi';
  next.onclick = () => show('enc'); a.append(next);
  for (const id of ['pub', 'priv']) { $(id + '_src').value = 'stored'; source(id); }
}
async function run(button, out, job) {
  button.disabled = true; const t = button.textContent; button.textContent = 'Menghitung...';
  try { await job(); } catch (e) { fail($(out), e); }
  button.disabled = false; button.textContent = t;
}
$('gen').onclick = () => run($('gen'), 'kg_out', async () => setKeys(await api('generate', BITS[$('bits').value])));
$('make').onclick = () => run($('make'), 'kg_out', async () => setKeys(await api('make', $('p').value, $('g').value, $('x').value)));
async function validate() {
  try { const r = await api('check', $('p').value, $('g').value, $('x').value);
    $('checks').innerHTML = checks(r.checks); $('make').disabled = r.checks.some(c => c[0] === 'error');
  } catch (e) { fail($('checks'), e); $('make').disabled = true; }
}
['p','g','x'].forEach(i => $(i).onchange = validate);
$('kg_file').onchange = async e => {
  const f = e.target.files[0]; if (!f) return;
  try { const d = await api('parse_keys', await f.text());
    if (!d.p || !d.g || !d.x) throw new Error('Berkas harus memuat p, g, dan x (gunakan berkas keduanya).');
    setKeys(await api('make', d.p, d.g, d.x));
  } catch (err) { fail($('kg_out'), err); }
  e.target.value = '';
};

/* Pemilih sumber kunci */
const FIELDS = {pub: ['y','g','p'], priv: ['x','p']};
function source(id) {
  let src = $(id + '_src').value;
  if (src === 'stored' && !activeKeys) { alert('Belum ada kunci aktif.'); src = $(id + '_src').value = 'manual'; }
  FIELDS[id].forEach(f => { const i = $(`${id}_${f}`); i.readOnly = src === 'stored'; if (src === 'stored') i.value = activeKeys[f]; });
  if (src === 'json') $(id + '_file').click();
}
for (const id in FIELDS) {
  $(id + '_src').onchange = () => source(id);
  $(id + '_file').onchange = async e => {
    const f = e.target.files[0]; if (!f) return;
    try { const d = await api('parse_keys', await f.text());
      const miss = FIELDS[id].filter(n => !d[n]); if (miss.length) throw new Error('Berkas tidak memuat: ' + miss.join(', '));
      FIELDS[id].forEach(n => $(`${id}_${n}`).value = d[n]);
    } catch (err) { alert(err.message); }
    e.target.value = '';
  };
}

/* Enkripsi */
$('kmode').onchange = () => $('kbox').hidden = $('kmode').value !== 'man';
$('enc_mode').onchange = () => $('msg').value = $('enc_mode').value === 'num' ? '2035' : 'Hi';
$('do_enc').onclick = () => run($('do_enc'), 'enc_out', async () => {
  const [y, g, p] = FIELDS.pub.map(f => $('pub_' + f).value), mode = $('enc_mode').value;
  const r = await api('encrypt', y, g, p, $('msg').value, mode, $('kmode').value === 'man' ? $('k').value : null);
  last = {cipher: r.cipher, mode}; $('fill').disabled = false;
  const text = mode === 'text';
  $('enc_out').innerHTML = `<h2>Hasil enkripsi</h2><div data-tex="a = g^{k} \\bmod p \\qquad b = y^{k} \\cdot m \\bmod p"></div>` +
    (text ? `<p>Ukuran blok: ${r.block} byte.</p>` : '') +
    table(['Blok', ...(text ? ['Isi'] : []), 'm','k','a','b'], r.rows.map(o => [o.index, ...(text ? [o.label] : []), o.m, o.k, o.a, o.b])) +
    result('Cipherteks (a, b) per blok', r.cipher, 'cipher') +
    details(r.rows.map(o => `Blok ${o.index}\na = g^k mod p   = ${short(g)}^${short(o.k)} mod ${short(p)} = ${short(o.a)}\nb = y^k·m mod p = ${short(y)}^${short(o.k)} · ${short(o.m)} mod ${short(p)} = ${short(o.b)}`)) +
    '<div class="actions"></div>';
  const next = document.createElement('button'); next.className = 'main'; next.textContent = 'Lanjut ke Dekripsi';
  next.onclick = () => { $('fill').click(); show('dec'); };
  $('enc_out').querySelector('.actions').append(save('Simpan cipherteks (.txt)', 'cipherteks_elgamal.txt', r.cipher), next);
  tex();
});

/* Dekripsi */
$('fill').onclick = () => { $('cipher').value = last.cipher; $('dec_mode').value = last.mode; };
$('do_dec').onclick = () => run($('do_dec'), 'dec_out', async () => {
  const [x, p] = FIELDS.priv.map(f => $('priv_' + f).value), text = $('dec_mode').value === 'text';
  const r = await api('decrypt', x, p, $('cipher').value, $('dec_mode').value);
  $('dec_out').innerHTML = `<h2>Hasil dekripsi</h2><div data-tex="m = b \\cdot (a^{x})^{-1} \\bmod p = b \\cdot a^{p-1-x} \\bmod p"></div>` +
    table(['Blok','a','b','a^(p-1-x) mod p','m', ...(text ? ['Isi'] : [])], r.rows.map(o => [o.index, o.a, o.b, o.inv, o.m, ...(text ? [o.label] : [])])) +
    (r.warning ? `<div class="warn">${esc(r.warning)}</div>` : result('Plainteks', r.plain, 'plain')) +
    details(r.rows.map(o => `Blok ${o.index}\na^(p-1-x) mod p = ${short(o.a)}^${short(r.exp)} mod ${short(p)} = ${short(o.inv)}\nm = b · a^(p-1-x) mod p = ${short(o.b)} · ${short(o.inv)} mod ${short(p)} = ${short(o.m)}`));
  tex();
});

/* Contoh kasus, dihitung oleh program */
window.addEventListener('pywebviewready', async () => {
  validate();
  const K = await api('make', '2357', '2', '1751');
  const E = (await api('encrypt', K.y, '2', '2357', '2035', 'num', '1520')).rows[0];
  const r = await api('decrypt', '1751', '2357', `(${E.a}, ${E.b})`, 'num');
  const t = s => `<div data-tex="${s}"></div>`;
  $('example').innerHTML = '<h3>(a) Pembangkitan kunci oleh Alice</h3>' + t(`y = 2^{1751} \\bmod 2357 = ${K.y}`) +
    '<h3>(b) Enkripsi oleh Bob</h3>' + t(`a = 2^{1520} \\bmod 2357 = ${E.a}`) + t(`b = ${K.y}^{1520} \\cdot 2035 \\bmod 2357 = ${E.b}`) +
    '<h3>(c) Dekripsi oleh Alice</h3>' + t(`a^{p-1-x} = ${E.a}^{${r.exp}} \\bmod 2357 = ${r.rows[0].inv}`) + t(`m = ${E.b} \\cdot ${r.rows[0].inv} \\bmod 2357 = ${r.plain}`) +
    result('Plainteks yang diterima Alice', `${r.plain}  →  cipherteks (${E.a}, ${E.b})`, 'plain');
  tex();
});
