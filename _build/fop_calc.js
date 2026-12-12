(function () {
  var D = JSON.parse(document.getElementById('fop-data').textContent);
  var f = document.getElementById('fop-form'), out = document.getElementById('fop-out');
  var grn = function (x) { return (Math.round(x * 100) / 100).toLocaleString('uk-UA', { maximumFractionDigits: 2 }) + ' грн'; };
  var num = function (el) { var v = parseFloat(String(el.value).replace(/\s/g, '').replace(',', '.')); return isFinite(v) && v >= 0 ? v : NaN; };
  function calc() {
    var y = D.years[f.elements.year.value], g = f.elements.group.value, months = parseInt(f.elements.months.value, 10);
    var income = num(f.elements.income), isG3 = g === '3';
    document.getElementById('fop-rate-row').hidden = isG3;
    document.getElementById('fop-vat-row').hidden = !isG3;
    var yn = document.getElementById('fop-year-note'); yn.textContent = y.note; yn.hidden = !y.note;
    var max = g === '1' ? y.g1 : y.g2;
    f.elements.rate.placeholder = 'максимум ' + grn(max);
    if (isG3 && isNaN(income)) { out.innerHTML = '<p class="calc-empty">Введіть дохід за рік — і тут з’явиться розрахунок.</p>'; return; }
    var limit = y.limits[g], over = isNaN(income) ? 0 : Math.max(0, income - limit);
    var tax, mil, note = '';
    if (isG3) {
      var rate = f.elements.vat.checked ? 0.03 : 0.05;
      tax = (income - over) * rate + over * 0.15;
      mil = income * 0.01;
    } else {
      var own = num(f.elements.rate);
      var monthly = isNaN(own) ? max : Math.min(own, max);
      if (!isNaN(own) && own > max) note = 'Ставка не може перевищувати ' + grn(max) + ', тому взято максимум.';
      tax = monthly * months + over * 0.15;
      mil = y.mil * months;
    }
    var esv = f.elements.noesv.checked ? 0 : y.esv * months;
    var total = tax + mil + esv;
    var parts = [['Єдиний податок', tax, '#1a73e8'], ['Військовий збір', mil, '#f29900'], ['ЄСВ за себе', esv, '#9334e6']];
    var html = '';
    if (over > 0) html += '<p class="calc-warn"><b>Дохід перевищує ліміт ' + g + ' групи (' + grn(limit) + ') на ' + grn(over) + '.</b> На суму перевищення враховано ставку 15%. Перевірте, чи не доведеться змінити групу або систему оподаткування.</p>';
    if (note) html += '<p class="calc-warn">' + note + '</p>';
    html += '<div class="calc-total"><div><small>Обов’язкові платежі на місяць</small><b>' + grn(total / months) + '</b></div>' +
      '<div class="sec"><small>Разом за ' + months + ' міс.</small><b>' + grn(total) + '</b></div></div>';
    html += '<div class="calc-cards">' + parts.map(function (p) {
      return '<div class="calc-card" style="--c:' + p[2] + '"><small>' + p[0] + '</small><b>' + grn(p[1]) + '</b><span>' + grn(p[1] / months) + ' на місяць</span></div>';
    }).join('') + '</div>';
    if (!isNaN(income) && income > 0) {
      var pct = function (v) { return Math.min(100, v * 100 / income); };
      html += '<div class="calc-share"><div class="calc-leg"><span>Платежі: <b>' + (total * 100 / income).toLocaleString('uk-UA', { maximumFractionDigits: 1 }) + '% доходу</b></span>' +
        '<span>' + (income >= total ? 'Залишається: <b>' + grn(income - total) + '</b>' : 'Платежі більші за дохід на <b>' + grn(total - income) + '</b>') + '</span></div>' +
        '<div class="calc-bar" aria-hidden="true">' + parts.map(function (p) { return '<i style="--c:' + p[2] + ';width:' + pct(p[1]) + '%"></i>'; }).join('') + '</div>' +
        '<div class="calc-leg"><span>Використано ліміту доходу групи: <b>' + Math.round(income * 100 / limit) + '%</b></span><span>Без урахування інших витрат і податків за працівників</span></div></div>';
    }
    out.innerHTML = html;
  }
  f.addEventListener('input', calc);
  f.addEventListener('change', calc);
  f.addEventListener('submit', function (ev) { ev.preventDefault(); });
  f.hidden = false;
  calc();
})();
