import json, sys
from pathlib import Path
ICI = Path(__file__).resolve().parent
src = Path(sys.argv[1]) if len(sys.argv) > 1 else ICI.parent / "sorties" / "tableau_de_bord_donnees.json"
out = Path(sys.argv[2]) if len(sys.argv) > 2 else ICI.parent / "sorties" / "tableau_de_bord_fraude.html"
D = json.loads(src.read_text(encoding="utf-8"))
data_js = json.dumps(D, ensure_ascii=False)

HTML = r"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tableau de bord – Fraude bancaire</title>
<script>__CHARTJS__</script>
<style>
:root{--bg:#f6f7f9;--card:#ffffff;--ink:#1d2330;--ink2:#5b6474;--line:#e3e6eb;--blue:#2a78d6;--orange:#eb6834;--grey:#9aa3af}
@media (prefers-color-scheme: dark){:root{--bg:#14171c;--card:#1d2128;--ink:#e8ebf0;--ink2:#a3abb8;--line:#2e343d;--blue:#5b9cf0;--orange:#f08a5d;--grey:#6b7480}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;font-size:14px}
header{padding:20px max(16px,4vw) 8px}h1{font-size:22px;margin:0 0 4px}header p{margin:0;color:var(--ink2)}
nav{display:flex;gap:6px;flex-wrap:wrap;padding:12px max(16px,4vw)}nav button{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:7px 14px;border-radius:999px;cursor:pointer;font-size:13px}
nav button[aria-selected=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
main{padding:0 max(16px,4vw) 32px}.kpis{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin-bottom:14px}
.kpi{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}.kpi b{display:block;font-size:22px;font-variant-numeric:tabular-nums}.kpi span{color:var(--ink2);font-size:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:14px}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 16px;min-width:0}.card h2{font-size:14px;margin:0 0 2px}.card p.sub{margin:0 0 10px;color:var(--ink2);font-size:12px}
.chart{position:relative;height:280px}.tall{height:360px}section[hidden]{display:none}
table{border-collapse:collapse;width:100%;font-size:12.5px}th,td{text-align:left;padding:6px 8px;border-bottom:1px solid var(--line)}th{color:var(--ink2);font-weight:600}td.n{text-align:right;font-variant-numeric:tabular-nums}
.tw{overflow-x:auto}.note{color:var(--ink2);font-size:12px;margin-top:10px}.leg{display:inline-block;width:10px;height:10px;border-radius:2px;margin:0 4px 0 10px;vertical-align:middle}
</style></head><body>
<header><h1>Fraude bancaire · tableau de bord de l'analyse exploratoire</h1>
<p>Projet 5 · phase 3 · données 2010–2019. Toute mesure de fraude porte sur les transactions étiquetées. <span class="leg" style="background:var(--orange)"></span>fraude <span class="leg" style="background:var(--blue)"></span>volume</p></header>
<nav role="tablist" id="tabs"></nav>
<main>
<div class="kpis" id="kpis"></div>
<section id="t-vue"><div class="grid">
 <div class="card"><h2>Transactions par mois</h2><p class="sub">Volume total, en milliers</p><div class="chart"><canvas id="c-vol"></canvas></div></div>
 <div class="card"><h2>Taux de fraude par mois</h2><p class="sub">La fraude arrive par vagues, avec des mois sans fraude étiquetée</p><div class="chart"><canvas id="c-taux"></canvas></div></div>
</div></section>
<section id="t-ou" hidden><div class="grid">
 <div class="card"><h2>Taux de fraude selon le lieu</h2><p class="sub">Étranger : 37 fois la moyenne (Italie : 65 % de fraude)</p><div class="chart"><canvas id="c-lieu"></canvas></div></div>
 <div class="card"><h2>Part des fraudes selon le lieu</h2><p class="sub">Deux tiers des fraudes se font en ligne</p><div class="chart"><canvas id="c-lieu2"></canvas></div></div>
</div></section>
<section id="t-quand" hidden><div class="grid">
 <div class="card"><h2>Taux de fraude selon l'heure</h2><p class="sub">Pic en fin de matinée ; la nuit est sous la moyenne (ligne grise)</p><div class="chart"><canvas id="c-heure"></canvas></div></div>
 <div class="card"><h2>Volume selon l'heure</h2><p class="sub">Part des transactions par heure (%)</p><div class="chart"><canvas id="c-heure2"></canvas></div></div>
</div></section>
<section id="t-quoi" hidden><div class="grid">
 <div class="card"><h2>Catégories de commerçants les plus risquées</h2><p class="sub">Lift = taux de fraude ÷ taux moyen (au moins 5 000 transactions)</p><div class="chart tall"><canvas id="c-cat"></canvas></div></div>
 <div class="card"><h2>Taux de fraude par tranche de montant</h2><p class="sub">Au-delà de 146 $, la fraude est 5 à 8 fois plus fréquente</p><div class="chart tall"><canvas id="c-mt"></canvas></div></div>
</div></section>
<section id="t-qui" hidden><div class="grid">
 <div class="card"><h2>Segments de clients</h2><p class="sub">k-moyennes sur âge, revenu, endettement, score de crédit, cartes</p><div class="chart"><canvas id="c-seg"></canvas></div></div>
 <div class="card"><h2>Profil des segments</h2><p class="sub">Le profil du client pèse peu sur la fraude</p><div class="tw"><table id="tb-seg"></table></div></div>
</div></section>
<section id="t-ind" hidden><div class="grid">
 <div class="card"><h2>Score v1 contre score v2 (test 2017–2019)</h2><p class="sub">Part des fraudes captées selon la part de transactions alertées</p><div class="chart"><canvas id="c-score"></canvas></div></div>
 <div class="card"><h2>Indicateurs de transactions inhabituelles</h2><p class="sub">Précision = taux de fraude parmi les alertes ; rappel = part des fraudes captées</p><div class="tw"><table id="tb-ind"></table></div></div>
</div></section>
<p class="note">Source : table consolidée de la phase 2 (13 305 915 transactions, 8 914 963 étiquetées, 13 332 fraudes). Calculs : notebook Projet5_Phase3_analyse_exploratoire.ipynb.</p>
</main>
<script>
const D = __DATA__;
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const C = {blue: css('--blue'), orange: css('--orange'), grey: css('--grey'), ink2: css('--ink2'), line: css('--line')};
Chart.defaults.color = C.ink2; Chart.defaults.borderColor = C.line; Chart.defaults.font.family = 'system-ui, sans-serif';
Chart.defaults.plugins.legend.display = false; Chart.defaults.maintainAspectRatio = false;
const fr = (x, d=0) => Number(x).toLocaleString('fr-CA', {minimumFractionDigits: d, maximumFractionDigits: d});
const pct = (x, d=2) => fr(x, d) + ' %';
const k = D.kpi;
[['Transactions', fr(k.transactions)], ['Étiquetées', fr(k.etiquetees)], ['Fraudes', fr(k.fraudes)],
 ['Taux de fraude', pct(k.taux_fraude_pct, 3)], ['Clients actifs', fr(k.clients)], ['Cartes utilisées', fr(k.cartes)]]
 .forEach(([l, v]) => { const d = document.createElement('div'); d.className = 'kpi'; const b = document.createElement('b'); b.textContent = v;
   const s = document.createElement('span'); s.textContent = l; d.append(b, s); document.getElementById('kpis').append(d); });
const TABS = [['vue', "Vue d'ensemble"], ['ou', 'Où'], ['quand', 'Quand'], ['quoi', 'Quoi'], ['qui', 'Qui'], ['ind', 'Indicateurs']];
const nav = document.getElementById('tabs');
TABS.forEach(([id, l], i) => { const b = document.createElement('button'); b.textContent = l; b.setAttribute('role', 'tab');
  b.setAttribute('aria-selected', i === 0); b.onclick = () => { TABS.forEach(([j]) => document.getElementById('t-' + j).hidden = j !== id);
  [...nav.children].forEach(x => x.setAttribute('aria-selected', x === b)); }; nav.append(b); });
const bar = (id, labels, values, color, opts = {}) => new Chart(document.getElementById(id), {type: 'bar',
  data: {labels, datasets: [{data: values, backgroundColor: color, borderRadius: 3, maxBarThickness: 38}]},
  options: Object.assign({indexAxis: opts.h ? 'y' : 'x', plugins: {tooltip: {callbacks: {label: c => opts.fmt ? opts.fmt(c.raw, c.dataIndex) : String(c.raw)}}},
   scales: {x: {grid: {display: !!opts.h}}, y: {grid: {display: !opts.h}}}}, opts.extra || {})});
const m = D.mensuel;
new Chart(document.getElementById('c-vol'), {type: 'line', data: {labels: m.map(r => r.mois), datasets: [{data: m.map(r => r.transactions / 1000),
  borderColor: C.blue, borderWidth: 2, pointRadius: 0, pointHitRadius: 6}]}, options: {interaction: {mode: 'index', intersect: false},
  plugins: {tooltip: {callbacks: {label: c => fr(c.raw * 1000) + ' transactions'}}}, scales: {x: {ticks: {maxTicksLimit: 10}, grid: {display: false}}}}});
new Chart(document.getElementById('c-taux'), {type: 'line', data: {labels: m.map(r => r.mois), datasets: [{data: m.map(r => r.taux_fraude_pct),
  borderColor: C.orange, borderWidth: 2, pointRadius: 0, pointHitRadius: 6, fill: true, backgroundColor: C.orange + '22'}]},
  options: {interaction: {mode: 'index', intersect: false}, plugins: {tooltip: {callbacks: {label: c => pct(c.raw, 3)}}},
  scales: {x: {ticks: {maxTicksLimit: 10}, grid: {display: false}}, y: {ticks: {callback: v => v + ' %'}}}}});
const L = D.lieu;
bar('c-lieu', L.map(r => r.lieu), L.map(r => r.taux_fraude_pct), L.map(r => r.lieu.startsWith('États') ? C.blue : C.orange),
  {fmt: (v, i) => pct(v, 3) + ' · ' + fr(L[i].transactions) + ' transactions'});
bar('c-lieu2', L.map(r => r.lieu), L.map(r => r.part_fraudes_pct), C.orange, {fmt: v => pct(v, 1) + ' des fraudes'});
const H = D.heure, base = k.taux_fraude_pct;
const refLine = {id: 'ref', afterDraw(ch) { const y = ch.scales.y.getPixelForValue(base), a = ch.chartArea, g = ch.ctx; g.save();
  g.strokeStyle = C.grey; g.setLineDash([4, 4]); g.beginPath(); g.moveTo(a.left, y); g.lineTo(a.right, y); g.stroke(); g.restore(); }};
new Chart(document.getElementById('c-heure'), {type: 'bar', data: {labels: H.map(r => r.heure + ' h'), datasets: [{data: H.map(r => r.taux_fraude_pct),
  backgroundColor: H.map(r => r.taux_fraude_pct > base * 1.5 ? C.orange : C.blue), borderRadius: 3}]}, plugins: [refLine],
  options: {plugins: {tooltip: {callbacks: {label: c => pct(c.raw, 3) + ' de fraude'}}}, scales: {x: {grid: {display: false}}}}});
bar('c-heure2', H.map(r => r.heure + ' h'), H.map(r => r.volume_pct), C.blue, {fmt: v => pct(v, 1) + ' des transactions'});
const CT = D.categories.slice();
bar('c-cat', CT.map(r => r.categorie), CT.map(r => r.lift), C.orange, {h: true, fmt: (v, i) => 'lift ' + fr(v, 1) + ' · ' + pct(CT[i].taux_fraude_pct, 2)});
const MT = D.montant;
bar('c-mt', MT.map(r => r.tranche), MT.map(r => r.taux_fraude_pct), MT.map(r => r.taux_fraude_pct > base ? C.orange : C.blue),
  {fmt: (v, i) => pct(v, 3) + ' · ' + fr(MT[i].transactions) + ' transactions'});
const S = D.segments;
bar('c-seg', S.map(r => 'S' + r.segment), S.map(r => r.taux_fraude_pct), C.orange, {fmt: (v, i) => S[i].profil + ' · ' + pct(v, 3) + ' de fraude'});
const tseg = document.getElementById('tb-seg');
const row = (tb, cells, head) => { const tr = document.createElement('tr'); cells.forEach(([v, num]) => { const c = document.createElement(head ? 'th' : 'td');
  c.textContent = v; if (num) c.className = 'n'; tr.append(c); }); tb.append(tr); };
row(tseg, [['Segment'], ['Profil'], ['Clients', 1], ['Âge', 1], ['Revenu', 1], ['Fraude', 1]], true);
S.forEach(r => row(tseg, [['S' + r.segment], [r.profil], [fr(r.clients), 1], [fr(r.age), 1], [fr(r.revenu) + ' $', 1], [pct(r.taux_fraude_pct, 3), 1]]));
const SC = D.scores, budgets = [...new Set(SC.map(r => r['budget_alertes_%']))];
new Chart(document.getElementById('c-score'), {type: 'line', data: {labels: budgets.map(b => fr(b, 1) + ' %'), datasets: [
  {label: 'Score v1 (phase 2)', data: SC.filter(r => r.score.includes('v1')).map(r => r['rappel_%']), borderColor: C.grey, backgroundColor: C.grey, borderWidth: 2},
  {label: 'Score v2 (phase 3)', data: SC.filter(r => r.score.includes('v2')).map(r => r['rappel_%']), borderColor: C.orange, backgroundColor: C.orange, borderWidth: 2}]},
  options: {plugins: {legend: {display: true, position: 'bottom'}, tooltip: {callbacks: {label: c => c.dataset.label + ' : ' + pct(c.raw, 1) + ' des fraudes'}}},
  scales: {x: {title: {display: true, text: 'transactions alertées'}, grid: {display: false}}, y: {ticks: {callback: v => v + ' %'}}}}});
const tind = document.getElementById('tb-ind');
row(tind, [['Indicateur'], ['Alertes', 1], ['Précision', 1], ['Lift', 1], ['Rappel', 1]], true);
D.indicateurs.forEach(r => row(tind, [[r.indicateur], [fr(r.alertes), 1], [pct(r['precision_%'], 2), 1], [fr(r.lift, 1), 1], [pct(r['rappel_%'], 1), 1]]));
</script></body></html>"""
chartjs = Path(sys.argv[3] if len(sys.argv) > 3 else ICI / "chart.umd.js").read_text(encoding="utf-8")  # Chart.js 4.4.1 (MIT), intégré pour fonctionner hors ligne
out.write_text(HTML.replace("__DATA__", data_js).replace("__CHARTJS__", chartjs.replace("</script>", "<\\/script>")), encoding="utf-8")
print("ok", out, len(HTML) + len(data_js))
