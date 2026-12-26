function renderAchievements(){
  const eat_total = V.length;
  const visited_shops = V.map(n => S.find(s=>s.id===n)).filter(Boolean);

  const tp_count = visited_shops.filter(s=>s.c.includes('台北')).length;
  const tk_count = visited_shops.filter(s=>s.b.includes('豚骨')).length;
  const tc_count = visited_shops.filter(s=>s.b.includes('雞白湯')||s.b.includes('鳥白湯')).length;
  const star_count = visited_shops.filter(s=>(s.bg&&s.bg.includes('米其林'))||s.t.some(x=>x.includes('米其林'))).length;

  const TROPHIES = [
    {n:'🔰 初心入魂', d:'踏出成為職人的第一步 (打卡 1 碗)', cur: eat_total, max: 1},
    {n:'🏃 台北探路者', d:'攻略台北市拉麵名店 (打卡 3 家)', cur: tp_count, max: 3},
    {n:'🦴 豚骨狂熱', d:'品嚐濃郁乳化豚骨湯 (打卡 3 家豚骨)', cur: tk_count, max: 3},
    {n:'🐔 雞白湯信徒', d:'體驗金黃雞香膠原蛋白 (打卡 3 家雞白湯)', cur: tc_count, max: 3},
    {n:'🌟 摘星美食家', d:'品嚐米其林推薦拉麵 (打卡 1 家米其林)', cur: star_count, max: 1},
    {n:'👑 麵魂皇帝', d:'全台頂級探索者 (打卡 30 碗)', cur: eat_total, max: 30}
  ];

  const trTotal = document.getElementById('tr-total');
  if(trTotal) trTotal.textContent = eat_total;

  const trList = document.getElementById('tr-list');
  if(trList){
    trList.innerHTML = TROPHIES.map(t=>{
      const unl = t.cur >= t.max;
      const pct = Math.min(100, Math.floor((t.cur/t.max)*100));
      return `
      <div class="tr-c ${unl?'unl':''} rv">
        <div class="tr-i">${unl?t.n.split(' ')[0]:'🔒'}</div>
        <div class="tr-d">
          <div class="tr-n">${t.n.split(' ')[1]}</div>
          <div class="tr-desc">${t.d}</div>
          <div class="tr-prog"><div class="tr-prog-b" style="width:${pct}%"></div></div>
          <div class="tr-prog-t">${t.cur} / ${t.max}</div>
        </div>
      </div>
      `;
    }).join('');
    // re-observe new items for scroll reveal
    const obs=new IntersectionObserver(e=>{e.forEach(x=>{if(x.isIntersecting){x.target.classList.add('vis');obs.unobserve(x.target)}})},{threshold:.06,rootMargin:'0px 0px -40px 0px'});
    document.querySelectorAll('#tr-list .rv').forEach(el=>obs.observe(el));
  }
}

const el = id => document.getElementById(id);
const available = typeof S !== 'undefined' ? S.filter(s => s.status === 'candidate') : [];
const normal = text => text.normalize('NFKC').toLowerCase().replace(/臺/g, '台').trim();
const pageSize = 15;
const defaults = {c: 'all', b: 'all', f: 'all', s: 'rand'};
const filters = {...defaults};

function readVisits() {
  try {
    const entries = JSON.parse(localStorage.getItem('mh_visits_v2') || localStorage.getItem('mh_v') || '[]');
    if (!Array.isArray(entries)) throw new Error('invalid visits');
    const ids = entries.filter(value => typeof value === 'string').map(value => {
      const shop = S.find(s => s.id === value || s.n === value || s.previous_name === value);
      return shop ? (shop.duplicate_of || shop.id) : value;
    });
    return Array.from(new Set(ids));
  } catch {
    el('save-note').textContent = '無法讀取本機打卡資料。你仍可繼續查詢。';
    return [];
  }
}

const V = available.length ? readVisits() : [];
function checkIn(shop, button, card) {
  const index = V.indexOf(shop.id);
  if (index < 0) V.push(shop.id);
  else V.splice(index, 1);
  try {
    localStorage.setItem('mh_visits_v2', JSON.stringify(V));
    el('save-note').textContent = '';
  } catch {
    el('save-note').textContent = '無法儲存，打卡只在本頁有效。';
  }
  updateButton(shop, button, card);
  renderAchievements();
}

function updateButton(shop, button, card) {
  const visited = V.includes(shop.id);
  button.classList.toggle('vsd', visited);
  card.classList.toggle('vsd', visited);
  button.setAttribute('aria-pressed', visited);
  button.textContent = visited ? '已打卡' : '打卡';
  button.setAttribute('aria-label', button.textContent + ' ' + shop.n);
}

const cities = Array.from(el('cf').querySelectorAll('[data-c]'), b => b.dataset.c)
  .filter(c => !['all', 'more'].includes(c));

function matchesFeature(s, feature) {
  if (feature === 'all') return true;
  if (feature === '米其林') return [s.bg, ...s.t].some(t => t.includes('米其林'));
  if (feature === '免排隊') {
    const match = /^(\d+)分$/.exec(s.w);
    return s.w === '免排隊' || (match && Number(match[1]) <= 15);
  }
  if (feature === '深夜營業') return s.t.some(t => t.includes('深夜'));
  return [...s.b, ...s.t, s.s].some(text => text.includes(feature));
}

function areaNames(text) {
  const name = normal(text);
  return name.length >= 3 && /[縣市區鄉鎮]$/.test(name) ? [name, name.slice(0, -1)] : [name];
}

function stationNames(text) {
  return text.split('/').map(normal).filter(name => name && name !== '—')
    .map(name => name.endsWith('站') ? name : name + '站');
}

const locationNames = {};

function matchingShops() {
  const terms = new Set(normal(el('si').value).split(/\s+/).filter(Boolean));
  let pool = available;
  for (const [key, known] of Object.entries(locationNames)) {
    const requested = [...terms].filter(term => known.has(term));
    if (requested.length) {
      pool = pool.filter(shop => requested.every(term => shop[key].includes(term)));
      requested.forEach(term => terms.delete(term));
    }
  }
  const cap = el('budget').value === '' ? Infinity : el('budget').valueAsNumber;
  if (!el('budget').validity.valid) return [];
  const {c, b, f, s: order} = filters;
  const result = pool.filter(shop => {
    if (c === 'more' && cities.some(name => shop.c.startsWith(name))) return false;
    if (!['all', 'more'].includes(c) && !shop.c.startsWith(c)) return false;
    if (b !== 'all' && !shop.b.some(broth => broth.includes(b))) return false;
    if (shop.hi > cap || !matchesFeature(shop, f)) return false;
    return [...terms].every(term => shop.search.includes(term));
  });
  if (order === 'r') result.sort((a,b) => b.r - a.r);
  if (order === 'p') result.sort((a,b) => a.p - b.p);
  return result;
}

function node(tag, cls, text) {
  const element = document.createElement(tag);
  if (cls) element.className = cls;
  if (text) element.textContent = text;
  return element;
}

function link(title, url) {
  const a = node('a', '', title);
  a.href = url;
  a.target = '_blank';
  a.rel = 'noopener noreferrer';
  return a;
}

function shopCard(s, compact = false) {
  const card = node('article', compact ? 'g-sh' : 'sc');
  const heading = node('div','sc-h');
  const name = node('h3','sc-n',s.n);
  heading.append(name, node('span','sc-r', String(s.r)));
  if (!compact) {
    const visit = node('button','chk-btn');
    updateButton(s, visit, card);
    visit.addEventListener('click', () => checkIn(s, visit, card));
    heading.append(visit);
  }
  const address = s.c + s.d + s.a;
  const place = node('div','sc-loc');
  place.append(link(address, 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(s.n + ' ' + address)));
  if (s.m && s.m !== '—') place.append(' · 捷運 ' + s.m);
  const tags = node('div','sc-tags');
  for (const broth of s.b) tags.append(node('span','tag',broth));
  for (const tag of [s.bg, ...s.t].filter(Boolean).slice(0,2)) tags.append(node('span','tag tag-g',tag));
  const details = node('div','sc-det');
  for (const [title, value] of [['估價 NT$',s.lo+'–'+s.hi], ['等候參考',s.w || '未知']]) {
    const item = node('div');
    item.append(node('span','sc-dl',title), value);
    details.append(item);
  }
  card.append(heading, place, tags, details);
  if (s.s) card.append(node('p','sc-details',s.s.replace(/\|/g,' · ')));
  const source = node('div','sc-source');
  source.append(node('p','', '來源標籤 · ' + s.source));
  if (s.source_url && s.source_url.startsWith('https://')) {
    source.append(link(s.source_title + ' ↗', s.source_url), node('p','',s.source_checked + ' 查閱 · ' + s.source_scope));
  } else {
    source.append(node('p','', '缺逐店連結與查閱日，請另行確認。'));
  }
  if (compact) source.append(node('p','', '出發前請確認營業與菜單。'));
  card.append(source);
  return card;
}

let result = [];
function render(append = false) {
  const grid = el('grid');
  if (!append) {
    grid.replaceChildren();
    result = matchingShops();
    const sort = {rand:'隨機排列', r:'依參考評分', p:'依估計均價'}[filters.s];
    el('cnt').textContent = el('budget').validity.valid ? '找到 ' + result.length + ' 家 · ' + sort : '預算請輸入零或正整數';
    el('empty').hidden = result.length > 0;
  }
  const start = grid.childElementCount;
  const batch = result.slice(start, start + pageSize).map(s => shopCard(s));
  grid.append(...batch);
  el('loadMore').hidden = grid.childElementCount >= result.length;
  if (append && batch.length) batch[0].querySelector('button').focus();
}

function refreshFilters() {
  for (const key of Object.keys(filters)) {
    for (const button of el(key+'f').querySelectorAll('.fb')) {
      const selected = button.dataset[key] === filters[key];
      button.classList.toggle('act',selected);
      button.setAttribute('aria-pressed',selected);
    }
  }
  render();
}

function clearFilters(query = '') {
  Object.assign(filters, defaults);
  el('si').value = query;
  el('budget').value = '';
  refreshFilters();
}

function roll() {
  const pool = matchingShops().filter(s => !V.includes(s.id));
  const shop = pool[Math.floor(Math.random() * pool.length)];
  const modal = el('m-gacha');
  el('g-acc').hidden = !shop;
  el('rollAgain').hidden = !shop;
  if (!shop) {
    el('g-res').textContent = '這組條件沒有未打卡的店。可調整篩選再試。';
  } else {
    const level = shop.r >= 4.6 || shop.bg.includes('米其林') ? 'UR' : shop.r >= 4.4 ? 'SSR' : shop.r >= 4.1 ? 'SR' : 'R';
    el('g-res').replaceChildren(node('div', 'g-rarity r-'+level, '本次抽卡 · ' + level), shopCard(shop, true));
    el('g-acc').onclick = () => {
      modal.close();
      clearFilters(shop.n + ' ' + shop.a);
      el('cnt').focus();
    };
  }
  if (!modal.open) modal.showModal();
}

if (available.length) {
  for (const s of available) {
    s.cityNames = areaNames(s.c);
    s.districtNames = areaNames(s.d);
    s.stationNames = stationNames(s.m);
    s.search = normal([s.id, s.n, s.previous_name, s.c, s.d, s.a, s.m, s.s, ...s.b, ...s.t].join(' '));
  }
  for (const key of ['cityNames', 'districtNames', 'stationNames']) {
    locationNames[key] = new Set(available.flatMap(shop => shop[key]));
  }
  for (let i=available.length-1; i>0; i--) {
    const j = Math.floor(Math.random() * (i+1));
    [available[i], available[j]] = [available[j], available[i]];
  }
  el('statShops').textContent = available.length;
  el('statCities').textContent = new Set(available.map(s => s.c)).size;
  el('statBroths').textContent = new Set(available.flatMap(s => s.b)).size;
  el('coverage').textContent = S.length + ' 筆紀錄中有 ' + available.length + ' 家候選，已排除重複、待查與有停業報導的舊址。';
  for (const key of Object.keys(filters)) {
    el(key+'f').addEventListener('click', event => {
      if (!event.target.matches('.fb')) return;
      filters[key] = event.target.dataset[key];
      refreshFilters();
    });
  }
  for (const field of [el('si'),el('budget')]) {
    field.addEventListener('input', () => render());
    field.addEventListener('keydown', event => {
      if (!event.isComposing && event.key === 'Enter') el('cnt').focus();
    });
  }
  el('loadMore').addEventListener('click', () => render(true));
  el('clear').addEventListener('click', () => {clearFilters(); el('si').focus();});
  el('btnGacha').addEventListener('click', roll);
  el('rollAgain').addEventListener('click', roll);
  el('closeModal').addEventListener('click', () => el('m-gacha').close());
  refreshFilters();
  renderAchievements();
} else {
  el('cnt').textContent = '店家資料暫時無法載入，請重新整理或改用索引。';
  document.querySelectorAll('#finder button, #finder input, #btnGacha').forEach(b => b.disabled = true);
}
