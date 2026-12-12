(function () {
  var D = JSON.parse(document.getElementById('fop-data').textContent);
  var f = document.getElementById('fop-form'), out = document.getElementById('fop-out');
  var grn = function (x) { return (Math.round(x * 100) / 100).toLocaleString('uk-UA', { maximumFractionDigits: 2 }) + ' грн'; };
  var num = function (el) { var v = parseFloat(String(el.value).replace(/\s/g, '').replace(',', '.')); return isFinite(v) && v >= 0 ? v : NaN; };
  function calc() {
    var y = D.years[f.year.value], g = f.group.value, months = parseInt(f.months.value, 10);
    var income = num(f.income), isG3 = g === '3';
    document.getElementById('fop-rate-row').hidden = isG3;
    document.getElementById('fop-vat-row').hidden = !isG3;
    var yn = document.getElementById('fop-year-note'); yn.textContent = y.note; yn.hidden = !y.note;
    var max = g === '1' ? y.g1 : y.g2;
    f.rate.placeholder = 'максимум ' + grn(max);
    if (isG3 && isNaN(income)) { out.innerHTML = '<p class="muted">Введіть дохід за рік — для 3 групи податок залежить від нього.</p>'; return; }
    var limit = y.limits[g], over = isNaN(income) ? 0 : Math.max(0, income - limit);
    var tax, mil, note = '';
    if (isG3) {
      var rate = f.vat.checked ? 0.03 : 0.05;
      tax = (income - over) * rate + over * 0.15;
      mil = income * 0.01;
    } else {
      var own = num(f.rate);
      var monthly = isNaN(own) ? max : Math.min(own, max);
      if (!isNaN(own) && own > max) note = 'Ставка не може перевищувати ' + grn(max) + ', тому взято максимум.';
      tax = monthly * months + over * 0.15;
      mil = y.mil * months;
    }
    var esv = f.noesv.checked ? 0 : y.esv * months;
    var total = tax + mil + esv;
    var row = function (t, v) { return '<tr><th scope="row">' + t + '</th><td>' + grn(v) + '</td><td>' + grn(v / months) + '</td></tr>'; };
    var html = '';
    if (over > 0) html += '<p class="callout"><b>Дохід перевищує ліміт ' + g + ' групи (' + grn(limit) + ') на ' + grn(over) + '.</b> На суму перевищення враховано ставку 15%. Перевірте, чи не доведеться змінити групу або систему оподаткування.</p>';
    if (note) html += '<p class="muted">' + note + '</p>';
    html += '<div class="cmp-wrap"><table class="cmp"><thead><tr><th>Платіж</th><th>За ' + months + ' міс.</th><th>У середньому на місяць</th></tr></thead><tbody>' +
      row('Єдиний податок', tax) + row('Військовий збір', mil) + row('ЄСВ за себе', esv) +
      '<tr class="best"><th scope="row">Разом</th><td><b>' + grn(total) + '</b></td><td><b>' + grn(total / months) + '</b></td></tr></tbody></table></div>';
    if (!isNaN(income) && income > 0) html += '<p>Обов’язкові платежі — ' + (total * 100 / income).toLocaleString('uk-UA', { maximumFractionDigits: 1 }) + '% доходу. Після них залишається ' + grn(income - total) + ' (без урахування інших витрат і податків за працівників).</p>';
    out.innerHTML = html;
  }
  f.addEventListener('input', calc);
  f.addEventListener('change', calc);
  f.addEventListener('submit', function (ev) { ev.preventDefault(); });
  f.hidden = false;
  calc();
})();
