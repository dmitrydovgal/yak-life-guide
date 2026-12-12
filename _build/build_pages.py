# -*- coding: utf-8 -*-
"""Статичні SEO-сторінки: інструкції /i/, категорії /c/, події /e/, послуги /s/ + sitemap.xml.
Потрібні: export.json (node, див. README у _build) і registry.json (реєстр Гіду Дія)."""
import json, os, re, sys
sys.stdout.reconfigure(encoding='utf-8')
from build_blog import page, write, e, human, SITE, DATE, ARTICLES, ROOT, _lm

X = json.load(open(os.path.join(os.path.dirname(__file__), 'export.json'), encoding='utf-8'))
CATS = {c['id']: c for c in X['CATS']}
INS = X['INS']; FLOW = X['INS_FLOW']; EVENTS = X['GUIDE_EVENTS']; SECTORS = X['GUIDE_SECTORS']
REG = {z['identifier']: z for z in json.load(open(os.path.join(os.path.dirname(__file__), 'registry.json'), encoding='utf-8'))['entries']}

TR = dict(zip('абвгґдеєжзиіїйклмнопрстуфхцчшщьюя', ['a','b','v','h','g','d','e','ie','zh','z','y','i','i','y','k','l','m','n','o','p','r','s','t','u','f','kh','ts','ch','sh','shch','','iu','ia']))
def slug(t, n=55):
    s = ''.join(TR.get(c, c) for c in t.lower())
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    if len(s) > n: s = s[:n].rsplit('-', 1)[0]
    return s or 'posluga'

def cut(t, n):
    t = re.sub(r'\s+', ' ', str(t or '')).strip()
    if len(t) <= n: return t
    c = t[:n]; k = max(c.rfind('. '), c.rfind('; '), c.rfind(', '), c.rfind(' '))
    return (c[:k] if k > n * .55 else c).rstrip(' ,;.:') + '…'

import calc_pages

def crumbs(items, r):
    out = []
    for i, (t, h) in enumerate(items):
        last = i == len(items) - 1
        out.append(f'<li>{"<span aria-current=\"page\">" + e(t) + "</span>" if last else "<a href=\"" + r + h + "\">" + e(t) + "</a><span class=\"sep\">›</span>"}</li>')
    return '<nav class="crumbs" aria-label="Навігація"><ol>' + ''.join(out) + '</ol></nav>'

def ld_script(objs):
    return ''.join(f'<script type="application/ld+json">{json.dumps(o, ensure_ascii=False)}</script>\n' for o in objs)

def bc_ld(items):
    return {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(items)]}

def cta(href, title, text, btn):
    return f'<aside class="cta-box"><b>{e(title)}</b><p>{e(text)}</p><a class="btn primary" href="{href}">{e(btn)}</a></aside>'


# ---------- Зв'язок інструкцій і розділів зі статтями блогу ----------
from build_blog import CAT_HUB
import svc_v2
def blog_block(cid, r):
    arts = [a for a in ARTICLES if CAT_HUB.get(a['cat'], ('',))[0] == cid]
    if not arts: return ''
    return '<h2>Статті блогу</h2><ul class="related">' + ''.join(f'<li><a href="{r}blog/{a["slug"]}/">{e(a["title"])}</a></li>' for a in arts) + '</ul>'
def ins_blog_block(iid, r):
    arts = [a for a in ARTICLES if a['cta'][0] == iid]
    if not arts: return ''
    return '<h2>Статті блогу за темою</h2><ul class="related">' + ''.join(f'<li><a href="{r}blog/{a["slug"]}/">{e(a["title"])}</a></li>' for a in arts) + '</ul>'

URLS = [SITE, SITE + 'blog/']
URLS += [f'{SITE}blog/{a["slug"]}/' for a in ARTICLES]
FOOT = '<p class="callout">Ми пояснюємо простими словами, але це не юридична консультація. Перед зверненням перевірте умови на офіційному сайті.</p>'

# ---------- Послуги ----------
svc_url = {}; svc_event = {}
for ev in EVENTS:
    for sec, ids in SECTORS[ev['id']]:
        for sid in ids: svc_event.setdefault(sid, ev['id'])
svc_title = {}
for ev in EVENTS:
    for sec, ids in SECTORS[ev['id']]:
        for sid in ids:
            if sid in svc_url: continue
            z = REG.get(sid)
            if not z: continue
            kw = re.sub(r'\s+', ' ', z.get('keyword') or '').strip()
            n = kw if kw and len(kw) <= 110 else cut(z['name'], 110)
            svc_title[sid] = n
            svc_url[sid] = f's/{sid}-{slug(n)}/'

def lst(v):
    if isinstance(v, str):
        v = v.strip()
        if v.startswith('['):
            try: import ast; return [str(x) for x in ast.literal_eval(v)]
            except Exception: pass
        return [x.strip() for x in re.split(r'\s*\|\s*', v) if x.strip()]
    return [str(x) for x in (v or [])]


# ---------- Сценарії послуг ----------
import journey
JOURNEYS = {}
_sector_of = {}
for _ev in EVENTS:
    for _sec, _ids in SECTORS[_ev['id']]:
        for _sid in _ids:
            _sector_of.setdefault(_sid, _ids)
def related_of(sid):
    return [(svc_title[x], '../../' + svc_url[x]) for x in _sector_of.get(sid, []) if x != sid and x in svc_url]

# ---------- Title і description сторінок послуг ----------
# Повна назва лишається в H1; у <title> — стисла (до ~60 символів), щоб Google не обрізав суть.
_TITLE_RULES = [
    (r'\s*\.$', ''),
    (r'на право провадження господарської діяльності (?:з|зі|із) ', 'на '),
    (r'на провадження господарської діяльності (?:з|зі|із) ', 'на '),
    (r'на право провадження господарської діяльності', ''),
    (r'провадження господарської діяльності (?:з|зі|із) ', ''),
    (r'господарської діяльності (?:з|зі|із) ', ''),
    (r'паспорта громадянина України для виїзду за кордон', 'закордонного паспорта'),
    (r'паспорт громадянина України для виїзду за кордон', 'закордонний паспорт'),
    (r'^Оформлення і видача ', 'Оформлення '),
    (r'^(?:Надання|Видача) довідки', 'Довідка'),
    (r'^Державна реєстрація ', 'Реєстрація '),
    (r'\s+', ' '),
]
_CUT_AT = [', ', ' - ', ' – ', ' — ', ' у разі ', ' в разі ', ' для ', ' щодо ', ' з метою ', ' які ', ' яка ', ' який ', ' в результаті ', ' у межах ', ' (']

def _squeeze(n):
    t = n.strip()
    for rx, rep in _TITLE_RULES: t = re.sub(rx, rep, t).strip()
    if len(t) > 60: t = re.sub(r' з безконтактним електронним носієм', '', t)
    if len(t) > 60: t = re.sub(r'\s*\([^)]*\)', '', t).strip()
    return t[:1].upper() + t[1:]

def _src_name(sid):
    """Повна назва без обрізання: ключова назва з реєстру або офіційна назва."""
    z = REG[sid]; kw = re.sub(r'\s+', ' ', z.get('keyword') or '').strip()
    return kw if kw and len(kw) <= 110 else re.sub(r'\s+', ' ', z['name']).strip()

def _short_name(n, lim=66):
    """Скорочення по смисловій межі фрази (кома, «для», «щодо», «або»…); «…» лише якщо межі немає."""
    t = _squeeze(n)
    if len(t) <= lim: return t
    best = max((t.rfind(m, 0, lim + 1) for m in _CUT_AT), default=-1)
    if best >= 30: return t[:best].rstrip(' ,;:')
    c = cut(t, lim - 4)
    if not c.endswith('…'): return c
    c = re.sub(r'(?:\s+(?:та|і|й|або|чи|з|зі|із|на|до|у|в|про|щодо|для|від|за|по))+$', '', c[:-1].rstrip(' ,;:-–—/'))
    return c + '…'

_SUFFIXES = [' — документи, строки, вартість', ' — документи і строки', ' — як отримати', '']
def _with_suffix(short):
    return next(short + x for x in _SUFFIXES if len(short + x) <= 72 or not x)

_jcache = {}
def _journey(sid):
    if sid not in _jcache: _jcache[sid] = journey.build(sid, REG[sid], related_of(sid), svc_url)
    return _jcache[sid]

_BOILER = re.compile(r'^(?:Відповідно до|Згідно з|На підставі|Згідно із)', re.I)
def _first_sentences(text, lim):
    text = re.sub(r'\s+', ' ', str(text or '')).strip()
    acc = ''
    for s_ in re.split(r'(?<=[.!?])\s+(?=[А-ЯЇІЄҐA-Z0-9«"])', text):
        if len(acc) + len(s_) + 1 > lim: break
        acc = (acc + ' ' + s_).strip()
    return acc if acc.endswith(('.', '!', '?')) else ''

def _svc_facts(j):
    v = j['variants'][0] if j['variants'] else {}
    cost, dur = str(v.get('cost') or ''), str(v.get('time') or '')
    bits = []
    if cost == 'Безоплатно': bits.append('безоплатно')
    elif re.fullmatch(r'[\d\s,.]+ грн', cost): bits.append('вартість — ' + cost)
    elif cost: bits.append('платна послуга')
    if dur and len(dur) <= 25: bits.append('строк — ' + dur[:1].lower() + dur[1:])
    if any(c['id'] == 'online' or c.get('label') == 'Онлайн' for c in j['channels']): bits.append('можна подати онлайн')
    if not bits: return ''
    f = ', '.join(bits) + '.'
    return f[:1].upper() + f[1:]

_SVC_TAIL = 'Документи, куди звернутися й підстави для відмови.'
def _svc_desc(sid, short, named=False):
    z = REG[sid]; j = _journey(sid)
    lead = ''
    if not named:
        if j.get('ed'): lead = _first_sentences(j['ed']['intro'], 125)
        if not lead:
            d = _first_sentences(z.get('short_description_plain'), 125)
            if d and not _BOILER.match(d) and d.lower().rstrip('.') != svc_title[sid].lower(): lead = d
    if not lead:
        nm = _short_name(_src_name(sid), 95).rstrip('…')
        lead = f'{nm}: хто може звернутися та як подати заяву.'
    out = lead
    for part in (_svc_facts(j), _SVC_TAIL):
        if part and len(out) + 1 + len(part) <= 160: out += ' ' + part
    return out

import collections as _c
_short = {s: _short_name(_src_name(s)) for s in svc_title}
for _k, _grp in [(k, [s for s in svc_title if _short[s] == k]) for k, n in _c.Counter(_short.values()).items() if n > 1]:
    for s in _grp: _short[s] = _short_name(_src_name(s), 80) if len(_squeeze(_src_name(s))) > 66 else _short[s]
_dupe = {k for k, n in _c.Counter(_short.values()).items() if n > 1}
SVC_TITLE = {s: _with_suffix(_short[s]) if _short[s] not in _dupe else f'{cut(_short[s], 60)} (№ {s})' for s in svc_title}
# Якщо назву довелося обрізати «…», віддаємо суфікс під довшу частину назви — так у title більше змісту
_long = {s: _short_name(_src_name(s), 72) for s in svc_title if _short[s] not in _dupe and _short[s].endswith('…')}
_taken = _c.Counter(list(SVC_TITLE.values()) + list(_long.values()))
for s, t in _long.items():
    if _taken[t] == 1 and len(t) <= 72: SVC_TITLE[s] = t
_d1 = {s: _svc_desc(s, _short[s]) for s in svc_title}
_ddup = {k for k, n in _c.Counter(_d1.values()).items() if n > 1}
SVC_DESC = {s: (_svc_desc(s, '', True) if _d1[s] in _ddup else _d1[s]) for s in svc_title}
_ddup2 = {k for k, n in _c.Counter(SVC_DESC.values()).items() if n > 1}
SVC_DESC = {s: (f'№ {s}. ' + (v if len(v) <= 151 else v.replace(' ' + _SVC_TAIL, '')) if v in _ddup2 else v) for s, v in SVC_DESC.items()}
SVC_DESC = {s: (v.replace(': хто може звернутися та як подати заяву.', ': як подати заяву.') if len(v) > 160 else v) for s, v in SVC_DESC.items()}

def service_page(sid):
    z = REG[sid]; n = svc_title[sid]; url = SITE + svc_url[sid]; ev = next(x for x in EVENTS if x['id'] == svc_event[sid])
    full = re.sub(r'\s+', ' ', z['name']).strip()
    desc_full = cut(z.get('short_description_plain') or full, 1400)
    docs = [cut(d, 260) for d in lst(z.get('input'))][:14]
    prov = [cut(p, 160) for p in lst(z.get('service_provider'))][:6]
    prod = [cut(p, 160) for p in lst(z.get('produces'))][:5]
    appl = [cut(p, 100) for p in lst(z.get('applicant_type'))][:4]
    refus = [cut(p, 300) for p in lst(z.get('refusal_grounds'))][:5]
    ways = []
    for w in lst(z.get('application_ways')):
        if ':' in w:
            for p in re.split(r'[;,]', w.split(':', 1)[1]):
                p = p.strip()
                if p and p not in ways: ways.append(p)
    cost = cut(z.get('costs'), 300); dur = cut(z.get('processing_durations'), 300)
    link = (z.get('access_link') or '').strip(); link = link if link.startswith('http') else ''
    owner = cut(z.get('owner'), 160); spatial = cut(z.get('spatial'), 80)
    rows = [('Строк надання', dur), ('Вартість', cost), ('Для кого', ', '.join(appl)), ('Де діє', spatial), ('Хто надає', owner)]
    kv = '<dl class="kv">' + ''.join(f'<dt>{e(k)}</dt><dd>{e(v)}</dd>' for k, v in rows if v) + '</dl>'
    guide = f'https://guide.diia.gov.ua/register/{sid}/'
    steps = ['Перевірте, чи послуга підходить вам: для кого вона та де діє.', 'Підготуйте документи за переліком вище (деякі потрібні лише в окремих випадках).',
             'Оберіть спосіб звернення' + (f': {", ".join(w.lower() for w in ways)}.' if ways else '.'),
             'Подайте заяву' + (f' до: {"; ".join(prov[:2])}.' if prov else ' до органу, що надає послугу.'),
             'Дочекайтеся результату' + (f' (строк: {dur}).' if dur else '.')]
    body = f'''<article class="container post">
{crumbs([('Головна', ''), ('Життєві події', 'e/'), (ev['title'], f'e/{ev["id"]}/'), (n, '')], '../../')}
<p class="post-cat">{e(ev["title"])}</p>
<h1>{e(n)}</h1>
{f'<p class="post-meta">Повна назва: {e(full)}</p>' if full.lower() != n.lower() else ''}
<p class="post-lead">{e(desc_full)}</p>
<aside class="short"><b>Коротко</b>{kv}</aside>
{('<h2>Що знадобиться</h2><ul>' + ''.join(f'<li>{e(d)}</li>' for d in docs) + '</ul>') if docs else ''}
<h2>Як отримати послугу</h2>
<ol>{''.join(f'<li>{e(s)}</li>' for s in steps)}</ol>
{('<h3>Куди звернутися</h3><ul>' + ''.join(f'<li>{e(p)}</li>' for p in prov) + '</ul>') if prov else ''}
{('<p>Онлайн-сервіс: <a href="' + e(link) + '" target="_blank" rel="noopener noreferrer">' + e(link) + '</a></p>') if link else ''}
{('<h2>Що ви отримаєте</h2><ul>' + ''.join(f'<li>{e(p)}</li>' for p in prod) + '</ul>') if prod else ''}
{('<h2>Підстави для відмови</h2><ul>' + ''.join(f'<li>{e(p)}</li>' for p in refus) + '</ul>') if refus else ''}
{cta(f'../../#/s/{sid}/-', 'Персональна інструкція', 'Вкажіть місто, і ми покажемо кроки для вашої ситуації: куди йти, що взяти, скільки часу це займе.', 'Отримати персональну інструкцію')}
<p>Повна інформація та нормативна база: <a href="{guide}" target="_blank" rel="noopener noreferrer">Гід з державних послуг, послуга № {e(sid)}</a>.</p>
{FOOT}
<p class="source">Джерело даних: <a href="https://guide.diia.gov.ua/" target="_blank" rel="noopener noreferrer">Гід з державних послуг</a> (відкритий реєстр, ліцензія CC BY 4.0), текст скорочено. Сторінку сформовано {human(DATE)}.</p>
</article>'''
    j = _journey(sid)
    JOURNEYS[sid] = j
    d = re.sub(r'\s+', ' ', str(z.get('short_description_plain') or '')).strip()
    lead_html = ''
    if d and d.lower() not in (full.lower(), n.lower()):
        sents = re.split(r'(?<=[.!?])\s+(?=[А-ЯЇІЄҐA-Z0-9«"])', d)
        acc = ''
        for s_ in sents:
            if acc and len(acc) + len(s_) > 300: break
            acc = (acc + ' ' + s_).strip()
        if len(acc) > 340: acc = cut(acc, 300)
        rest = d[len(acc):].strip() if d.startswith(acc) else ''
        lead_html = f'<p class="post-lead">{e(acc)}</p>' + (f'<details class="more"><summary>Детальніше про послугу</summary><p>{e(rest)}</p></details>' if rest else '')
        if j.get('ed'):   # є перевірене пояснення простими словами — офіційний опис реєстру згортаємо під нього
            lead_html = f'<details class="more"><summary>Офіційний опис послуги з реєстру</summary><p>{e(d)}</p></details>'
    body = f'''<article class="container post svc2">
{crumbs([('Головна', ''), ('Життєві події', 'e/'), (ev['title'], f'e/{ev["id"]}/'), (n, '')], '../../')}
<p class="post-cat">{e(ev["title"])}</p>
<h1>{e(n)}</h1>
{journey.render_static(j, lead_html)}
{sections.terms_line(sid, '../../')}
{FOOT}
<p class="source">Джерело даних: <a href="https://guide.diia.gov.ua/" target="_blank" rel="noopener noreferrer">Гід з державних послуг</a> (відкритий реєстр, ліцензія CC BY 4.0), текст скорочено. Сторінку сформовано {human(DATE)}.</p>
</article>
<script src="../../journey.js" defer></script>'''
    ld = [bc_ld([('Головна', SITE), ('Життєві події', SITE + 'e/'), (ev['title'], f'{SITE}e/{ev["id"]}/'), (n, url)]),
          {'@context': 'https://schema.org', '@type': 'GovernmentService', 'name': n, 'description': cut(desc_full, 300), 'serviceType': ev['title'],
           'areaServed': {'@type': 'Country', 'name': 'Україна'}, 'inLanguage': 'uk', 'url': url,
           **({'provider': {'@type': 'GovernmentOrganization', 'name': owner}} if owner else {})}]
    return page(2, SVC_TITLE[sid], SVC_DESC[sid], url, body, ld_script(ld), 'article', 'events')

import sections   # розділи «Документи» і «Глосарій» (дані: docs_db.py, glossary.py)
sections.init(page=page, write=write, e=e, SITE=SITE, crumbs=crumbs, bc_ld=bc_ld, ld_script=ld_script, cut=cut,
              svc_url=svc_url, svc_title=svc_title, REG=REG, FOOT=FOOT, URLS=URLS)
calc_pages.build(page=page, write=write, e=e, SITE=SITE, crumbs=crumbs, ld_script=ld_script, bc_ld=bc_ld, URLS=URLS)
import local_section   # розділ «Місцеві сервіси» (дані: local_services.py)
local_section.init(page=page, write=write, e=e, SITE=SITE, crumbs=crumbs, bc_ld=bc_ld, ld_script=ld_script, cut=cut,
                   URLS=URLS, search_box=sections._search_box)
sections._ctx['extra_search'] = local_section.search_entries

for sid in svc_url:
    write(svc_url[sid] + 'index.html', service_page(sid)); URLS.append(SITE + svc_url[sid])
write('s/map.json', json.dumps({k: v for k, v in svc_url.items()}, ensure_ascii=False))
print('journeys:', len(JOURNEYS), '| with questions:', sum(1 for j in JOURNEYS.values() if j['questions']), '| need editorial review:', sum(1 for j in JOURNEYS.values() if j['review']))

# ---------- Події ----------
import seo_texts
def _svc_small(sid):
    """Коротко під назвою послуги в добірці: вартість і строк."""
    v = (_journey(sid)['variants'] or [{}])[0]
    bits = [x for x in (str(v.get('cost') or ''), str(v.get('time') or '')) if x and len(x) <= 30]
    return f'<small>{e(" · ".join(bits))}</small>' if bits else ''
def event_page(ev):
    url = f'{SITE}e/{ev["id"]}/'
    secs = SECTORS[ev['id']]; total = sum(len(s[1]) for s in secs)
    parts = []
    for name, ids in secs:
        parts.append(f'<h2>{e(name)}</h2><ul class="related">' + ''.join(f'<li><a href="../../{svc_url[i]}">{e(svc_title[i])}</a>{_svc_small(i)}</li>' for i in ids if i in svc_url) + '</ul>')
    body = f'''<article class="container post">
{crumbs([('Головна', ''), ('Життєві події', 'e/'), (ev['title'], '')], '../../')}
<p class="post-cat">{'Для бізнесу' if ev['aud'] == 'b' else 'Для громадян'}</p>
<h1>{e(ev["title"])}: державні послуги</h1>
<p class="post-lead">{e(ev["desc"])} У добірці {total} послуг з відкритого реєстру «Гід з державних послуг».</p>
{''.join(f'<p>{e(x)}</p>' for x in seo_texts.EVENT_INTRO.get(ev['id'], []))}
{cta('../../#/e/' + ev['id'], 'Не знаєте, що саме потрібно?', 'Оберіть тему та послугу, а далі отримайте персональну покрокову інструкцію.', 'Підібрати послугу в гіді')}
{''.join(parts)}
{FOOT}
<p class="source">Джерело даних: <a href="https://guide.diia.gov.ua/" target="_blank" rel="noopener noreferrer">Гід з державних послуг</a> (CC BY 4.0).</p>
</article>'''
    ld = [bc_ld([('Головна', SITE), ('Життєві події', SITE + 'e/'), (ev['title'], url)])]
    return page(2, next(ev['title'] + x for x in (': державні послуги, документи та інструкції', ': державні послуги та документи', ': державні послуги') if len(ev['title'] + x) <= 72 or x == ': державні послуги'), cut(ev['desc'] + (' Державні послуги, документи та покрокові інструкції.' if len(ev['desc']) < 90 else ''), 155), url, body, ld_script(ld), 'website', 'events')

# Статті блогу: блок «Державні послуги за темою» (добірка — blog_services.py)
import build_blog, blog_services, html
for _slug, _ids in blog_services.SERVICES.items():
    build_blog.SVC_LINKS[_slug] = [(svc_title[i], svc_url[i], html.unescape(re.sub(r'</?small>', '', _svc_small(i)))) for i in _ids if i in svc_url]
for _a in ARTICLES:
    if build_blog.SVC_LINKS.get(_a['slug']): write(f'blog/{_a["slug"]}/index.html', build_blog.article_page(_a))

for ev in EVENTS:
    write(f'e/{ev["id"]}/index.html', event_page(ev)); URLS.append(f'{SITE}e/{ev["id"]}/')

def events_hub():
    url = SITE + 'e/'
    g = lambda a: ''.join(f'<li><a href="{ev["id"]}/">{e(ev["title"])}</a><small>{ev["n"]} послуг</small></li>' for ev in EVENTS if ev['aud'] == a)
    body = f'''<div class="container post">{crumbs([('Головна', ''), ('Життєві події', '')], '../')}
<h1>Життєві події: державні послуги в Україні</h1>
<p class="post-lead">Оберіть ситуацію й дізнайтеся, які послуги потрібні, які документи підготувати та куди звертатися.</p>
<h2>Для громадян</h2><ul class="related ev-links">{g('c')}</ul>
<h2>Для бізнесу</h2><ul class="related ev-links">{g('b')}</ul>
{cta('../#/events', 'Пошук по всіх послугах', 'У гіді можна знайти потрібну послугу за назвою й отримати персональну інструкцію.', 'Відкрити гід')}
</div>'''
    return page(1, 'Життєві події: державні послуги, документи та інструкції — Як?', 'Каталог життєвих подій і державних послуг України: народження дитини, паспорт, переїзд, бізнес та інше. Документи, строки й вартість.', url, body, ld_script([bc_ld([('Головна', SITE), ('Життєві події', url)])]), 'website', 'events')
write('e/index.html', events_hub()); URLS.append(SITE + 'e/')

# ---------- Інструкції та категорії ----------
def steps_ol(steps):
    return '<ol>' + ''.join(f'<li><b>{e(s[0])}.</b> {e(s[1]) if len(s) > 1 else ""}</li>' for s in steps) + '</ol>'

def split(x): return x.split('|') if isinstance(x, str) else x

def ins_page(i):
    ins = INS[i]; cat = CATS[ins['cat']]; url = f'{SITE}i/{i}/'
    seo = seo_texts.INS_SEO.get(i, {})
    h1 = seo.get('h1', ins['title'])
    parts = []
    if ins.get('flow') == 'komunalka':
        sv = X['SERVICES']
        parts.append('<h2>Способи оплати</h2>' + ''.join(f'<h3>{e(s["name"])}</h3><p>{e(s["desc"])}</p><p><b>Чому варто спробувати:</b> {e(s["why"])}</p><ul>' + ''.join(f'<li>{e(p)}</li>' for p in s['pros']) + ''.join(f'<li>Обмеження: {e(c)}</li>' for c in s['cons']) + f'</ul><p><a href="{s["url"]}" target="_blank" rel="noopener noreferrer">Перейти до {e(s["name"])}</a></p>' for s in sv.values()))
        parts.append('<h2>Приват24: покрокова інструкція</h2>' + steps_ol([split(x) for x in sv['privat24']['steps']]))
        parts.append('<h2>Часті запитання</h2>' + ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in X['KOM_FAQ']))
        parts.append('<p>Докладніше: <a href="../../blog/yak-oplatyty-komunalku-online/">Як оплатити комуналку онлайн в Україні у 2026 році</a>.</p>')
        parts.append('<p><a class="btn primary" href="../../calculator/utilities/">Порахувати комунальні платежі</a></p>')
    elif i in journey.INS_ED:
        ed = journey.INS_ED[i]
        jd = {'type': 'ed-page', 'id': i, 'name': ins['title'], 'ed': ed, 'questions': []}
        data = json.dumps(jd, ensure_ascii=False).replace('</', '<\\/')
        parts.append(f'<aside class="short"><b>Простими словами</b><p>{e(ed["intro"])}</p></aside><div class="j-root" id="journey" data-sid="{i}"></div>'
                     f'<div class="j-ref" id="j-ref">{journey.render_ed_static(ed, natural=True)}</div>'
                     f'<script type="application/json" id="journey-data">{data}</script><script src="../../journey.js" defer></script>')
        for head, intro, items, after in seo.get('blocks', []):
            parts.append(f'<h2>{e(head)}</h2><p>{e(intro)}</p><ul>' + ''.join(f'<li>{e(x)}</li>' for x in items) + f'</ul><p>{e(after)}</p>')
        if seo.get('links'): parts.append('<p>Джерела й докладніше: ' + ' · '.join(f'<a href="{u}" target="_blank" rel="noopener noreferrer">{e(t)}</a>' if u.startswith('http') else f'<a href="{u}">{e(t)}</a>' for t, u in seo['links']) + '.</p>')
        parts.append('<h2>Часті запитання</h2>' + ''.join(f'<details><summary>{e(q[0])}</summary><p>{e(q[1])}</p></details>' for q in ins['faq']))
        parts.append('<h2>Офіційні посилання</h2><ul>' + ''.join(f'<li><a href="{l[1]}" target="_blank" rel="noopener noreferrer">{e(l[0])}</a></li>' for l in ins['links']) + '</ul>')
    elif i == 'fop-group':
        import custom_fop
        parts.append(custom_fop.render_static())
        parts.append('<h2>Часті запитання</h2>' + ''.join(f'<details><summary>{e(q[0])}</summary><p>{e(q[1])}</p></details>' for q in ins['faq']))
    else:
        if ins['needs']: parts.append('<h2>Що знадобиться</h2><ul>' + ''.join(f'<li>{e(n)}</li>' for n in ins['needs']) + '</ul>')
        parts.append('<h2>Покрокова інструкція</h2>' + steps_ol(ins['steps']))
        w = ins.get('wizard')
        if w:
            parts.append(f'<h2>{e(w["q"])}</h2><p>{e(w["sub"])}</p>')
            for o in w['options']:
                ov = o['over']
                parts.append(f'<h3>{e(o["label"])}</h3><p>{e(ov.get("why", o["desc"]))}</p>' + (('<ul>' + ''.join(f'<li>{e(n)}</li>' for n in ov['needs']) + '</ul>') if ov.get('needs') else '') + steps_ol([split(s) for s in ov['steps']]))
        parts.append('<h2>Можливі способи</h2><ul>' + ''.join(f'<li><b>{e(m[0])}.</b> {e(m[1])}</li>' for m in ins['methods']) + '</ul>')
        for head, intro, items, after in seo.get('blocks', []):
            parts.append(f'<h2>{e(head)}</h2><p>{e(intro)}</p><ul>' + ''.join(f'<li>{e(x)}</li>' for x in items) + f'</ul><p>{e(after)}</p>')
        if seo.get('links'): parts.append('<p>Докладніше: ' + ' · '.join(f'<a href="{u}">{e(t)}</a>' for t, u in seo['links']) + '.</p>')
        parts.append('<h2>Часті запитання</h2>' + ''.join(f'<details><summary>{e(q[0])}</summary><p>{e(q[1])}</p></details>' for q in ins['faq']))
        parts.append('<h2>Офіційні посилання</h2><ul>' + ''.join(f'<li><a href="{l[1]}" target="_blank" rel="noopener noreferrer">{e(l[0])}</a></li>' for l in ins['links']) + '</ul>')
    others = [k for k, v in INS.items() if v['cat'] == ins['cat'] and k != i][:5]
    body = f'''<article class="container post">
{crumbs([('Головна', ''), (cat['title'], f'c/{cat["id"]}/'), (ins['title'], '')], '../../')}
<p class="post-cat">{e(cat["title"])}</p>
<h1>{e(h1)}</h1>
<p class="post-meta">Підготовлено <a href="../../team/">редакцією «Як?»</a> · Орієнтовний час: {e(ins["time"])} · Оновлено: {human(seo.get("updated", DATE))} · <a href="../../editorial-policy/">Як ми перевіряємо</a></p>
<p class="post-lead">{e(ins["summary"])}</p>
{'' if i == 'fop-group' or i in journey.INS_ED else cta('../../#/i/' + i, 'Персональна інструкція', 'Вкажіть місто та відповідь на кілька запитань, і ми підставимо кроки під вашу ситуацію.', 'Отримати персональну інструкцію')}
{''.join(parts)}
{FOOT}
<h2>Читайте також</h2><ul class="related">{''.join(f'<li><a href="../{k}/">{e(INS[k]["title"])}</a></li>' for k in others)}</ul>
{ins_blog_block(i, '../../')}
</article>'''
    ld = [bc_ld([('Головна', SITE), (cat['title'], f'{SITE}c/{cat["id"]}/'), (ins['title'], url)])]
    faq = [] if ins.get('flow') else ins['faq']
    if faq: ld.append({'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q[0], 'acceptedAnswer': {'@type': 'Answer', 'text': q[1]}} for q in faq]})
    return page(2, seo.get('title') or f'{ins["title"]} Покрокова інструкція — Як?', seo.get('desc') or cut(ins['summary'] + (' Покрокова інструкція з посиланнями на офіційні сервіси.' if len(ins['summary']) < 90 else ''), 155), url, body, ld_script(ld), 'article', 'topics')

for i in INS:
    write(f'i/{i}/index.html', ins_page(i)); URLS.append(f'{SITE}i/{i}/')

for cid, c in CATS.items():
    url = f'{SITE}c/{cid}/'
    items = [k for k, v in INS.items() if cid in v.get('cats', [v['cat']])]
    body = f'''<div class="container post">{crumbs([('Головна', ''), (c['title'], '')], '../../')}
<h1>{e(c["title"])}: покрокові інструкції</h1><p class="post-lead">{e(c["desc"])}</p>
{''.join(f'<p>{e(x)}</p>' for x in seo_texts.CAT_INTRO.get(cid, []))}
{calc_pages.cat_links(cid)}
<h2>Інструкції в розділі</h2>
<ul class="related">{''.join(f'<li><a href="../../i/{k}/">{e(INS[k]["title"])}</a><small>{e(INS[k]["time"])}</small></li>' for k in items)}</ul>
{blog_block(cid, '../../')}
{cta('../../#/c/' + cid, 'Пошук у розділі', 'Відкрийте гід, щоб шукати інструкції та отримувати персональні кроки.', 'Відкрити розділ у гіді')}
</div>'''
    write(f'c/{cid}/index.html', page(2, f'{c["title"]}: інструкції та поради — Як?', cut(c['desc'], 155), url, body, ld_script([bc_ld([('Головна', SITE), (c['title'], url)])]), 'website', 'topics'))
    URLS.append(url)

def topics_hub():
    url = SITE + 'i/'
    secs = ''.join(f'<h2><a href="../c/{cid}/">{e(c["title"])}</a></h2><ul class="related">' + ''.join(f'<li><a href="{k}/">{e(v["title"])}</a><small>{e(v["time"])}</small></li>' for k, v in INS.items() if cid in v.get('cats', [v['cat']])) + '</ul>' for cid, c in CATS.items())
    body = f'''<div class="container post">{crumbs([('Головна', ''), ('Усі теми', '')], '../')}
<h1>Усі теми та покрокові інструкції</h1><p class="post-lead">Як оплатити комуналку, відкрити ФОП, замінити паспорт та вирішити інші життєві питання.</p>{secs}
{cta('../#/topics', 'Пошук по всіх темах', 'Відкрийте гід, щоб шукати інструкції та отримувати персональні кроки.', 'Відкрити гід')}</div>'''
    return page(1, 'Усі теми: покрокові інструкції для життєвих ситуацій — Як?', 'Інструкції про комунальні послуги, ФОП, нерухомість, документи, авто та здоров’я. Прості пояснення й посилання на офіційні сервіси.', url, body, ld_script([bc_ld([('Головна', SITE), ('Усі теми', url)])]), 'website', 'topics')
write('i/index.html', topics_hub()); URLS.append(SITE + 'i/')


# ---------- Популярні питання ----------
def _popular_q():
    """POPULAR_Q з data.js (одне джерело для гіда й статичної сторінки)."""
    src = open(os.path.join(ROOT, 'data.js'), encoding='utf-8').read()
    m = re.search(r'const POPULAR_Q = \[(.*?)\];', src, re.S)
    return re.findall(r"\['([^']+)', '([^']+)'\]", m.group(1)) if m else []

def popular_page():
    url = SITE + 'popular/'
    pq = [(q, i) for q, i in _popular_q() if i in INS]
    top = [i for i in X['POPULAR'] if i in INS]
    general = [('Чи це офіційний сервіс?', 'Ні. «Як?» — незалежний інформаційний гід. Ми пояснюємо, як діяти, й ведемо на офіційні сервіси.'),
               ('Чи потрібно реєструватися?', 'Ні. Збережені плани й інструкції зберігаються лише на вашому пристрої, у цьому браузері.'),
               ('Чи можна покладатися на інструкції?', 'Ми складаємо інструкції за офіційними джерелами, але правила іноді змінюються. Перед зверненням перевірте умови на офіційному сайті — посилання є на кожній сторінці.')]
    qa = [(q, INS[i]['summary'], i) for q, i in pq]
    body = f'''<article class="container post">
{crumbs([('Головна', ''), ('Популярні питання', '')], '../')}
<h1>Популярні питання: з чим люди звертаються найчастіше</h1>
<p class="post-lead">Короткі відповіді на найчастіші життєві питання в Україні — від оплати комуналки до заміни паспорта й відкриття ФОП. Під кожною відповіддю — посилання на докладну покрокову інструкцію з документами, строками й офіційними сервісами.</p>
<h2>Найчастіші запитання</h2>
{''.join(f'<h3><a href="../i/{i}/">{e(q)}</a></h3><p>{e(a)}</p>' for q, a, i in qa)}
<h2>Найпопулярніші інструкції</h2>
<ul class="related">{''.join(f'<li><a href="../i/{i}/">{e(INS[i]["title"])}</a><small>{e(INS[i]["time"])}</small></li>' for i in top)}</ul>
<h2>Загальні запитання про «Як?»</h2>
{''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in general)}
<p>Не знайшли свого питання? Перегляньте <a href="../i/">усі теми</a>, <a href="../e/">життєві події</a> або <a href="../glossary/">глосарій</a>.</p>
{FOOT}
</article>'''
    ld = [bc_ld([('Головна', SITE), ('Популярні питання', url)]),
          {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a, _ in qa] + [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in general]}]
    return page(1, 'Популярні питання: комуналка, ФОП, паспорт, авто — Як?', 'Відповіді на найчастіші питання: як оплатити комуналку, відкрити ФОП, замінити паспорт, переоформити авто й обрати сімейного лікаря.', url, body, ld_script(ld), 'website', 'popular')
write('popular/index.html', popular_page()); URLS.append(SITE + 'popular/')


# ---------- Про проєкт ----------
def about_page():
    url = SITE + 'about/'
    n_s, n_i, n_e, n_c, n_b = len(svc_url), len(INS), len(EVENTS), len(CATS), len(ARTICLES)
    body = f"""<article class="container post">
{crumbs([('Головна', ''), ('Про проєкт', '')], '../')}
<h1>Про проєкт «Як?»</h1>
<p class="post-lead">«Як?» — це цифровий помічник, який простою мовою пояснює, як вирішувати повсякденні життєві питання в Україні: від оплати комуналки до відкриття ФОП, заміни паспорта чи дій у складних життєвих ситуаціях.</p>
<aside class="short"><b>Коротко</b><ul>
<li>Покрокові інструкції з посиланнями на офіційні державні та комерційні сервіси.</li>
<li>Мінімум запитань: лише те, що впливає на результат, наприклад місто чи адреса.</li>
<li>«Як?» — незалежний інформаційний гід, а не державний портал і не юридична консультація.</li>
</ul></aside>
<h2>Для кого цей сервіс</h2>
<p>Для людей, які вперше стикаються з певною справою й не знають, з чого почати: що підготувати, куди звернутися, скільки це займе часу та скільки коштуватиме. Ми не вимагаємо знання юридичних термінів і пояснюємо складні поняття простими словами.</p>
<h2>Хто за цим стоїть</h2>
<p>Сайт веде <b>Редакція Як</b>. Ролі редакції описано на сторінці <a href="../team/">Наша команда</a>. Зв’язатися з нами можна на сторінці <a href="../contacts/">Контакти</a> або листом на <a href="mailto:redaktsiia@yak-guide.com">redaktsiia@yak-guide.com</a>.</p>
<h2>Як це працює</h2>
<ol>
<li>Опишіть, що вам потрібно зробити, у пошуку або оберіть тему чи життєву подію.</li>
<li>Вкажіть місто та, якщо потрібно, адресу. Ми питаємо лише те, що змінює інструкцію.</li>
<li>Уточніть ситуацію або спосіб подання, наприклад онлайн чи особисто.</li>
<li>Отримайте персональну покрокову інструкцію з документами, строками й посиланнями на офіційні сервіси.</li>
</ol>
<p><a href="../#/topics">Відкрити сервіс і знайти інструкцію</a></p>
<h2>Що всередині</h2>
<ul>
<li><a href="../i/">{n_i} покрокових інструкцій</a> у {n_c} тематичних розділах: ФОП і податки, нерухомість, комунальні послуги, здоров’я, сімейні та життєві ситуації, документи, авто.</li>
<li><a href="../e/">{n_e} життєвих подій</a> і {n_s} державних послуг з документами, строками та вартістю.</li>
<li><a href="../blog/">Блог</a> із {n_b} статтями-поясненнями.</li>
</ul>
<h2>Звідки беруться дані</h2>
<p>Каталог державних послуг сформовано з відкритого реєстру <a href="https://guide.diia.gov.ua/" target="_blank" rel="noopener noreferrer">«Гід з державних послуг»</a> (ліцензія CC BY 4.0), текст скорочено. Посилання на сервіси оплати, державні портали та реєстри ведуть на їхні офіційні сайти. Перелік можливостей сторонніх сервісів, зокрема покриття міст, може змінюватися, тому перед діями варто перевіряти його на сайті сервісу.</p>
<h2>Як ми перевіряємо інформацію</h2>
<p>Кожна цифра (сума, строк, ліміт) має спиратися на закон, постанову або офіційну сторінку відомства. На сторінках, які ми перевірили вручну, є блок «Перевірено» з датою й переліком того, що саме звірено. Докладно: <a href="../editorial-policy/">редакційна політика</a>. Якщо ми помилилися, повідомте нас: <a href="../contacts/">Контакти</a>. Виправлення публікуємо відкрито.</p>
<h2>Наші принципи</h2>
<ul>
<li><b>Простота.</b> Найкоротший і найзручніший шлях показуємо першим, альтернативи нижче.</li>
<li><b>Прозорість.</b> Пояснюємо, чому пропонуємо саме такий варіант, і чесно позначаємо обмеження.</li>
<li><b>Приватність.</b> Не просимо паспорт, телефон чи платіжні дані. Збережені інструкції та введена адреса зберігаються лише у вашому браузері. Докладніше — у <a href="../privacy/">політиці конфіденційності</a>.</li>
<li><b>Без вигадок.</b> Якщо кроки не підтверджені актуальним джерелом, ми прямо зазначаємо це на сторінці.</li>
</ul>
<h2>Важливе застереження</h2>
<p>«Як?» не є державним порталом, банком чи платіжним сервісом. Матеріали мають інформаційний характер, можуть не враховувати останні зміни законодавства й не замінюють індивідуальну консультацію юриста, нотаріуса чи бухгалтера. Подання заяв і платежі відбуваються на сайтах відповідних органів і сервісів, а не на «Як?».</p>
{cta('../#/topics', 'Спробуйте самі', 'Оберіть тему або життєву подію й отримайте персональну інструкцію за кілька кроків.', 'Знайти інструкцію')}
</article>"""
    ld = [bc_ld([('Головна', SITE), ('Про проєкт', url)]),
          {'@context': 'https://schema.org', '@type': 'AboutPage', 'name': 'Про проєкт «Як?»', 'url': url, 'inLanguage': 'uk',
           'description': 'Цифровий помічник, який простою мовою пояснює, як вирішувати повсякденні життєві питання в Україні.',
           'about': {'@type': 'Organization', 'name': 'Як? — Життєвий гід', 'url': SITE}}]
    return page(1, 'Про проєкт «Як?» — життєвий гід з покроковими інструкціями', 'Що таке «Як?»: сервіс, який простою мовою пояснює, як вирішувати повсякденні питання в Україні. Принципи, джерела даних і важливі застереження.', url, body, ld_script(ld), 'website', 'about')
write('about/index.html', about_page()); URLS.append(SITE + 'about/')


# ---------- Контакти ----------
def contacts_page():
    url = SITE + 'contacts/'
    body = """<article class="container post">
""" + crumbs([('Головна', ''), ('Контакти', '')], '../') + """
<h1>Контакти</h1>
<p class="post-lead">«Як?» — незалежний інформаційний путівник з побутових питань і державних послуг в Україні. Це не державний сайт і не сайт органу влади. Ми не приймаємо заяви, не збираємо платежі й не маємо доступу до ваших справ у державних реєстрах.</p>
<h2>Як з нами зв’язатися</h2>
<p>Електронна пошта редакції: <a href="mailto:redaktsiia@yak-guide.com">redaktsiia@yak-guide.com</a></p>
<p>Ми читаємо всі листи й відповідаємо зазвичай протягом кількох робочих днів. Якщо питання термінове, спершу зверніться до органу, який надає послугу: на сторінках інструкцій є посилання на офіційні джерела.</p>
<h2>Про що можна написати</h2>
<ul>
<li><b>Помилка або застаріла інформація.</b> Вкажіть адресу сторінки, що саме неправильно, і, якщо можете, дайте посилання на офіційне джерело. Виправлення ми публікуємо за <a href="../editorial-policy/#vypravlennia">порядком виправлень</a>.</li>
<li><b>Пропозиція теми.</b> Напишіть, яка ситуація у вас виникла і на якому кроці ви зупинилися.</li>
<li><b>Співпраця та питання щодо сайту</b> (авторські права, видалення згадки, партнерство).</li>
</ul>
<h2>Про що не писати</h2>
<p>Не надсилайте нам паспортні дані, РНОКПП, номери карток, паролі та інші особисті документи. Нам вони не потрібні. Ми не надаємо індивідуальних юридичних, податкових чи медичних консультацій. З особистими питаннями звертайтеся до юриста, нотаріуса, бухгалтера, лікаря або до відповідного державного органу.</p>
<h2>Хто відповідає за сайт</h2>
<p>Сайт веде <b>Редакція Як</b>. Як ми збираємо й використовуємо дані відвідувачів, описано в <a href="../privacy/">політиці конфіденційності</a>. Як ми готуємо й перевіряємо матеріали: <a href="../editorial-policy/">редакційна політика</a>.</p>
</article>"""
    ld = [bc_ld([('Головна', SITE), ('Контакти', url)]),
          {'@context': 'https://schema.org', '@type': 'ContactPage', 'name': 'Контакти', 'url': url, 'inLanguage': 'uk',
           'about': {'@type': 'Organization', 'name': 'Редакція Як', 'url': SITE, 'email': 'redaktsiia@yak-guide.com'}}]
    return page(1, 'Контакти — Як?', 'Як зв’язатися з редакцією «Як?»: повідомити про помилку, запропонувати тему, запитати про співпрацю. Електронна пошта redaktsiia@yak-guide.com.', url, body, ld_script(ld), 'website', 'contacts')
write('contacts/index.html', contacts_page()); URLS.append(SITE + 'contacts/')


# ---------- Редакційна політика ----------
def editorial_policy_page():
    url = SITE + 'editorial-policy/'
    body = """<article class="container post">
""" + crumbs([('Головна', ''), ('Редакційна політика', '')], '../') + """
<h1>Редакційна політика</h1>
<p class="post-lead">Як Редакція Як добирає джерела, готує, перевіряє й виправляє матеріали. Остання редакція політики: 10 грудня 2026 року.</p>
<aside class="short"><b>Коротко</b><ul>
<li>Цифри (суми, строки, ліміти) беремо з законів і офіційних сторінок відомств, а не з новин чи блогів.</li>
<li>Дату «Оновлено» змінюємо лише тоді, коли змінюється зміст.</li>
<li>Про помилку можна повідомити на <a href="../contacts/">сторінці Контакти</a>; фактичні помилки виправляємо відкрито.</li>
</ul></aside>
<h2>Для кого й навіщо</h2>
<p>Ми пишемо для людей, які шукають практичну відповідь на питання «що робити». Наші матеріали не замінюють консультацію фахівця й не є офіційним роз’ясненням органу влади.</p>
<h2>Джерела</h2>
<ul>
<li><b>Пріоритет джерел:</b> 1) закон, постанова, наказ (zakon.rada.gov.ua); 2) офіційні сторінки відомств (ДМС, ДПС, Мін’юст, Мінцифри, НСЗУ та інші) і застосунок «Дія»; 3) роз’яснення відомств. Новини й блоги використовуємо лише як вказівку, де шукати первинне джерело, і не як підставу для цифр.</li>
<li>Для суми, строку, ліміту чи вимоги ми прагнемо вказувати посилання на конкретний акт або сторінку, а не на головну сторінку відомства.</li>
<li>Каталог послуг (<a href="../e/">розділ «Каталог послуг»</a>) — це скорочений переказ відкритого реєстру <a href="https://guide.diia.gov.ua/" target="_blank" rel="noopener noreferrer">«Гід з державних послуг»</a> (ліцензія CC BY 4.0). Джерело вказано на кожній такій сторінці. Каталог може відставати від джерела, тому перевіряйте актуальність на офіційній сторінці послуги.</li>
<li>Якщо первинні джерела суперечать одне одному, ми пишемо про це прямо й радимо уточнити в органі.</li>
</ul>
<h2>Як ми готуємо матеріали</h2>
<ol>
<li>Збираємо первинні джерела й складаємо перелік фактів для перевірки.</li>
<li>Пишемо текст за єдиним планом: коротка відповідь, строк, вартість, де подати, кроки, типові помилки, що робити у разі відмови.</li>
<li>Звіряємо кожну цифру з джерелом. Для кроків в інтерфейсах (Дія, банки) вказуємо дату, станом на яку їх звірено.</li>
<li>Публікуємо з блоком «Перевірено»: дата, що саме звірено, ким. Блок з’являється лише на сторінках, які ми справді перевірили.</li>
</ol>
<h2>Використання штучного інтелекту</h2>
<p>Ми можемо використовувати інструменти штучного інтелекту для чернеток, структури тексту, пошуку суперечностей і мовної редагури. Штучний інтелект не є джерелом фактів. Суми, строки, правові твердження й посилання на джерела перевіряє людина за первинним джерелом до публікації. Сторінки каталогу послуг формуються зі структурованих даних реєстру й скорочуються з автоматизацією; вони позначені як переказ реєстру.</p>
<h2>Оновлення</h2>
<ul>
<li>Дату «Оновлено» змінюємо лише тоді, коли змінюється зміст. Ми не оновлюємо дату заради «свіжості».</li>
<li>Дата в блоці «Перевірено» означає останню дату, коли ми звірили сторінку з джерелами, навіть якщо текст не змінювався.</li>
<li>Суми податків, зборів і ставок переглядаємо на початку року й позапланово після змін законодавства (наприклад, після закону про ВПО, який набрав чинності 22.10.2026).</li>
<li>Якщо матеріал застарів, а оновити його одразу не вдається, ми додаємо позначку «Може бути неактуально» або прибираємо матеріал.</li>
</ul>
<h2 id="vypravlennia">Виправлення</h2>
<ul>
<li>Повідомити про помилку можна на <a href="../contacts/">сторінці Контакти</a>. Вкажіть адресу сторінки, що саме не так, і джерело.</li>
<li>Ми перевіряємо повідомлення за первинним джерелом. Фактичні помилки виправляємо якнайшвидше, зазвичай протягом кількох робочих днів.</li>
<li>Суттєві виправлення (які можуть вплинути на рішення читача: сума, строк, право на послугу) позначаємо видимо: «Виправлено [дата]: було…, стало…».</li>
<li>Якщо ми не погоджуємося з повідомленням, відповідаємо й пояснюємо, на яке джерело спираємося.</li>
</ul>
<h2>Незалежність</h2>
<p>Ми не беремо плату за включення послуг чи організацій у матеріали й не погоджуємо тексти з тими, про кого пишемо. Якщо в майбутньому на сайті з’являться партнерські посилання чи інші платні матеріали, їх буде чітко позначено, і вони не впливатимуть на висновки в інструкціях.</p>
<h2>Авторство</h2>
<p>Матеріали готує й відповідає за них Редакція Як. Профільного рецензента (юриста, лікаря, бухгалтера) для окремих матеріалів ми залучаємо лише тоді, коли такий рецензент справді перевірив текст; його ім’я й дату перевірки вказуємо на сторінці. Без такої позначки окремий рецензент матеріал не перевіряв.</p>
<p>Питання до редакції: <a href="../contacts/">Контакти</a>. Про сайт: <a href="../about/">Про проєкт</a>.</p>
</article>"""
    ld = [bc_ld([('Головна', SITE), ('Редакційна політика', url)]),
          {'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Редакційна політика', 'url': url, 'inLanguage': 'uk',
           'publisher': {'@type': 'Organization', 'name': 'Редакція Як', 'url': SITE, 'email': 'redaktsiia@yak-guide.com'}}]
    return page(1, 'Редакційна політика — Як?', 'Як Редакція Як добирає джерела, перевіряє цифри, оновлює й виправляє матеріали, як використовує штучний інтелект і як повідомити про помилку.', url, body, ld_script(ld), 'website', 'editorial')
write('editorial-policy/index.html', editorial_policy_page()); URLS.append(SITE + 'editorial-policy/')


# ---------- Наша команда (редакційні профілі-ролі) ----------
TEAM = [
    # (ім'я профілю, роль, колір фону, опис зони відповідальності)
    ('Олег', 'SEO-спеціаліст', '#E8F0FE', 'Стежить за тим, як матеріали знаходять у пошуку: структура сайту, заголовки й описи, внутрішні посилання, відповідність вимогам Google до якості сторінок.'),
    ('Тарас', 'Розробник', '#E6F4EA', 'Відповідає за технічну частину: генерацію сторінок, швидкість, доступність, мікророзмітку й безпечну публікацію змін на сайті.'),
    ('Марта', 'UI/UX-дизайнерка', '#FEF7E0', 'Дбає про інтерфейс і зручність: читабельну типографіку, адаптивність, зрозумілі кроки та підказки на сторінках інструкцій.'),
    ('Ірина', 'Контент-менеджерка', '#FCE8E6', 'Визначає редакційну стратегію: які теми потрібні читачам, у якому порядку їх готувати та перевіряти, і контролює публікації.'),
    ('Андрій', 'Контент-редактор', '#E8F0FE', 'Готує й редагує матеріали: складає чернетки за єдиним планом (коротка відповідь, строки, вартість, кроки), вичитує мову й структуру.'),
    ('Софія', 'Контент-редакторка', '#E6F4EA', 'Перевіряє структуру, зрозумілість і повноту інструкцій: чи можна виконати кроки без додаткових пояснень і чи нічого не пропущено.'),
    ('Назар', 'Контент-редактор', '#FEF7E0', 'Працює з джерелами, оновленнями й фактчекінгом: звіряє суми, строки й вимоги з законами та офіційними сторінками, веде дати перевірки.'),
]

def _team_avatar(color, label):
    return (f'<svg class="tm-av" viewBox="0 0 96 96" role="img" aria-label="Ілюстрація-аватар: {e(label)}" xmlns="http://www.w3.org/2000/svg">'
            f'<circle cx="48" cy="48" r="48" fill="{color}"/>'
            '<circle cx="48" cy="38" r="15" fill="#5F6368" opacity=".85"/>'
            '<path d="M18 86c2-17 14-27 30-27s28 10 30 27c-8 6-18 10-30 10S26 92 18 86z" fill="#1A73E8" opacity=".85"/></svg>')

def team_page():
    url = SITE + 'team/'
    cards = ''.join(
        f'<li class="tm-card">{_team_avatar(c, r)}<h3>{e(n)}</h3><p class="tm-role">{e(r)}</p>'
        f'<p class="tm-d">{e(d)}</p></li>'  # TODO: вернуть <p class="tm-tag">Редакційний профіль · умовне ім’я</p> после решения
        for n, r, c, d in TEAM)
    body = """<article class="container team-page">
""" + crumbs([('Головна', ''), ('Наша команда', '')], '../') + f"""
<h1>Наша команда</h1>
<p class="post-lead">Тут описано ролі, з яких складається робота над «Як?»: хто за що відповідає, від планування матеріалу до перевірки та виправлення. Матеріали сайту готує Редакція Як.</p>
<aside class="tm-note"><b>Важливо знати.</b> Це редакційні профілі, тобто функціональні ролі проєкту, а не окремі підтверджені особи. Імена умовні, а портрети є ілюстраціями. Ми не приписуємо цим профілям освіти, досвіду чи кваліфікацій і не видаємо їх за незалежних експертів. Зв’язатися з редакцією можна на сторінці <a href="../contacts/">Контакти</a>.</aside>
<h2>Ролі редакції</h2>
<ul class="tm-grid">{cards}</ul>
<div class="post tm-how">
<h2>Як ми працюємо</h2>
<ul>
<li><b>Джерела.</b> Суми, строки й вимоги беремо із законів, постанов і офіційних сторінок відомств, а не з новин чи блогів. Для суми чи строку прагнемо вказати конкретний акт або сторінку.</li>
<li><b>Перевірка.</b> Кожну цифру звіряємо з джерелом. Блок «Перевірено» з датою з’являється лише на сторінках, які справді перевірено.</li>
<li><b>Виправлення.</b> Помилку можна повідомити на сторінці <a href="../contacts/">Контакти</a>. Фактичні помилки виправляємо відкрито, суттєві позначаємо видимо.</li>
<li><b>Оновлення.</b> Дату «Оновлено» змінюємо лише тоді, коли змінюється зміст. Суми податків і зборів переглядаємо на початку року й після змін законодавства.</li>
<li><b>Штучний інтелект.</b> Ми можемо використовувати його для чернеток і мовної редагури; суми, строки й посилання перевіряє людина за первинним джерелом.</li>
</ul>
<p>Повні правила: <a href="../editorial-policy/">редакційна політика</a>. Про проєкт: <a href="../about/">Про проєкт</a>.</p>
</div>
</article>"""
    ld = [bc_ld([('Головна', SITE), ('Наша команда', url)]),
          {'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Наша команда', 'url': url, 'inLanguage': 'uk',
           'description': 'Ролі редакції «Як?»: хто за що відповідає та як ми готуємо, перевіряємо й виправляємо матеріали.',
           'publisher': {'@type': 'Organization', 'name': 'Редакція Як', 'url': SITE, 'email': 'redaktsiia@yak-guide.com'}}]
    return page(1, 'Наша команда — ролі редакції «Як?»', 'Ролі редакції «Як?»: SEO, розробка, дизайн, контент-менеджмент і редагування. Редакційні профілі, принципи роботи, перевірка джерел і виправлення помилок.', url, body, ld_script(ld), 'website', 'team')
write('team/index.html', team_page()); URLS.append(SITE + 'team/')


def privacy_page():
    url = SITE + 'privacy/'
    body = f"""<article class="container post">
{crumbs([('Головна', ''), ('Політика конфіденційності', '')], '../')}
<h1>Політика конфіденційності</h1>
<p class="post-lead">Тут пояснюємо, які дані обробляє сайт «Як?» (yak-guide.com), навіщо й як ви можете цим керувати. Остання редакція: 10 грудня 2026 року.</p>
<aside class="short"><b>Коротко</b><ul>
<li>Ми не просимо реєстрації, паспортних, платіжних чи інших особистих даних.</li>
<li>Сайт використовує Google Analytics (через Google Tag Manager) для статистики відвідувань і може показувати рекламу Google AdSense.</li>
<li>Збережені інструкції й введена адреса залишаються лише у вашому браузері.</li>
<li>Показ персоналізованої реклами можна вимкнути в налаштуваннях Google.</li>
</ul></aside>
<h2>Хто відповідає за сайт</h2>
<p>Сайт «Як? — Життєвий гід» (https://yak-guide.com/) веде Редакція Як. З питань щодо конфіденційності пишіть на <a href="mailto:redaktsiia@yak-guide.com">redaktsiia@yak-guide.com</a>. Інші контакти — на сторінці <a href="../contacts/">Контакти</a>.</p>
<h2>Які дані ми не збираємо</h2>
<p>На сайті немає облікових записів, форм реєстрації чи оплати. Ми не просимо ваш паспорт, номер телефону, РНОКПП, платіжні дані й не передаємо таких даних нікому.</p>
<h2>Що зберігається у вашому браузері</h2>
<p>Щоб сервіс працював зручніше, у пам’яті вашого браузера (localStorage) можуть зберігатися збережені інструкції, обране місто чи адреса, введена в застосунку, та налаштування. Ці дані не надсилаються на наш сервер. Їх можна видалити, очистивши дані сайту в налаштуваннях браузера.</p>
<h2>Статистика відвідувань</h2>
<p>Ми використовуємо Google Analytics через Google Tag Manager, щоб розуміти, які сторінки відвідують і звідки приходять користувачі. Сервіс використовує файли cookie та схожі технології й отримує технічні дані: адресу сторінки, тип пристрою та браузера, приблизну країну чи місто, час візиту, джерело переходу. Ці дані ми використовуємо лише як зведену статистику для покращення сайту.</p>
<h2>Реклама</h2>
<p>На сайті може показуватися реклама Google AdSense. Google та його партнери можуть використовувати файли cookie та ідентифікатори, щоб показувати й вимірювати рекламу, зокрема персоналізовану. Деталі: <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener noreferrer">як Google використовує дані сайтів-партнерів</a>. Для відвідувачів з Європейської економічної зони, Великої Британії та Швейцарії реклама, що потребує згоди, показується після вашого вибору у вікні згоди.</p>
<h2>Як керувати cookie та рекламою</h2>
<ul>
<li>Налаштуйте або вимкніть персоналізовану рекламу в <a href="https://adssettings.google.com/" target="_blank" rel="noopener noreferrer">налаштуваннях реклами Google</a>.</li>
<li>Заборонте Google Analytics за допомогою <a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener noreferrer">офіційного розширення браузера</a>.</li>
<li>Видаліть або заблокуйте cookie в налаштуваннях свого браузера. Після цього деякі функції (наприклад, збережені інструкції) можуть працювати інакше.</li>
</ul>
<h2>Хостинг і технічні журнали</h2>
<p>Сайт розміщено на інфраструктурі Cloudflare. Вона обробляє технічні запити (зокрема IP-адресу) для доставки сторінок, захисту від зловживань і збереження журналів. Докладніше — у політиці конфіденційності Cloudflare.</p>
<h2>Зовнішні посилання</h2>
<p>Сайт містить посилання на державні та комерційні сервіси. Ми не контролюємо їхні сайти й не відповідаємо за те, як вони обробляють дані. Перед використанням ознайомтеся з їхніми політиками.</p>
<h2>Ваші права</h2>
<p>Ви можете попросити пояснити, які дані про вас можуть оброблятися, або вимагати їх видалення, написавши на адресу вище. Оскільки ми не ведемо облікових записів і не збираємо ідентифікаційних даних, більшість даних, про які йдеться, зберігається в Google чи в вашому браузері: ними можна керувати за посиланнями вище.</p>
<h2>Діти</h2>
<p>Сайт не призначений для дітей і свідомо не збирає їхніх даних.</p>
<h2>Зміни політики</h2>
<p>Ми можемо оновлювати цю сторінку. Актуальна редакція завжди доступна за цією адресою, а дата останньої зміни вказана на початку.</p>
<p>Матеріали на сайті мають інформаційний характер і не є юридичною консультацією. <a href="../about/">Про проєкт</a></p>
</article>"""
    ld = [bc_ld([('Головна', SITE), ('Політика конфіденційності', url)]),
          {'@context': 'https://schema.org', '@type': 'WebPage', 'name': 'Політика конфіденційності', 'url': url, 'inLanguage': 'uk'}]
    return page(1, 'Політика конфіденційності — Як?', 'Які дані обробляє сайт «Як?»: статистика Google Analytics, реклама Google AdSense, файли cookie, що зберігається в браузері й як цим керувати.', url, body, ld_script(ld))
write('privacy/index.html', privacy_page()); URLS.append(SITE + 'privacy/')

# ---------- sitemap ----------
_nd, _nt = sections.build()
_nl = local_section.build()
print(f'local services: {_nl}')
print(f'documents: {_nd} pages; glossary: {_nt} terms')
import fop_calc
fop_calc.build(page=page, write=write, e=e, SITE=SITE, crumbs=crumbs, ld_script=ld_script, bc_ld=bc_ld, URLS=URLS)

seen = []; [seen.append(u) for u in URLS if u not in seen]

# lastmod для кожної адреси: дата останньої зміни вмісту сторінки (хеш без рядків «Оновлено/сформовано»).
# Історія зберігається в page_dates.json, тож повторна збірка без змін не «оновлює» всі сторінки.
import hashlib, datetime
_PD_PATH = os.path.join(os.path.dirname(__file__), 'page_dates.json')
_pd = json.load(open(_PD_PATH, encoding='utf-8')) if os.path.exists(_PD_PATH) else {}
_today = datetime.date.today().isoformat()
_VOLATILE = re.compile(r'(?:Сторінку сформовано|Оновлено:?)\s[^<]*|\?v=[0-9a-f]+|<footer class="footer">.*?</footer>', re.S)   # дати, версії статики й футер (спільний шаблон) не є зміною вмісту
def _page_lastmod(u):
    try: txt = open(os.path.join(ROOT, u[len(SITE):] + 'index.html'), encoding='utf-8').read()
    except OSError: return _today
    h = hashlib.sha1(_VOLATILE.sub('', txt).encode('utf-8')).hexdigest()[:16]
    if u not in _pd or _pd[u][0] != h: _pd[u] = [h, _today]
    return _pd[u][1]
def _lastmod(u):
    lm = _page_lastmod(u)
    return _lm(u) or f'<lastmod>{lm}</lastmod>'   # для статей блогу — дата редакційного оновлення статті
_sm = ''.join(f'<url><loc>{u}</loc>{_lastmod(u)}</url>\n' for u in seen)
with open(_PD_PATH, 'w', encoding='utf-8', newline='\n') as _fh: json.dump(dict(sorted(_pd.items())), _fh, ensure_ascii=False, indent=0)
write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + _sm + '</urlset>\n')
print(len(seen), 'urls;', len(svc_url), 'services;', len(INS), 'instructions;', len(EVENTS), 'events')
