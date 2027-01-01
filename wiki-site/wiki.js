/* Search and filters for the static wiki. The data is in search-index.js, so it also works from a folder. */
(() => {
const $ = s => document.querySelector(s), W = window.WIKI;
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
const plain = s => String(s).normalize('NFKD').replace(/[\u0300-\u036f]/g, '').normalize('NFC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
// Korean words a reader is likely to type, longest first. The papers are in English.
const KO = { '자기조절학습': 'self regulated learning', '자기주도학습': 'self directed learning', '교사주체성': 'teacher agency', '학습자주체성': 'learner agency', '행위주체성': 'agency', '주체성': 'agency',
 '생성형ai': 'generative ai', '생성형인공지능': 'generative ai', '인공지능': 'ai', '챗봇': 'chatbot', '챗지피티': 'chatgpt', '챗gpt': 'chatgpt', '대화형': 'conversational', '음성인식': 'speech recognition', '기계번역': 'machine translation', '번역기': 'translation', '번역': 'translation',
 '메타버스': 'metaverse', '가상현실': 'virtual reality', '증강현실': 'augmented reality', '로봇': 'robot', '리터러시': 'literacy', '문해력': 'literacy', '세계영어': 'world englishes', '글로벌영어': 'global englishes', '링구아프랑카': 'lingua franca', '공용어': 'lingua franca',
 '트랜스랭귀징': 'translanguaging', '다언어': 'multilingual', '이중언어': 'bilingual', '정체성': 'identity', '원어민': 'native', '억양': 'accent', '발음': 'pronunciation', '태도': 'attitude', '동기': 'motivation', '불안': 'anxiety', '자기효능감': 'self efficacy', '효능감': 'efficacy',
 '예비교사': 'pre service', '교사교육': 'teacher education', '교사': 'teacher', '학습자': 'learner', '학생': 'student', '초등': 'primary', '대학': 'university', '교육과정': 'curriculum', '수업': 'classroom', '교실': 'classroom', '과제': 'task', '평가': 'assessment', '시험': 'test',
 '피드백': 'feedback', '쓰기': 'writing', '말하기': 'speaking', '읽기': 'reading', '듣기': 'listening', '어휘': 'vocabulary', '문법': 'grammar', '담화': 'discourse', '메타담화': 'metadiscourse', '대화분석': 'conversation analysis', '상호작용': 'interaction', '의사소통': 'communic',
 '어포던스': 'affordance', '활동이론': 'activity theory', '사회문화이론': 'sociocultural theory', '기술수용모델': 'technology acceptance model', '기술수용': 'technology acceptance', '자기결정이론': 'self determination theory', '구조방정식': 'structural equation', '메타분석': 'meta analysis', '문헌고찰': 'review', '체계적': 'systematic',
 '면담': 'interview', '인터뷰': 'interview', '설문': 'survey', '질적': 'qualitative', '양적': 'quantitative', '혼합연구': 'mixed methods', '사례연구': 'case study', '실험': 'experiment', '윤리': 'ethic', '편향': 'bias', '비판적': 'critical', '정책': 'policy', '영어': 'english', '한국': 'korea', '중국': 'chin', '일본': 'japan', '이론': 'theory' };
const KEYS = Object.keys(KO).sort((a, b) => b.length - a.length);
const words = q => {
  let t = plain(q);
  if (/[가-힣]/.test(t)) {
    // "교사 주체성" and "교사주체성" are the same term.
    KEYS.forEach(k => { t = t.replace(new RegExp([...k].join('\\s*'), 'g'), ` ${KO[k]} `); });
    t = t.replace(/(^|\s)(의|을|를|이|가|은|는|와|과|에|에서|연구|논문)(?=\s|$)/g, ' ');
  }
  return [...new Set(t.split(/\s+/).filter(Boolean))].map(w => w.length > 4 && /[^s]s$/.test(w) ? w.slice(0, -1) : w);
};

const P = W && W.papers.map(r => ({ id: r[0], title: r[1], by: r[3], year: r[4], venue: r[5], text: r[7], t: r[8], m: r[9], c: r[10], own: r[11],
  f: [[9, ' ' + plain(r[1])], [8, ' ' + plain(r[2] + ' ' + (r[4] || ''))], [6, ' ' + plain(r[6].join(' '))], [4, ' ' + plain(r[8].map(i => W.zones.theories[i][1]).concat(r[9].map(i => W.zones.methods[i][1]), r[10].map(i => W.zones.concepts[i][1])).join(' '))], [3, ' ' + plain(r[5])], [2, ' ' + plain(r[7])]] }));
const T = W && Object.entries(W.zones).flatMap(([z, l]) => l.map(r => ({ zone: z, id: r[0], title: r[1], n: r[2], f: [[9, ' ' + plain(r[1] + ' ' + r[3])], [2, ' ' + plain(r[4])]] })));
// Every word must appear somewhere; where it appears decides the order.
const rank = (x, ws, whole) => {
  let sum = 0;
  for (const w of ws) {
    let best = 0;
    for (const [v, s] of x.f) { const at = s.indexOf(w); if (at >= 0) best = Math.max(best, s.includes(' ' + w) ? v : v * .3); }
    // Short words such as "ai" must start a word, or "ai" would match "maintain".
    if (!best || (w.length < 4 && best < 2)) return 0;
    sum += best;
  }
  return sum + (ws.length > 1 && x.f[0][1].includes(whole) ? 12 : 0) + (x.f[0][1].trim() === whole ? 20 : 0);
};
const search = (list, q) => { const ws = words(q), whole = ws.join(' '); return ws.length ? list.map(x => [rank(x, ws, whole), x]).filter(r => r[0]).sort((a, b) => b[0] - a[0] || (b[1].year || b[1].n) - (a[1].year || a[1].n)).map(r => r[1]) : []; };
const lit = (s, ws) => { s = esc(s); const r = ws.filter(w => w.length > 1).map(w => w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')); return r.length ? s.replace(new RegExp(`(?<![\\p{L}&])(${r.join('|')})`, 'giu'), '<mark>$1</mark>') : s; };
const row = (p, ws = []) => `<li><a href="wiki/${esc(p.id)}.html">${lit(p.title, ws)}</a>${p.own ? '<i class="own">Own work</i>' : ''}<p class="by">${lit(p.by, ws)} (${p.year || 'n.d.'})${p.venue ? `. <em>${esc(p.venue)}</em>` : ''}</p><p>${lit(p.text, ws)}</p></li>`;
const address = (form) => { const u = new URLSearchParams([...new FormData(form)].filter(([, v]) => v)); try { history.replaceState(null, '', u.size ? '?' + u : location.pathname); } catch { /* opened from a folder */ } };
const ask = new URLSearchParams(location.search);

/* ---------- search page ---------- */
const box = $('#q');
if (box && W) {
  const found = $('#found'), front = $('#front'); let show = 20, timer;
  const draw = () => {
    const q = box.value.trim(), ws = words(q), on = !!q;
    front.hidden = on; found.hidden = !on; if (!on) return;
    const t = search(T, q), p = search(P, q);
    found.innerHTML = (t.length ? `<h2>${t.length} ${t.length > 1 ? 'topics' : 'topic'}</h2><div class="chips">${t.slice(0, 12).map(x => `<a href="wiki/${x.zone}/${x.id}.html">${lit(x.title, ws)}<span>${W.labels[x.zone]}</span></a>`).join('')}</div>` : '')
      + (p.length ? `<h2>${p.length.toLocaleString('en')} ${p.length > 1 ? 'papers' : 'paper'}</h2><ol class="list">${p.slice(0, show).map(x => row(x, ws)).join('')}</ol>${p.length > show ? '<button class="btn" id="next">Show more papers</button>' : ''}` : '')
      + (t.length + p.length ? '' : `<h2>Nothing found for “${esc(q)}”</h2><p>Try fewer words, an author’s surname, or the English term.</p>`);
    const next = $('#next'); if (next) next.onclick = () => { show += 40; draw(); };
  };
  box.value = ask.get('q') || ''; draw();
  box.oninput = () => { clearTimeout(timer); show = 20; timer = setTimeout(() => { draw(); address(box.form); }, 90); };
  box.form.onsubmit = ev => { ev.preventDefault(); draw(); };
}

/* ---------- list of all papers ---------- */
const form = $('#browse');
if (form && W) {
  let show = 50; const at = z => Object.fromEntries(W.zones[z].map((r, i) => [r[0], i])), ix = { theories: at('theories'), methods: at('methods'), concepts: at('concepts') };
  for (const [k, v] of ask) { const f = form.elements[k]; if (f) f.type === 'checkbox' ? f.checked = true : f.value = v; }
  const draw = () => {
    const v = Object.fromEntries(new FormData(form)), ws = words(v.q || '');
    let l = ws.length ? search(P, v.q) : [...P];
    const has = (key, list) => !v[key] || list.includes(ix[key][v[key]]);
    l = l.filter(p => (!v.from || p.year >= +v.from) && (!v.to || (p.year && p.year <= +v.to)) && has('theories', p.t) && has('methods', p.m) && has('concepts', p.c) && (!v.own || p.own));
    const o = { old: (a, b) => (a.year || 9999) - (b.year || 9999), author: (a, b) => a.by.localeCompare(b.by), title: (a, b) => a.title.localeCompare(b.title) }[v.sort] || (ws.length ? null : (a, b) => b.year - a.year || a.by.localeCompare(b.by));
    if (o) l.sort(o);
    $('#count').textContent = `${l.length.toLocaleString('en')} of ${P.length.toLocaleString('en')} papers`;
    $('#papers').innerHTML = l.slice(0, show).map(p => row(p, ws)).join(''); $('#more').hidden = l.length <= show; address(form);
  };
  form.oninput = () => { show = 50; draw(); }; form.onreset = () => setTimeout(() => { show = 50; draw(); }); form.onsubmit = ev => ev.preventDefault();
  $('#more').onclick = () => { show += 100; draw(); }; draw();
}

/* ---------- every page ---------- */
document.documentElement.classList.add('js');
const menu = $('.menu'); if (menu) menu.onclick = () => menu.setAttribute('aria-expanded', menu.parentNode.classList.toggle('open'));
addEventListener('keydown', ev => { if (ev.key === '/' && !/INPUT|SELECT|TEXTAREA/.test(ev.target.tagName)) { const i = box || $('.quick input') || $('#browse [name=q]'); if (i) { ev.preventDefault(); i.focus(); } } });
const list = $('[data-filter]');
if (list && list.children.length > 12) {
  const l = document.createElement('label'), rows = [...list.children].map(r => [r, ' ' + plain(r.textContent)]);
  l.className = 'filter'; l.innerHTML = '<span>Filter this list</span><input type="search">'; list.before(l);
  l.lastChild.oninput = ev => { const ws = words(ev.target.value); rows.forEach(([r, t]) => { r.hidden = !ws.every(w => t.includes(' ' + w)); }); };
}
})();
