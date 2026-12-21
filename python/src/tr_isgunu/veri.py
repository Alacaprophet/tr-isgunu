"""Tatil verisi.

Sabit tatiller 2429 sayılı Ulusal Bayram ve Genel Tatiller Hakkında Kanun'dan.
Dini bayramlar Diyanet İşleri Başkanlığı'nın Dini Günler Takvimi'nden.

Dini bayramlar hicri takvime göre her yıl yaklaşık 11 gün kayar ve Diyanet
tarihleri birkaç yıl önceden yayımlar. Burada sadece yayımlanmış yılları
tutuyoruz. Yeni yıl eklerken PR açıklamasına Diyanet kaynağını ekleyin.
"""

import datetime as dt

# yıl: (Ramazan Bayramı 1. gün, Kurban Bayramı 1. gün)
# Arefe bir gün önce (yarım gün). Ramazan 3, Kurban 4 gün sürer.
DINI_BAYRAMLAR = {
    2020: (dt.date(2020, 5, 24), dt.date(2020, 7, 31)),
    2021: (dt.date(2021, 5, 13), dt.date(2021, 7, 20)),
    2022: (dt.date(2022, 5, 2), dt.date(2022, 7, 9)),
    2023: (dt.date(2023, 4, 21), dt.date(2023, 6, 28)),
    2024: (dt.date(2024, 4, 10), dt.date(2024, 6, 16)),
    2025: (dt.date(2025, 3, 30), dt.date(2025, 6, 6)),
    2026: (dt.date(2026, 3, 20), dt.date(2026, 5, 27)),
    2027: (dt.date(2027, 3, 9), dt.date(2027, 5, 16)),
}

ILK_YIL = min(DINI_BAYRAMLAR)
SON_YIL = max(DINI_BAYRAMLAR)

# (ay, gün, ad, yürürlüğe girdiği yıl)
SABIT_TATILLER = [
    (1, 1, "Yılbaşı", None),
    (4, 23, "Ulusal Egemenlik ve Çocuk Bayramı", None),
    (5, 1, "Emek ve Dayanışma Günü", 2009),
    (5, 19, "Atatürk'ü Anma, Gençlik ve Spor Bayramı", None),
    (7, 15, "Demokrasi ve Milli Birlik Günü", 2017),
    (8, 30, "Zafer Bayramı", None),
    (10, 29, "Cumhuriyet Bayramı", None),
]

# 28 Ekim öğleden sonra yarım gün
CUMHURIYET_AREFE = (10, 28, "Cumhuriyet Bayramı Arifesi")
