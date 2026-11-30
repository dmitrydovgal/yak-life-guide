# -*- coding: utf-8 -*-
"""Блок «Державні послуги за темою» у статтях блогу: посилання на сторінки послуг /s/…/.

Добірка ручна: автоматичний підбір за словами давав хибні збіги (оренда квартири → оренда землі тощо).
Ключ — slug статті, значення — id послуг з реєстру в порядку показу. Статті без послуг за темою сюди не додаємо.
Id, яких немає серед сторінок /s/, пропускаються під час збірки.
"""
SERVICES = {
    'reyestr-zbytkiv-zayava': ['02674', '02418', '01746'],
    'yak-oplatyty-komunalku-online': ['00155', '01974'],
    'yak-znayty-postachalnyka-komunalnyh-poslug': ['00155', '01974'],
    'zhytlova-subsydiya': ['00155', '02605', '01974'],
    'borh-za-komunalku': ['00155', '01974'],
    'yak-vidkryty-fop-online-2026': ['00411', '00108', '00577'],
    'yaku-hrupu-fop-obraty': ['00411', '02518', '00577'],
    'yak-zakryty-fop-2026': ['00107', '02518'],
    'deklaratsiya-dohodiv-fiz-osoby': ['00421', '00407'],
    'yak-kupyty-kvartyru-ukrayina-2026': ['00041', '00042'],
    'yak-pereviryty-kvartyru-pered-kupivleiu': ['00041', '00042'],
    'pereviryty-pravo-vlasnosti-kvartyra': ['00041', '00042', '01352'],
    'dogovir-orendy-kvartyry': ['02605', '00034'],
    'reyestratsiya-mistsya-prozhyvannya': ['00034', '00037', '01217', '00038', '01828'],
    'vytiah-mistsya-prozhyvannya': ['00038', '01828', '00034'],
    'vtrata-pasporta': ['00025', '00028'],
    'yak-zaminyty-pasport': ['00277', '00285', '00025', '00026'],
    'zakordonnyy-pasport': ['00027', '00274', '00028', '02425'],
    'reyestratsiya-shlyubu': ['00031', '00032'],
    'dokumenty-pislya-narodzhennya': ['00030', '00144', '01217'],
    'povtorne-svidotstvo-narodzhennya': ['01854', '00030'],
    'shcho-robyty-pislia-smerti-blyzkoi-liudyny': ['00033', '00251', '01300', '00272', '01245'],
    'vytyah-pro-nesudymist': ['00935'],
    'vidnovyty-posvidchennya-vodiya': ['00743', '00509', '00297'],
    'perevirka-avto-pered-kupivleyu': ['01815'],
    'yak-pereoformyty-avtomobil': ['01815'],
}
