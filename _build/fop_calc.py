# -*- coding: utf-8 -*-
"""Калькулятор податків ФОП на єдиному податку (сторінка /calculator/fop/).

Ставки 2026 — з custom_fop.py (ПКУ та довідник ДПС).
2027: мінімальна зарплата 9546 грн і прожитковий мінімум для працездатних 3691 грн — за бюджетом,
ухваленим Верховною Радою 10.12.2026 (ще не перевірено, чи підписано). Решта сум — за формулами ПКУ:
1 група — 10% ПМ, 2 група — 20% МЗП, військовий збір — 10% МЗП, ЄСВ — 22% МЗП, ліміти — 167/834/1167 МЗП.
Звільнення від ЄСВ — Закон № 2464-VI, ст. 4, ч. 4 і 6.
"""
import json, os
from custom_fop import GROUPS, ESV, MIL12, MZP, money

MZP27, PM27 = 9546, 3691
YEARS = {
    '2026': {'mzp': MZP, 'g1': GROUPS[0]['taxMonthly'], 'g2': GROUPS[1]['taxMonthly'], 'mil': MIL12, 'esv': ESV,
             'limits': {str(i + 1): g['limit'] for i, g in enumerate(GROUPS)}, 'note': ''},
    '2027': {'mzp': MZP27, 'g1': round(PM27 * 0.10, 2), 'g2': round(MZP27 * 0.20, 2), 'mil': round(MZP27 * 0.10, 2), 'esv': round(MZP27 * 0.22, 2),
             'limits': {'1': 167 * MZP27, '2': 834 * MZP27, '3': 1167 * MZP27},
             'note': 'Суми на 2027 рік — за бюджетом, який Верховна Рада ухвалила 10 грудня 2026 року. Перевірте, що закон підписано й опубліковано.'},
}
CHECKED = '13 грудня 2026'
SOURCES = [
    ('Податковий кодекс України, спрощена система (п. 291.4, 293.2–293.4)', 'https://zakon.rada.gov.ua/laws/show/2755-17'),
    ('ДПС: довідник податкових цифр для ФОП на 2026 рік', 'https://mk.tax.gov.ua/media-ark/news-ark/969774.html'),
    ('Закон № 2464-VI про єдиний внесок (ст. 4 — звільнення, ст. 8 — ставка)', 'https://zakon.rada.gov.ua/laws/show/2464-17'),
    ('Івано-Франківська ОДА: Верховна Рада ухвалила Держбюджет-2027', 'https://www.if.gov.ua/news/verkhovna-rada-ukhvalyla-derzhbiudzhet-2027-kliuchovi-pokaznyky-ta-holovni-aspekty'),
]
FAQ = [
    ('Скільки платить ФОП 2 групи за місяць у 2026 році?', 'За максимальною ставкою — 1 729,40 грн єдиного податку, 864,70 грн військового збору та 1 902,34 грн ЄСВ, разом 4 496,44 грн. Ваша громада може встановити нижчу ставку єдиного податку.'),
    ('Скільки платить ФОП 3 групи?', '5% доходу (або 3% для платників ПДВ) і 1% військового збору, а також ЄСВ — щонайменше 1 902,34 грн на місяць у 2026 році.'),
    ('Коли ФОП може не платити ЄСВ за себе?', 'Зокрема, пенсіонери за віком або за вислугу років та особи з інвалідністю, які отримують пенсію чи соціальну допомогу, а також за місяці, за які роботодавець сплатив за вас внесок не менше мінімального.'),
    ('Чи враховує калькулятор податки за найманих працівників і ПДВ?', 'Ні. Він рахує лише платежі ФОП за себе: єдиний податок, військовий збір і ЄСВ.'),
]


CSS = """.calc{margin:24px 0 36px;border:1px solid var(--bd);border-radius:20px;overflow:hidden;background:#fff;box-shadow:0 8px 30px rgba(26,115,232,.09)}
.calc-f{display:grid;grid-template-columns:1fr 1fr;gap:18px;padding:24px}
.calc-f[hidden],.calc-f [hidden]{display:none}
.calc-f .wide{grid-column:1/-1}
.calc-l{display:block;font-weight:600;font-size:14px;margin-bottom:8px}
.seg{display:flex;gap:4px;padding:4px;background:var(--lt);border:1px solid var(--bd);border-radius:12px}
.seg label{flex:1;position:relative;cursor:pointer}
.seg input{position:absolute;opacity:0;pointer-events:none}
.seg span{display:block;text-align:center;padding:9px 6px;border-radius:9px;font-weight:500;font-size:15px;color:var(--tx2);white-space:nowrap;transition:background .15s,color .15s}
.seg input:checked+span{background:var(--bl);color:#fff;box-shadow:0 2px 8px rgba(26,115,232,.35)}
.seg input:focus-visible+span{outline:2px solid var(--bl);outline-offset:2px}
.calc-in{width:100%;box-sizing:border-box;font:inherit;height:50px;padding:0 14px;border:1.5px solid var(--bd);border-radius:12px;background:#fff;color:var(--tx)}
.calc-in:focus{outline:none;border-color:var(--bl);box-shadow:0 0 0 3px var(--blh)}
.calc-in.big{font-size:22px;font-weight:600;height:58px}
.calc-c{display:flex;gap:10px;align-items:flex-start;font-size:15px;cursor:pointer}
.calc-c input{width:18px;height:18px;margin:3px 0 0;accent-color:var(--bl);flex:none}
.calc-note{margin:0;padding:10px 14px;background:#fef7e0;border-radius:10px;font-size:14px}
.calc-out{border-top:1px solid var(--bd);background:var(--blh);padding:24px}
.calc-out:empty{display:none}
.calc-out p{margin:0}
.calc-empty{text-align:center;color:var(--tx2);padding:8px 0}
.calc-total{background:var(--bl);color:#fff;border-radius:16px;padding:22px 24px;display:flex;flex-wrap:wrap;gap:12px 40px;align-items:flex-end}
.calc-total small{display:block;font-size:14px;opacity:.85}
.calc-total b{display:block;font-size:38px;line-height:1.15;font-variant-numeric:tabular-nums}
.calc-total .sec b{font-size:24px}
.calc-cards{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;margin:12px 0}
.calc-card{background:#fff;border:1px solid var(--bd);border-top:4px solid var(--c);border-radius:14px;padding:14px 16px}
.calc-card small{display:block;color:var(--tx2);font-size:13px}
.calc-card b{display:block;font-size:21px;font-variant-numeric:tabular-nums}
.calc-card span{font-size:13px;color:var(--tx2)}
.calc-share{background:#fff;border:1px solid var(--bd);border-radius:14px;padding:16px}
.calc-bar{display:flex;height:14px;border-radius:7px;overflow:hidden;background:#e6f4ea;margin:10px 0}
.calc-bar i{display:block;background:var(--c)}
.calc-leg{display:flex;flex-wrap:wrap;justify-content:space-between;gap:6px 16px;font-size:14px}
.calc-leg b{font-variant-numeric:tabular-nums}
.calc-warn{background:#fce8e6;border:1px solid #f5c6c2;border-radius:12px;padding:12px 16px;margin-bottom:12px!important;font-size:15px}
@media(max-width:600px){.calc{border-radius:16px;margin-left:-4px;margin-right:-4px}.calc-f{grid-template-columns:1fr;padding:16px}.calc-out{padding:16px}.calc-cards{grid-template-columns:1fr}.calc-total b{font-size:32px}}"""


def form_html(months):
    return """<section class="calc" aria-label="Калькулятор">
<form id="fop-form" class="calc-f" hidden>
<fieldset style="border:0;padding:0;margin:0"><legend class="calc-l">Рік</legend><div class="seg"><label><input type="radio" name="year" value="2026" checked><span>2026</span></label><label><input type="radio" name="year" value="2027"><span>2027</span></label></div></fieldset>
<fieldset style="border:0;padding:0;margin:0"><legend class="calc-l">Група</legend><div class="seg"><label><input type="radio" name="group" value="1"><span>1 група</span></label><label><input type="radio" name="group" value="2"><span>2 група</span></label><label><input type="radio" name="group" value="3" checked><span>3 група</span></label></div></fieldset>
<p class="calc-note wide" id="fop-year-note"></p>
<label class="wide"><span class="calc-l">Дохід за рік, грн</span><input class="calc-in big" type="text" name="income" inputmode="decimal" placeholder="наприклад, 600 000" autocomplete="off"></label>
<label><span class="calc-l">Місяців роботи ФОП у цьому році</span><select class="calc-in" name="months">__MONTHS__</select></label>
<label id="fop-rate-row"><span class="calc-l">Ставка ЄП у вашій громаді, грн/міс.</span><input class="calc-in" type="text" name="rate" inputmode="decimal" autocomplete="off"></label>
<label id="fop-vat-row" class="calc-c wide"><input type="checkbox" name="vat">Я платник ПДВ (ставка 3% замість 5%)</label>
<label class="calc-c wide"><input type="checkbox" name="noesv">Не враховувати ЄСВ: маю законну підставу для звільнення (див. питання нижче)</label>
</form>
<div id="fop-out" class="calc-out" aria-live="polite"></div>
</section>
""".replace('__MONTHS__', months)


def build(page, write, e, SITE, crumbs, ld_script, bc_ld, URLS):
    url = f'{SITE}calculator/fop/'
    data = json.dumps({'years': YEARS}, ensure_ascii=False).replace('</', '<\\/')
    with open(os.path.join(os.path.dirname(__file__), 'fop_calc.js'), encoding='utf-8') as fh:
        js = fh.read()
    y26, y27 = YEARS['2026'], YEARS['2027']
    rows = [('Єдиний податок, 1 група (максимум за місяць)', 'g1'), ('Єдиний податок, 2 група (максимум за місяць)', 'g2'),
            ('Військовий збір, 1 і 2 групи (за місяць)', 'mil'), ('Мінімальний ЄСВ (за місяць)', 'esv')]
    table = ''.join(f'<tr><th scope="row">{t}</th><td>{money(y26[k])} грн</td><td>{money(y27[k])} грн</td></tr>' for t, k in rows)
    table += ''.join(f'<tr><th scope="row">Ліміт доходу за рік, {g} група</th><td>{money(y26["limits"][g])} грн</td><td>{money(y27["limits"][g])} грн</td></tr>' for g in '123')
    months = ''.join(f'<option value="{m}"{" selected" if m == 12 else ""}>{m}</option>' for m in range(1, 13))
    body = f'''<article class="container post">
{crumbs([('Головна', ''), ('Калькулятори', 'calculator/'), ('Податки ФОП', '')], '../../')}
<p class="post-cat">ФОП і податки</p>
<h1>Калькулятор податків ФОП на 2026 і 2027 роки</h1>
<p class="post-lead">Порахуйте єдиний податок, військовий збір і ЄСВ для 1, 2 або 3 групи — за місяць і за рік.</p>
<style>{CSS}</style>
<noscript><p class="callout">Щоб порахувати свої платежі, увімкніть JavaScript. Ставки наведено в таблиці нижче.</p></noscript>
{form_html(months)}<h2>Ставки та ліміти ФОП</h2>
<div class="cmp-wrap"><table class="cmp"><thead><tr><th>Показник</th><th>2026</th><th>2027</th></tr></thead><tbody>{table}</tbody></table></div>
<p class="muted">{e(y27['note'])}</p>
<h2>Як рахує калькулятор</h2>
<ul><li>1 і 2 групи: фіксований єдиний податок і військовий збір за кожен місяць роботи, плюс ЄСВ.</li><li>3 група: 5% доходу (3% для платників ПДВ), 1% доходу військового збору, плюс ЄСВ.</li><li>Дохід понад ліміт групи оподатковується єдиним податком за ставкою 15%.</li><li>ЄСВ береться в мінімальному розмірі. ПДВ, податки за працівників та інші платежі не враховано.</li></ul>
<h2>Часті запитання</h2>{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ)}
<h2>Читайте також</h2><ul class="related"><li><a href="../../i/fop-group/">Як обрати групу ФОП</a></li><li><a href="../../i/fop-taxes/">Як сплатити податки ФОП</a></li><li><a href="../../i/fop-open/">Як відкрити ФОП</a></li><li><a href="../../blog/yaku-hrupu-fop-obraty/">Яку групу ФОП обрати</a></li></ul>
<h2>Офіційні джерела</h2><ul>{''.join(f'<li><a href="{u}" target="_blank" rel="noopener noreferrer">{e(t)}</a></li>' for t, u in SOURCES)}</ul>
<p class="muted">Дані перевірено {CHECKED}. Розрахунок орієнтовний і не замінює консультацію податкового фахівця.</p>
<script type="application/json" id="fop-data">{data}</script>
<script>
{js}</script>
</article>'''
    ld = [bc_ld([('Головна', SITE), ('Калькулятор податків ФОП', url)]),
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in FAQ]}]
    write('calculator/fop/index.html', page(2, 'Калькулятор податків ФОП 2026–2027: ЄП, ЄСВ, ВЗ | Як?',
          'Калькулятор ФОП: єдиний податок, військовий збір і ЄСВ для 1, 2 та 3 групи на 2026 і 2027 роки. Ліміти доходу, ставки та офіційні джерела.',
          url, body, ld_script(ld), 'website', 'topics'))
    URLS.append(url)
