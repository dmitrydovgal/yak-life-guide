# -*- coding: utf-8 -*-
"""Калькулятори: зарплата на руки, переоформлення авто, виплати при народженні дитини,
допомога ВПО, комунальні платежі, а також сторінка-перелік /calculator/.

Суми перевірено 13.12.2026 за джерелами, вказаними на кожній сторінці.
"""
import json, os
from fop_calc import CSS
from calc_seo import SEO


def web_app(name, url, desc):
    return {'@context': 'https://schema.org', '@type': 'WebApplication', 'name': name, 'url': url, 'description': desc, 'inLanguage': 'uk',
            'applicationCategory': 'FinanceApplication', 'operatingSystem': 'Web', 'offers': {'@type': 'Offer', 'price': '0', 'priceCurrency': 'UAH'}}

CHECKED = '13 грудня 2026'
BLUE, ORANGE, PURPLE, GREEN, RED = '#1a73e8', '#f29900', '#9334e6', '#1e8e3e', '#d93025'
EXTRA_CSS = """.calc-notes{margin:12px 0 0;padding-left:20px;font-size:14px;color:var(--tx2)}
.calc-list{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px;margin:24px 0;padding:0;list-style:none}
.calc-list a{display:block;height:100%;box-sizing:border-box;padding:18px 20px;border:1px solid var(--bd);border-radius:16px;background:#fff;box-shadow:0 4px 16px rgba(26,115,232,.07);text-decoration:none;color:var(--tx)}
.calc-list a:hover{border-color:var(--bl)}
.calc-list b{display:block;color:var(--bl);margin-bottom:6px}
.calc-list span{font-size:14px;color:var(--tx2)}"""


def seg(label, name, opts, cur, wide=False, cond=''):
    items = ''.join(f'<label><input type="radio" name="{name}" value="{v}"{" checked" if v == cur else ""}><span>{t}</span></label>' for v, t in opts)
    return (f'<fieldset{" class=" + chr(34) + "wide" + chr(34) if wide else ""}{cond_attr(cond)} style="border:0;padding:0;margin:0;min-width:0">'
            f'<legend class="calc-l">{label}</legend><div class="seg">{items}</div></fieldset>')


def cond_attr(cond):
    return f' data-if="{cond}"' if cond else ''


def num(label, name, ph='', value='', big=False, wide=False, cond=''):
    return (f'<label{" class=" + chr(34) + "wide" + chr(34) if wide else ""}{cond_attr(cond)}><span class="calc-l">{label}</span>'
            f'<input class="calc-in{" big" if big else ""}" type="text" name="{name}" inputmode="decimal" autocomplete="off" placeholder="{ph}" value="{value}"></label>')


def sel(label, name, opts, cur, wide=False, cond=''):
    o = ''.join(f'<option value="{v}"{" selected" if v == cur else ""}>{t}</option>' for v, t in opts)
    return f'<label{" class=" + chr(34) + "wide" + chr(34) if wide else ""}{cond_attr(cond)}><span class="calc-l">{label}</span><select class="calc-in" name="{name}">{o}</select></label>'


def chk(label, name, cond=''):
    return f'<label class="calc-c wide"{cond_attr(cond)}><input type="checkbox" name="{name}">{label}</label>'


# ─────────────────────────── 1. Зарплата на руки ───────────────────────────
SALARY = dict(
    slug='salary', cat='Робота і доходи',
    h1='Калькулятор зарплати «на руки»',
    title='Калькулятор зарплати на руки 2026–2027: ПДФО і ВЗ | Як?',
    desc='Порахуйте зарплату на руки після ПДФО 18% і військового збору 5% з податковою соціальною пільгою, або нараховану суму за виплатою на руки.',
    lead='Скільки залишиться після ПДФО та військового збору — і скільки треба нарахувати, щоб отримати потрібну суму.',
    card=('Зарплата на руки', 'ПДФО, військовий збір, пільга та ЄСВ роботодавця.'),
    form=[
        seg('Рік', 'year', [('2026', '2026'), ('2027', '2027')], '2026'),
        seg('Що відомо', 'dir', [('gross', 'Нарахована'), ('net', 'На руки')], 'gross'),
        num('Сума на місяць, грн', 'amount', 'наприклад, 25 000', big=True, wide=True),
        sel('Податкова соціальна пільга', 'psp', [('none', 'Без пільги'), ('base', 'Загальна (будь-який працівник)'),
            ('kids', 'Двоє і більше дітей до 18 років'), ('single', 'Одинока мати/батько, опікун або дитина з інвалідністю'),
            ('p150', 'Інвалідність I–II групи, студент, чорнобилець 1–2 категорії')], 'none', wide=True),
        sel('Скільки дітей', 'kids', [(str(i), str(i)) for i in range(1, 7)], '2', cond='psp:kids|single'),
        chk('Я працівник з інвалідністю (ЄСВ роботодавця 8,41%)', 'inv'),
    ],
    data={'2026': {'pm': 3328, 'mzp': 8647}, '2027': {'pm': 3691, 'mzp': 9546}},
    js=r"""
window.calcRun = function (H, D) {
  var y = D[H.val('year')], a = H.num('amount'), type = H.val('psp'), n = +H.val('kids');
  if (!a) return { empty: 'Введіть суму — і тут з’явиться розрахунок.' };
  var base = y.pm / 2, limit = Math.round(y.pm * 1.4 / 10) * 10, psp = 0, lim = limit, warn = [], notes = [];
  if (type === 'base') psp = base;
  if (type === 'p150') psp = base * 1.5;
  if (type === 'kids') { if (n < 2) warn.push('Ця пільга призначається, якщо дітей двоє або більше.'); else { psp = base * n; lim = limit * n; } }
  if (type === 'single') { psp = base * 1.5 * n; lim = limit * n; }
  var tax = function (g) {
    var use = psp && g <= lim ? Math.min(psp, g) : 0;
    return { use: use, pdfo: (g - use) * 0.18, vz: g * 0.05 };
  };
  var gross = a;
  if (H.val('dir') === 'net') {
    gross = a / 0.77;
    if (psp) {
      var g1 = (a - 0.18 * psp) / 0.77;
      if (g1 < psp) g1 = a / 0.95;
      if (g1 <= lim) gross = g1;
    }
  }
  var t = tax(gross), net = gross - t.pdfo - t.vz;
  var inv = H.on('inv'), esv = inv ? gross * 0.0841 : Math.max(gross, y.mzp) * 0.22;
  if (psp && !t.use) warn.push('Нарахована зарплата більша за ' + H.grn(lim) + ', тому пільга не застосовується.');
  if (gross < y.mzp) notes.push('Сума менша за мінімальну зарплату (' + H.grn(y.mzp) + '): так буває за неповного робочого часу чи неповного місяця.');
  if (t.use) notes.push('Застосовано пільгу ' + H.grn(t.use) + '. Вона діє лише на одному місці роботи за вашою заявою.');
  if (H.val('year') === '2027') notes.push('2027 рік: суми за бюджетом, ухваленим Верховною Радою 10 грудня 2026 року. Перевірте, що закон підписано.');
  notes.push('ЄСВ платить роботодавець понад зарплату — з вашої суми його не утримують. Максимальну базу ЄСВ не враховано.');
  return {
    warn: warn, notes: notes,
    total: H.val('dir') === 'net' ? [['Треба нарахувати', H.grn(gross)], ['На руки', H.grn(net)]] : [['На руки за місяць', H.grn(net)], ['Нараховано', H.grn(gross)]],
    cards: [['ПДФО 18%', H.grn(t.pdfo), H.grn(t.pdfo * 12) + ' за рік', '#1a73e8'],
      ['Військовий збір 5%', H.grn(t.vz), H.grn(t.vz * 12) + ' за рік', '#f29900'],
      ['ЄСВ роботодавця', H.grn(esv), inv ? '8,41% зарплати' : '22%, не менше як з мінімальної', '#9334e6']],
    bar: { left: 'Утримано з зарплати: ' + ((t.pdfo + t.vz) * 100 / gross).toLocaleString('uk-UA', { maximumFractionDigits: 1 }) + '%',
      right: 'Залишається: ' + H.grn(net), base: gross, parts: [[t.pdfo, '#1a73e8'], [t.vz, '#f29900']] }
  };
};
""",
    how=['З нарахованої зарплати утримують ПДФО 18% і військовий збір 5%.',
         'Податкова соціальна пільга зменшує лише базу ПДФО. Її розмір — 50%, 100% на кожну дитину або 150% прожиткового мінімуму для працездатних; у 2026 році базова пільга 1 664 грн за доходу до 4 660 грн.',
         'Для пільг на дітей граничний дохід множиться на кількість дітей (для одного з батьків).'],
    faq=[('Скільки на руки з 20 000 грн?', 'Без пільги — 15 400 грн: ПДФО 3 600 грн і військовий збір 1 000 грн.'),
         ('Чи віднімають ЄСВ із зарплати?', 'Ні. Єдиний внесок платить роботодавець понад нараховану зарплату.'),
         ('Як отримати податкову соціальну пільгу?', 'Подати роботодавцю заяву про застосування пільги та документи, що підтверджують право на неї. Пільга діє лише на одному місці роботи.')],
    links=[('Як перевірити податковий борг', 'i/fop-debt/'), ('Калькулятор податків ФОП', 'calculator/fop/')],
    sources=[('Податковий кодекс України, ст. 167 і 169', 'https://zakon.rada.gov.ua/laws/show/2755-17'),
             ('Закон № 2464-VI про єдиний внесок', 'https://zakon.rada.gov.ua/laws/show/2464-17'),
             ('Івано-Франківська ОДА: бюджет-2027', 'https://www.if.gov.ua/news/verkhovna-rada-ukhvalyla-derzhbiudzhet-2027-kliuchovi-pokaznyky-ta-holovni-aspekty')],
)

# ─────────────────────────── 2. Переоформлення авто ───────────────────────────
CAR = dict(
    slug='car-registration', cat='Авто',
    h1='Калькулятор вартості переоформлення авто у 2026 році',
    title='Вартість переоформлення авто 2026: калькулятор | Як?',
    desc='Скільки коштує переоформити авто у 2026 році: послуга сервісного центру МВС, свідоцтво, номерні знаки, пенсійний збір і податок продавця.',
    lead='Платежі покупця в сервісному центрі МВС і податок, який платить продавець.',
    card=('Переоформлення авто', 'Платежі в сервісному центрі, пенсійний збір і податок продавця.'),
    form=[
        sel('Транспортний засіб', 'kind', [('car', 'Легковий автомобіль'), ('moto', 'Мотоцикл'), ('moped', 'Мопед'), ('trailer', 'Причіп')], 'car', wide=True),
        seg('Операція', 'op', [('re', 'Купівля в Україні'), ('first', 'Перша реєстрація')], 're', wide=True),
        num('Вартість транспортного засобу, грн', 'price', 'наприклад, 400 000', big=True, wide=True),
        seg('Номерні знаки', 'plate', [('new', 'Отримати нові'), ('keep', 'Залишити наявні')], 'new', wide=True, cond='op:re'),
        seg('Який це продаж у продавця за рік', 'sale', [('1', 'Перший'), ('2', 'Другий'), ('3', 'Третій і далі')], '1', wide=True, cond='op:re'),
        chk('Це електромобіль (без іншого двигуна)', 'ev', cond='op:first'),
        num('Інші витрати: договір, оцінка, комісія банку, грн', 'other', '0', wide=True),
    ],
    data={'service': 350, 'blank': 660, 'plate': {'car': 350, 'moto': 153, 'trailer': 139, 'moped': 93}, 'pm': 3328},
    js=r"""
window.calcRun = function (H, D) {
  var kind = H.val('kind'), first = H.val('op') === 'first', price = H.num('price'), other = H.num('other');
  var plate = !first && H.val('plate') === 'keep' ? 0 : D.plate[kind];
  var fees = D.service + D.blank + plate, pf = 0, rate = 0, warn = [], notes = [];
  if (first && kind === 'car' && !H.on('ev') && price) {
    rate = price <= 165 * D.pm ? 3 : price <= 290 * D.pm ? 4 : 5;
    pf = price * rate / 100;
  }
  if (first && kind === 'car' && !H.on('ev') && !price) warn.push('Введіть вартість авто, щоб порахувати пенсійний збір.');
  var total = fees + pf + other;
  var pdfo = 0, vz = 0;
  if (!first) {
    var n = +H.val('sale');
    var r = n >= 3 ? 0.18 : (n === 2 || kind === 'trailer') ? 0.05 : 0;
    pdfo = price * r; vz = r ? price * 0.05 : 0;
    if (r && !price) warn.push('Введіть вартість, щоб порахувати податок продавця.');
    notes.push(r ? 'Податок із продажу (ПДФО ' + r * 100 + '% і військовий збір 5%) — обов’язок продавця: ' + H.grn(pdfo + vz) + '. До суми покупця він не входить.'
      : 'Перший за рік продаж легкового авто, мотоцикла або мопеда не оподатковується.');
    if (r) notes.push('База податку — ціна договору, але не нижче середньоринкової або оціночної вартості.');
  }
  if (first) notes.push('Митні платежі під час ввезення з-за кордону тут не враховано.');
  notes.push('Свідоцтво про реєстрацію взято за 660 грн (тариф на сторінці сервісних центрів МВС). У червні 2026 року МВС називало 606 грн — уточніть перед оплатою.');
  var cards = [['Адміністративна послуга', H.grn(D.service), '', '#1a73e8'], ['Свідоцтво про реєстрацію', H.grn(D.blank), '', '#f29900'],
    ['Номерні знаки', H.grn(plate), plate ? '' : 'залишаються наявні', '#9334e6']];
  if (pf) cards.push(['Пенсійний збір ' + rate + '%', H.grn(pf), 'лише за першої реєстрації', '#1e8e3e']);
  if (!first && pdfo + vz > 0) cards.push(['Податок продавця', H.grn(pdfo + vz), 'платить продавець', '#d93025']);
  if (other) cards.push(['Інші витрати', H.grn(other), '', '#5f6368']);
  return {
    warn: warn, notes: notes, cards: cards,
    total: [[first ? 'Витрати на першу реєстрацію' : 'Платить покупець', H.grn(total)], ['З них у сервісному центрі', H.grn(fees)]]
  };
};
""",
    how=['Покупець платить за адміністративну послугу, бланк свідоцтва про реєстрацію та (за потреби) номерні знаки.',
         'Пенсійний збір 3%, 4% або 5% сплачують лише за першої реєстрації легкового авто в Україні; електромобілі звільнені. У 2026 році межі — 549 120 і 965 120 грн.',
         'Податок із доходу від продажу платить продавець: перший легковий автомобіль за рік — 0%, другий — 5% + 5% військового збору, третій і наступні — 18% + 5%.'],
    faq=[('Чи платять пенсійний збір під час переоформлення вживаного авто?', 'Ні, якщо авто вже зареєстроване в Україні. Збір сплачують під час першої реєстрації легкового автомобіля.'),
         ('Хто платить податок із продажу авто?', 'Продавець — фізична особа, яка отримує дохід.'),
         ('Чи можна залишити старі номерні знаки?', 'Так, тоді за нові знаки платити не потрібно.')],
    links=[('Як переоформити авто', 'i/car-reregister/'), ('Як купити вживане авто', 'i/car-buy-used/')],
    sources=[('ГСЦ МВС: вартість реєстрації та перереєстрації', 'https://hsc.gov.ua/index/poslugi/poslugi-pov-yazani-z-avto/reyestratsiya-perereyestratsiya-kolisnih-transportnih-zasobiv-z-vidacheyu-svidotstva-pro-reyestratsiyu-abo-jogo-dublikata-ta-nomernih-znakiv-znyattya-z-obliku-z-vidacheyu-oblikovoyi-kartki-ta-nomernih/'),
             ('ГСЦ МВС: роз’яснення про вартість у 2026 році', 'https://hsc.gov.ua/2026/06/24/skilki-koshtuye-perereyestratsiya-avtomobilya-u-2026-rotsi-roz-yasnennya-mvs/'),
             ('Податковий кодекс України, ст. 173', 'https://zakon.rada.gov.ua/laws/show/2755-17'),
             ('Закон № 400/97-ВР про збір на пенсійне страхування', 'https://zakon.rada.gov.ua/laws/show/400/97-%D0%B2%D1%80')],
)

# ─────────────────────────── 3. Народження дитини ───────────────────────────
CHILD = dict(
    slug='child-benefit', cat='Сім’я і виплати',
    h1='Калькулятор виплат при народженні дитини у 2026 році',
    title='Виплати при народженні дитини 2026: калькулятор | Як?',
    desc='Порахуйте виплати сім’ї у 2026 році: 50 000 грн при народженні, 7 000 грн щомісяця до року, «єЯсла», допомога по вагітності та «пакунок малюка».',
    lead='Орієнтовна сума державних виплат сім’ї від вагітності до трьох років дитини.',
    card=('Виплати при народженні дитини', '50 000 грн, допомога до року, «єЯсла» та вагітність і пологи.'),
    form=[
        seg('Дітей народилося', 'kids', [('1', 'Одна'), ('2', 'Двійня'), ('3', 'Трійня')], '1', wide=True),
        seg('Мама застрахована (офіційно працює або ФОП зі сплатою ЄСВ)', 'ins', [('no', 'Ні'), ('yes', 'Так')], 'no', wide=True),
        num('Середній дохід мами на місяць, грн', 'income', 'наприклад, 20 000', big=True, wide=True, cond='ins:yes'),
        chk('Ускладнені пологи (140 днів замість 126)', 'hard'),
        chk('У дитини інвалідність (підвищені суми для кожної дитини)', 'dis'),
        chk('Замість «пакунка малюка» натурою взяти грошову компенсацію 8 451 грн', 'pack'),
        chk('Після 1 року повернуся на роботу на повний день («єЯсла»)', 'yasla'),
    ],
    data={'birth': 50000, 'care': 7000, 'careDis': 10500, 'yasla': 8000, 'yaslaDis': 12000, 'preg': 7000, 'pack': 8451, 'careMonths': 10, 'yaslaMonths': 24},
    js=r"""
window.calcRun = function (H, D) {
  var n = +H.val('kids'), ins = H.val('ins') === 'yes', dis = H.on('dis');
  var days = H.on('hard') || n > 1 ? 140 : 126, inc = ins ? H.num('income') : 0;
  var birth = D.birth * n;
  var care = (dis ? D.careDis : D.care) * n, careAll = care * D.careMonths;
  var yas = H.on('yasla') ? (dis ? D.yaslaDis : D.yasla) * n : 0, yasAll = yas * D.yaslaMonths;
  var preg = ins ? inc * days / 30.4 : D.preg * days / 30.4;
  var pack = H.on('pack') ? D.pack * n : 0;
  var total = birth + careAll + yasAll + preg + pack;
  var warn = [];
  if (ins && !inc) warn.push('Введіть середній дохід, щоб оцінити допомогу по вагітності та пологах.');
  var cards = [['При народженні', H.grn(birth), 'одноразово', '#1a73e8'],
    ['Вагітність і пологи', '≈ ' + H.grn(Math.round(preg)), 'за ' + days + ' календарних днів', '#9334e6'],
    ['Догляд до 1 року', H.grn(care) + '/міс.', '≈ ' + H.grn(careAll) + ' за ' + D.careMonths + ' місяців', '#f29900']];
  if (yas) cards.push(['«єЯсла», 1–3 роки', H.grn(yas) + '/міс.', H.grn(yasAll) + ' за ' + D.yaslaMonths + ' місяці', '#1e8e3e']);
  if (pack) cards.push(['«Пакунок малюка»', H.grn(pack), 'компенсація на дитячі товари', '#d93025']);
  return {
    warn: warn, cards: cards,
    total: [['Орієнтовно всього', '≈ ' + H.grn(Math.round(total))], ['Одноразово при народженні', H.grn(birth + pack)]],
    notes: ['Допомогу до року платять після відпустки у зв’язку з вагітністю та пологами, тому в розрахунку приблизно ' + D.careMonths + ' місяців.',
      ins ? 'Застрахованим допомогу по вагітності рахують від середнього доходу (100%); точний розрахунок залежить від відпрацьованих днів.' : 'Незастрахованим у 2026 році — 7 000 грн із розрахунку на місяць; сума тут округлена за кількістю днів.',
      'Суми встановлені законом на 2026 рік. Виплати, що припадають на наступні роки, можуть змінитися.']
  };
};
""",
    how=['При народженні кожної дитини у 2026 році виплачують 50 000 грн одним платежем.',
         'Догляд до року — 7 000 грн на місяць на кожну дитину (10 500 грн для дитини з інвалідністю), незалежно від того, чи працює отримувач.',
         '«єЯсла» — 8 000 грн (12 000 грн) на місяць від одного до трьох років, якщо той, хто доглядає, вийшов на роботу на повний день.',
         'Незастрахованим допомогу по вагітності та пологах платять за 70 днів до і 56 (або 70) днів після пологів.'],
    faq=[('Скільки платять за народження дитини у 2026 році?', '50 000 грн за кожну дитину одним платежем.'),
         ('До якого терміну подати заяву на допомогу при народженні?', 'Не пізніше 12 місяців із дня народження дитини — через «єМалятко» в «Дії», ЦНАП або Пенсійний фонд.'),
         ('Чи отримує допомогу до року мама, яка не працювала?', 'Так, ця допомога не залежить від того, чи працює отримувач.')],
    links=[('Як оформити допомогу при народженні дитини', 'i/birth-benefit/'), ('Як оформити документи дитині', 'i/child-docs/')],
    sources=[('Закон № 4681-IX про підтримку сімей з дітьми', 'https://zakon.rada.gov.ua/laws/show/4681-20'),
             ('ПФУ: допомога по догляду до одного року', 'https://www.pfu.gov.ua/kh/260986-pfu-roz-yasnyuye-dopomoga-dlya-doglyadu-za-dytynoyu-do-dosyagnennya-neyu-odnorichnogo-viku/'),
             ('ПФУ: «єЯсла»', 'https://www.pfu.gov.ua/kh/260988-pfu-roz-yasnyuye-dopomoga-dlya-doglyadu-za-dytynoyu-yeyasla/'),
             ('ПФУ: компенсація «пакунка малюка»', 'https://www.pfu.gov.ua/rv/222555-umovy-pryznachennya-groshovoyi-kompensatsiyi-pakunok-malyuka-u-2026-rotsi/')],
)

# ─────────────────────────── 4. Допомога ВПО ───────────────────────────
_count = lambda a, b: [(str(i), str(i)) for i in range(a, b)]
IDP = dict(
    slug='idp-benefit', cat='Сім’я і виплати',
    h1='Калькулятор допомоги на проживання ВПО у 2026 році',
    title='Допомога ВПО 2026: калькулятор виплат на сім’ю | Як?',
    desc='Порахуйте допомогу на проживання ВПО у 2026 році: 3 000 грн на дітей і людей з інвалідністю, 2 000 грн на інших, та перевірте ліміт доходу.',
    lead='Сума на сім’ю за місяць і за шість місяців, а також перевірка ліміту доходу.',
    card=('Допомога ВПО', 'Сума на сім’ю та перевірка ліміту доходу.'),
    form=[
        sel('Дорослі без інвалідності', 'adults', _count(0, 9), '1'),
        sel('Діти до 18 років', 'kids', _count(0, 9), '0'),
        sel('Дорослі з інвалідністю', 'dis', _count(0, 6), '0'),
        num('Середньомісячний дохід усієї сім’ї за 3 місяці, грн', 'income', 'необов’язково', wide=True),
    ],
    data={'adult': 2000, 'other': 3000, 'limit': 4 * 2595},
    js=r"""
window.calcRun = function (H, D) {
  var a = +H.val('adults'), k = +H.val('kids'), d = +H.val('dis'), inc = H.num('income');
  var people = a + k + d;
  if (!people) return { empty: 'Вкажіть, скільки людей у сім’ї.' };
  var month = a * D.adult + (k + d) * D.other, warn = [], per = inc / people;
  if (inc && per > D.limit) warn.push('Дохід на одну людину (' + H.grn(per) + ') перевищує ' + H.grn(D.limit) + '. На наступний період допомогу зазвичай не продовжують — крім окремих категорій.');
  var cards = [];
  if (a) cards.push(['Дорослі: ' + a, H.grn(a * D.adult), 'по ' + H.grn(D.adult), '#1a73e8']);
  if (k) cards.push(['Діти: ' + k, H.grn(k * D.other), 'по ' + H.grn(D.other), '#f29900']);
  if (d) cards.push(['З інвалідністю: ' + d, H.grn(d * D.other), 'по ' + H.grn(D.other), '#9334e6']);
  return {
    warn: warn, cards: cards,
    total: [['Допомога на сім’ю за місяць', H.grn(month)], ['За 6 місяців', H.grn(month * 6)]],
    bar: inc && per <= D.limit ? { left: 'Дохід на людину: ' + H.grn(per), right: 'Ліміт: ' + H.grn(D.limit), base: D.limit, parts: [[per, '#1e8e3e']] } : null,
    notes: ['Калькулятор показує розмір допомоги, а не гарантує право на неї: є умови щодо місця переміщення, майна, заощаджень і зайнятості.',
      'Отримувачам пенсії до ' + H.grn(D.limit) + ', людям з інвалідністю I–II групи та дітям з інвалідністю допомогу продовжують автоматично.']
  };
};
""",
    how=['3 000 грн на місяць — на кожну дитину та людину з інвалідністю, 2 000 грн — на кожну іншу людину в сім’ї.',
         'Допомогу призначають на шість місяців на сім’ю й виплачують одному з її членів.',
         'Під час продовження перевіряють середній дохід на людину за три місяці: у 2026 році ліміт — 10 380 грн (чотири прожиткові мінімуми для тих, хто втратив працездатність).'],
    faq=[('Скільки отримує сім’я з двох дорослих і дитини?', '7 000 грн на місяць: по 2 000 грн на дорослих і 3 000 грн на дитину.'),
         ('Коли допомогу можуть не призначити?', 'Зокрема, якщо нещодавно придбано авто віком до п’яти років або зроблено великі покупки. Повний перелік умов — у Порядку № 332.'),
         ('Чи потрібна довідка ВПО?', 'Так, допомогу призначають на тих, кого взято на облік як внутрішньо переміщених осіб.')],
    links=[('Як отримати довідку ВПО', 'i/idp-certificate/'), ('Як оформити соціальні виплати', 'i/social-payments/')],
    sources=[('Порядок надання допомоги ВПО, постанова КМУ № 332', 'https://zakon.rada.gov.ua/laws/show/332-2022-%D0%BF'),
             ('ПФУ: граничний дохід для допомоги ВПО у 2026 році', 'https://www.pfu.gov.ua/dp/682427-zmina-granychnogo-rozmiru-dohodu-dlya-nadannya-dopomogy-na-prozhyvannya-vpo-u-2026-rotsi/')],
)

# ─────────────────────────── 5. Комунальні платежі ───────────────────────────
UTIL = dict(
    slug='utilities', cat='Комунальні послуги',
    h1='Калькулятор комунальних платежів',
    title='Калькулятор комуналки: світло, газ, вода | Як?',
    desc='Порахуйте комунальні платежі за місяць: електроенергія 4,32 грн (двозонний лічильник і електроопалення), газ 7,96 грн, вода та інші послуги.',
    lead='Введіть спожиті обсяги та тарифи зі своїх квитанцій — отримаєте суму за місяць і за рік.',
    card=('Комунальні платежі', 'Світло, газ, вода, опалення та інші послуги.'),
    form=[
        seg('Лічильник електроенергії', 'meter', [('one', 'Звичайний'), ('two', 'Двозонний')], 'one', wide=True),
        num('Електроенергія за місяць, кВт·год', 'kwh', 'наприклад, 200', big=True, cond='meter:one'),
        num('Вдень, кВт·год', 'day', 'наприклад, 150', big=True, cond='meter:two'),
        num('Вночі (23:00–7:00), кВт·год', 'night', 'наприклад, 80', big=True, cond='meter:two'),
        chk('Електроопалення, і зараз опалювальний сезон (жовтень — квітень)', 'heat'),
        num('Газ, м³', 'gas', '0'),
        num('Ціна газу, грн за м³', 'gasT', '', '7,96'),
        num('Розподіл (доставка) газу, грн', 'gasD', 'сума з квитанції'),
        num('Опалення, грн', 'heating', 'сума з квитанції'),
        num('Холодна вода, м³', 'cold', '0'),
        num('Вода та водовідведення, грн за м³', 'coldT', 'ваш тариф'),
        num('Гаряча вода, м³', 'hot', '0'),
        num('Гаряча вода, грн за м³', 'hotT', 'ваш тариф'),
        num('Утримання будинку або ОСББ, грн', 'house', '0'),
        num('Сміття, інтернет та інше, грн', 'other', '0'),
    ],
    data={'el': 4.32, 'heat': 2.64, 'heatLimit': 2000, 'night': 0.5},
    js=r"""
window.calcRun = function (H, D) {
  var two = H.val('meter') === 'two';
  var day = two ? H.num('day') : H.num('kwh'), night = two ? H.num('night') : 0, kwh = day + night;
  var warn = [], el = 0;
  if (kwh) {
    var price = H.on('heat') ? (Math.min(kwh, D.heatLimit) * D.heat + Math.max(0, kwh - D.heatLimit) * D.el) / kwh : D.el;
    el = price * (day + night * D.night);
  }
  var gas = H.num('gas') * H.num('gasT') + H.num('gasD');
  var cold = H.num('cold') * H.num('coldT'), hot = H.num('hot') * H.num('hotT');
  if (H.num('cold') && !H.num('coldT')) warn.push('Вкажіть тариф на воду з вашої квитанції.');
  if (H.num('hot') && !H.num('hotT')) warn.push('Вкажіть тариф на гарячу воду з вашої квитанції.');
  var parts = [['Електроенергія', el, '#f29900'], ['Газ', gas, '#1a73e8'], ['Вода', cold + hot, '#12a4af'], ['Опалення', H.num('heating'), '#d93025'],
    ['Утримання будинку', H.num('house'), '#9334e6'], ['Інше', H.num('other'), '#5f6368']].filter(function (p) { return p[1] > 0; });
  var total = parts.reduce(function (a, p) { return a + p[1]; }, 0);
  if (!total) return { empty: 'Введіть спожиті обсяги або суми — і тут з’явиться розрахунок.' };
  var top = parts.slice().sort(function (a, b) { return b[1] - a[1]; })[0];
  return {
    warn: warn,
    total: [['Разом за місяць', H.grn(total)], ['Якщо щомісяця так само — за рік', H.grn(total * 12)]],
    cards: parts.map(function (p) { return [p[0], H.grn(p[1]), Math.round(p[1] * 100 / total) + '% суми', p[2]]; }),
    bar: { left: 'Найбільша частка: ' + top[0].toLowerCase(), parts: parts.map(function (p) { return [p[1], p[2]]; }) },
    notes: ['Субсидії, пільги, перерахунки та комісії банків не враховано.']
  };
};
""",
    how=['Електроенергія для населення — 4,32 грн за кВт·год (рішення уряду діє до 30 квітня 2027 року). Вночі за двозонним лічильником — половина тарифу.',
         'Для будинків з електроопаленням в опалювальний сезон перші 2 000 кВт·год на місяць коштують 2,64 грн.',
         'Газ за тарифом «Фіксований» Нафтогазу — 7,96 грн за м³ до 30 квітня 2027 року; доставку оплачують окремо. Якщо у вас інший постачальник, змініть ціну.',
         'Тарифи на воду, опалення та утримання будинку залежать від населеного пункту — візьміть їх із квитанції.'],
    faq=[('Скільки коштують 200 кВт·год електроенергії?', '864 грн за звичайним лічильником за тарифом 4,32 грн.'),
         ('Наскільки дешевша електроенергія вночі?', 'За двозонним лічильником з 23:00 до 7:00 діє половина тарифу — 2,16 грн за кВт·год.'),
         ('Чи враховано субсидію?', 'Ні. Субсидію розраховує Пенсійний фонд за доходами сім’ї та соціальними нормативами.')],
    links=[('Як оплатити комунальні послуги', 'i/komunalka/'), ('Як передати показники лічильників', 'i/meters/'), ('Як оформити субсидію', 'i/subsidy/')],
    sources=[('Інтерфакс-Україна: уряд зберіг тарифи на електроенергію до 30 квітня 2027 року', 'https://interfax.com.ua/news/economic/1216556.html'),
             ('Нафтогаз: тарифний план «Фіксований»', 'https://gas.ua/uk/home/tariffs/tariffdetails?id=21')],
)

CALCS = [SALARY, CAR, CHILD, IDP, UTIL]
FOP_CARD = ('fop', 'Податки ФОП', 'Єдиний податок, військовий збір і ЄСВ для 1–3 груп.')


CAT_CALCS = {
    'fop': [('fop', 'Калькулятор податків ФОП')],
    'auto': [('car-registration', 'Вартість переоформлення авто')],
    'family': [('child-benefit', 'Виплати при народженні дитини')],
    'social': [('child-benefit', 'Виплати при народженні дитини'), ('idp-benefit', 'Допомога ВПО'), ('salary', 'Зарплата на руки')],
    'utilities': [('utilities', 'Калькулятор комунальних платежів')],
}


def cat_links(cid):
    """Кнопки калькуляторів для розділу (сторінки /c/<cid>/ та статті блогу)."""
    links = CAT_CALCS.get(cid)
    if not links:
        return ''
    return '<p>' + ' '.join(f'<a class="btn primary" href="../../calculator/{s}/">{t}</a>' for s, t in links) + '</p>'


def build(page, write, e, SITE, crumbs, ld_script, bc_ld, URLS):
    with open(os.path.join(os.path.dirname(__file__), 'calc_core.js'), encoding='utf-8') as fh:
        core = fh.read()
    cards = [FOP_CARD] + [(c['slug'],) + c['card'] for c in CALCS]
    for c in CALCS:
        s = SEO[c['slug']]
        c = dict(c, title=s['title'], h1=s['h1'], desc=s['desc'], lead=s['lead'], faq=c['faq'] + s['faq'], sources=c['sources'] + s.get('sources', []), body=s['body'])
        url = f'{SITE}calculator/{c["slug"]}/'
        data = json.dumps(c['data'], ensure_ascii=False).replace('</', '<\\/')
        others = ''.join(f'<li><a href="../{s}/">Калькулятор: {e(t)}</a></li>' for s, t, _ in cards if s != c['slug'])
        body = f'''<article class="container post">
{crumbs([('Головна', ''), ('Калькулятори', 'calculator/'), (c['card'][0], '')], '../../')}
<p class="post-cat">{e(c['cat'])}</p>
<h1>{e(c['h1'])}</h1>
<p class="post-lead">{e(c['lead'])}</p>
<style>{CSS}{EXTRA_CSS}</style>
<noscript><p class="callout">Щоб скористатися калькулятором, увімкніть JavaScript. Правила розрахунку описано нижче.</p></noscript>
<section class="calc" aria-label="Калькулятор">
<form id="calc-form" class="calc-f" hidden>
{chr(10).join(c['form'])}
</form>
<div id="calc-out" class="calc-out" aria-live="polite"></div>
</section>
{c['body']}
<h2>Як рахує калькулятор</h2><ul>{''.join(f'<li>{e(x)}</li>' for x in c['how'])}</ul>
<h2>Часті запитання</h2>{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in c['faq'])}
<h2>Читайте також</h2><ul class="related">{''.join(f'<li><a href="../../{u}">{e(t)}</a></li>' for t, u in c['links'])}</ul>
<h2>Інші калькулятори</h2><ul class="related">{others}</ul>
<h2>Джерела</h2><ul>{''.join(f'<li><a href="{u}" target="_blank" rel="noopener noreferrer">{e(t)}</a></li>' for t, u in c['sources'])}</ul>
<p class="muted">Дані перевірено {CHECKED}. Розрахунок орієнтовний і не є рішенням про призначення чи нарахування.</p>
<script type="application/json" id="calc-data">{data}</script>
<script>{c['js']}
{core}</script>
</article>'''
        ld = [bc_ld([('Головна', SITE), ('Калькулятори', SITE + 'calculator/'), (c['card'][0], url)]),
              {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in c['faq']]},
              web_app(c['h1'], url, c['desc'])]
        write(f'calculator/{c["slug"]}/index.html', page(2, c['title'], c['desc'], url, body, ld_script(ld), 'website', 'topics'))
        URLS.append(url)

    url = SITE + 'calculator/'
    items = ''.join(f'<li><a href="{s}/"><b>{e(t)}</b><span>{e(d)}</span></a></li>' for s, t, d in cards)
    body = f'''<article class="container post">
{crumbs([('Головна', ''), ('Калькулятори', '')], '../')}
<h1>Онлайн-калькулятори: як порахувати податки, зарплату та виплати</h1>
<p class="post-lead">Зарплата, податки, виплати та платежі — порахуйте за хвилину.</p>
<style>{EXTRA_CSS}</style>
<ul class="calc-list">{items}</ul>
</article>'''
    write('calculator/index.html', page(1, 'Онлайн-калькулятори 2026: зарплата, ФОП, виплати, комуналка | Як?',
          'Онлайн-калькулятори України 2026: зарплата на руки, податки ФОП, переоформлення авто, виплати при народженні дитини, допомога ВПО та комунальні платежі.',
          url, body, ld_script([bc_ld([('Головна', SITE), ('Калькулятори', url)])]), 'website', 'topics'))
    URLS.append(url)
