# tr-isgunu

[![CI](https://github.com/Alacaprophet/tr-isgunu/actions/workflows/ci.yml/badge.svg)](https://github.com/Alacaprophet/tr-isgunu/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/tr-isgunu)](https://pypi.org/project/tr-isgunu/)
[![npm](https://img.shields.io/npm/v/tr-isgunu)](https://www.npmjs.com/package/tr-isgunu)

**Türkiye resmi tatilleri ve iş günü hesabı.** "Bu tarihe 5 iş günü ekle",
"iki tarih arasında kaç iş günü var", "bu gün tatil mi" sorularının cevabı.
Ramazan ve Kurban bayramları, arefe yarım günleri, cumartesi çalışan
işyerleri, şirket tatilleri. Python ve JavaScript, sıfır bağımlılık.

*English summary [below](#english).*

```python
>>> from tr_isgunu import is_gunu_ekle, is_gunu_say, tatil_mi
>>> is_gunu_ekle("2026-05-26", 1)     # Kurban arefesi + 1 iş günü
datetime.date(2026, 6, 1)
>>> is_gunu_say("2026-01-01", "2026-12-31")
251
>>> tatil_mi("2026-10-29")
True
```

## Kurulum

```bash
pip install tr-isgunu
```

```bash
npm install tr-isgunu
```

## Kullanım

### Python

```python
from tr_isgunu import (
    is_gunu_mu, tatil_mi, is_gunu_ekle, is_gunu_say,
    sonraki_is_gunu, onceki_is_gunu, resmi_tatiller,
)

is_gunu_mu("2026-03-20")              # False, Ramazan Bayramı
is_gunu_ekle("2026-12-18", 1)         # date(2026, 12, 21), cuma + 1 = pazartesi
is_gunu_ekle("2026-12-21", -3)        # geriye de gider
is_gunu_say("2026-12-21", "2026-12-25")   # 5 (iki uç dahil)
sonraki_is_gunu("2026-03-19")         # date(2026, 3, 23)

for t in resmi_tatiller(2026):
    print(t.tarih, t.ad, "(yarım gün)" if t.yarim_gun else "")
```

### JavaScript / TypeScript

```js
import { isGunuMu, isGunuEkle, isGunuSay, resmiTatiller } from 'tr-isgunu';

isGunuEkle('2026-05-26', 1);              // '2026-06-01'
isGunuSay('2026-12-21', '2026-12-25');    // 5
isGunuMu(new Date());                     // Date de olur (yerel takvim günü)
```

JS tarafında tarihler `"YYYY-AA-GG"` string olarak döner. Böylece `Date`'in
saat dilimi yüzünden bir gün kayması (gece yarısı UTC'de önceki güne düşme)
yaşanmaz.

### Kendi takviminiz

```python
from tr_isgunu import Takvim

takvim = Takvim(
    hafta_sonu={6},                    # cumartesi çalışılıyor, sadece pazar tatil
    yarim_gun_tatil=True,              # arefeler tamamen tatil sayılsın
    ek_tatiller=["2026-12-31"],        # şirket tatili, idari izin
    ek_is_gunleri=["2026-06-06"],      # telafi için çalışılan cumartesi
)
takvim.is_gunu_ekle("2026-05-22", 3)
```

```js
const takvim = new Takvim({ haftaSonu: [6], yarimGunTatil: true, ekTatiller: ['2026-12-31'] });
```

## Neler tatil sayılıyor?

**Sabit tatiller** (2429 sayılı Kanun): 1 Ocak, 23 Nisan, 1 Mayıs, 19 Mayıs,
15 Temmuz, 30 Ağustos, 29 Ekim. 28 Ekim öğleden sonra yarım gün.

**Dini bayramlar** (Diyanet Dini Günler Takvimi): Ramazan Bayramı 3 gün,
Kurban Bayramı 4 gün, arefeleri öğleden sonra yarım gün.

**Yarım günler** varsayılan olarak *iş günü* sayılır, çünkü sabah
çalışılıyor. Bordro ya da kargo hesabında farklı istiyorsanız
`yarim_gun_tatil=True` verin.

**Dini bayram verisi 2020-2027 yıllarını kapsıyor.** Diyanet tarihleri
birkaç yıl önceden yayımlıyor; yeni yıl yayımlanınca paket güncellenecek.
Kapsam dışı bir yıl istenirse kütüphane **tahmin yürütmez**, açık bir
`DesteklenmeyenYil` hatası verir. Tarihleri biliyorsanız kendiniz verebilirsiniz:

```python
Takvim(dini_bayramlar={2028: ("2028-02-26", "2028-05-05")})
```

Bayram tarihleri geliştirme sırasında
[python-holidays](https://github.com/vacanza/holidays) paketiyle 2020-2027
için karşılaştırıldı; tam gün ve yarım gün tatillerde fark çıkmadı.

## Sık sorulan sorular

**İki tarih arasındaki iş günü sayısı nasıl hesaplanır?**
`is_gunu_say(baslangic, bitis)`. İki uç da dahildir; hafta sonları, resmi
tatiller ve bayramlar düşülür.

**Python'da tarihe iş günü nasıl eklenir?**
`is_gunu_ekle(tarih, 5)`. Başlangıç günü sayılmaz; negatif sayı geriye gider.
`0` verirseniz tarih iş günüyse kendisi, değilse sonraki iş günü döner.

**Arefe günü resmi tatil mi?**
Ramazan ve Kurban bayramı arefeleri ile 28 Ekim öğleden sonra yarım gün
tatildir. Kütüphane bunları `yarim_gun=True` olarak işaretler.

**Hükümetin ilan ettiği ek tatiller (idari izin) dahil mi?**
Hayır. İdari izin kamu personeli içindir ve her yıl ayrıca ilan edilir; özel
sektör için resmi tatil değildir. Sizin için geçerliyse `ek_tatiller` ile
ekleyin.

**2026 yılında kaç iş günü var?**
Cumartesi-pazar tatil, yarım günler iş günü sayılırsa 251: 261 hafta içi günden hafta içine düşen 10 tam gün tatil çıkar.

**python-holidays varken neden bu paket?**
python-holidays dünyanın tatil listesini tutan çok iyi bir proje. Bu paket
ise iş günü *hesabına* odaklanıyor (ekleme, sayma, sonraki/önceki iş günü,
cumartesi çalışan işyeri, telafi günleri), arefe yarım günlerini ayrı ele
alıyor, aynı API'yi JavaScript'te de sunuyor ve yayımlanmamış bayram
tarihlerini tahmin etmek yerine açıkça hata veriyor.

## Katkı

Diyanet yeni bir yılın takvimini yayımladığında `veri.py` ve `js/index.js`
içindeki tabloya eklemek en değerli katkı. PR açıklamasına kaynağı ekleyin.
Ayrıntılar [CONTRIBUTING.md](CONTRIBUTING.md) içinde.

---

## English

**Turkish public holidays and business-day arithmetic** for Python and
JavaScript: add business days, count business days between dates, check
whether a date is a holiday. Includes religious holidays (Ramadan and
Sacrifice feasts) with half-day eves, configurable weekends and custom
company holidays. Religious holiday data covers 2020-2027 as published by
the Presidency of Religious Affairs; unpublished years raise an error instead
of guessing.

```bash
pip install tr-isgunu    # or: npm install tr-isgunu
```

## Lisans

MIT
