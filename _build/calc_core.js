(function () {
  var f = document.getElementById('calc-form'), out = document.getElementById('calc-out');
  var D = JSON.parse(document.getElementById('calc-data').textContent);
  var H = {
    grn: function (x) { return (Math.round(x * 100) / 100).toLocaleString('uk-UA', { maximumFractionDigits: 2 }) + ' грн'; },
    // порожнє поле — 0, помилкове — NaN
    num: function (n) {
      var s = String(f.elements[n].value).replace(/\s/g, '').replace(',', '.');
      if (s === '') return 0;
      var v = Number(s);
      return isFinite(v) && v >= 0 ? v : NaN;
    },
    val: function (n) { return f.elements[n].value; },
    on: function (n) { return f.elements[n].checked; }
  };
  var esc = function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;'); };

  function show() {
    // data-if="поле:значення1|значення2" — показувати лише за цих значень
    [].forEach.call(f.querySelectorAll('[data-if]'), function (el) {
      var p = el.getAttribute('data-if').split(':'), c = f.elements[p[0]];
      var v = c.type === 'checkbox' ? (c.checked ? '1' : '0') : c.value;
      el.hidden = p[1].split('|').indexOf(v) < 0;
    });
  }

  function render(r) {
    if (r.empty) return '<p class="calc-empty">' + esc(r.empty) + '</p>';
    var html = (r.warn || []).map(function (w) { return '<p class="calc-warn">' + esc(w) + '</p>'; }).join('');
    html += '<div class="calc-total">' + r.total.map(function (t, i) {
      return '<div' + (i ? ' class="sec"' : '') + '><small>' + esc(t[0]) + '</small><b>' + esc(t[1]) + '</b></div>';
    }).join('') + '</div>';
    if (r.cards && r.cards.length) html += '<div class="calc-cards">' + r.cards.map(function (c) {
      return '<div class="calc-card" style="--c:' + c[3] + '"><small>' + esc(c[0]) + '</small><b>' + esc(c[1]) + '</b><span>' + esc(c[2] || '') + '</span></div>';
    }).join('') + '</div>';
    if (r.bar) {
      var sum = r.bar.parts.reduce(function (a, p) { return a + p[0]; }, 0), base = Math.max(r.bar.base || sum, sum);
      if (sum > 0) html += '<div class="calc-share"><div class="calc-leg"><span>' + esc(r.bar.left) + '</span><span>' + esc(r.bar.right || '') + '</span></div>' +
        '<div class="calc-bar" aria-hidden="true">' + r.bar.parts.map(function (p) { return '<i style="--c:' + p[1] + ';width:' + p[0] * 100 / base + '%"></i>'; }).join('') + '</div></div>';
    }
    if (r.notes && r.notes.length) html += '<ul class="calc-notes">' + r.notes.map(function (n) { return '<li>' + esc(n) + '</li>'; }).join('') + '</ul>';
    return html;
  }

  function run() {
    show();
    var bad = [].filter.call(f.querySelectorAll('input[inputmode]'), function (el) { return !el.closest('[hidden]') && isNaN(H.num(el.name)); });
    out.innerHTML = bad.length ? '<p class="calc-warn">Перевірте введені числа: потрібні лише додатні значення.</p>' : render(window.calcRun(H, D));
  }
  f.addEventListener('input', run);
  f.addEventListener('change', run);
  f.addEventListener('submit', function (e) { e.preventDefault(); });
  f.hidden = false;
  run();
})();
