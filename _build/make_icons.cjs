// Генерує lib/icons.js — компактну заміну lib/lucide.min.js (356 КБ) лише з іконками, які використовує сайт.
// API той самий: lucide.createIcons() замінює <i data-lucide="name"> на <svg class="lucide lucide-name …">.
// Запуск з кореня репозиторію: node _build/make_icons.cjs
// Потрібен оригінальний lucide (UMD) — шлях задається першим аргументом, за замовчуванням _build/lucide.min.js.
const fs = require('fs');
const path = require('path');
const ROOT = path.resolve(__dirname, '..');
const LIB = path.resolve(process.argv[2] || path.join(__dirname, 'lucide.min.js'));
const L = require(LIB);
const kebab = s => s.replace(/([a-z0-9])([A-Z])/g, '$1-$2').replace(/([A-Z])([A-Z][a-z])/g, '$1-$2').replace(/([a-zA-Z])([0-9])/g, '$1-$2').toLowerCase();
const all = {};
for (const [k, v] of Object.entries(L.icons)) all[kebab(k)] = v;

// Імена іконок шукаємо в усіх рядкових літералах коду, що рендерить іконки (зайві збіги лише трохи збільшують файл).
const SOURCES = ['app.js', 'data.js', 'guide-meta.js', 'blog-meta.js', 'local/widget.js', 'index.html'];
const src = SOURCES.map(f => fs.readFileSync(path.join(ROOT, f), 'utf8')).join('\n');
const used = new Set();
for (const m of src.matchAll(/['"`]([a-z][a-z0-9-]+)['"`]|data-lucide="([a-z0-9-]+)"/g)) {
  const n = m[1] || m[2];
  if (all[n]) used.add(n);
}
const icons = {};
for (const n of [...used].sort()) icons[n] = all[n][2];   // [tag, attrs, children] → беремо лише дочірні елементи

const out = `/* Іконки Lucide (ISC License, https://lucide.dev) — лише ті, що використовує сайт. Згенеровано _build/make_icons.cjs. */
(function () {
  var NS = 'http://www.w3.org/2000/svg';
  var ICONS = ${JSON.stringify(icons)};
  var BASE = { xmlns: NS, width: 24, height: 24, viewBox: '0 0 24 24', fill: 'none', stroke: 'currentColor', 'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' };
  function node(tag, attrs, kids) {
    var el = document.createElementNS(NS, tag);
    for (var k in attrs) el.setAttribute(k, attrs[k]);
    (kids || []).forEach(function (c) { el.appendChild(node(c[0], c[1], c[2])); });
    return el;
  }
  function createIcons() {
    var list = document.querySelectorAll('[data-lucide]');
    for (var i = 0; i < list.length; i++) {
      var el = list[i], name = el.getAttribute('data-lucide'), kids = ICONS[name];
      if (!kids || el.tagName.toLowerCase() === 'svg') continue;
      var svg = node('svg', BASE, kids);
      for (var j = 0; j < el.attributes.length; j++) { var a = el.attributes[j]; if (a.name !== 'class') svg.setAttribute(a.name, a.value); }
      svg.setAttribute('class', ['lucide', 'lucide-' + name, el.getAttribute('class') || ''].join(' ').trim());
      el.parentNode.replaceChild(svg, el);
    }
  }
  window.lucide = { createIcons: createIcons, icons: ICONS };
})();
`;
fs.writeFileSync(path.join(ROOT, 'lib', 'icons.js'), out);
console.log('icons:', used.size, '| lib/icons.js', out.length, 'bytes');
