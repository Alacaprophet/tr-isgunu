# Katkı rehberi

```bash
cd python && pip install -e . pytest && pytest
cd js && npm test
python scripts/parity.py
```

## Yeni yılın bayram tarihlerini eklemek

Diyanet İşleri Başkanlığı Dini Günler Takvimi'ni yayımladığında:

1. `python/src/tr_isgunu/veri.py` içindeki `DINI_BAYRAMLAR` tablosuna yılı ekleyin
   (Ramazan Bayramı 1. gün, Kurban Bayramı 1. gün).
2. Aynısını `js/index.js` içindeki `DINI_BAYRAMLAR`'a ekleyin.
3. `pytest` ve `python scripts/parity.py` çalıştırın. `test_dini_bayramlar_mantikli`
   testi hicri takvim kaymasına aykırı bir tarih girerseniz uyarır.
4. PR açıklamasına Diyanet kaynağının linkini ekleyin. Haber sitesi tek başına yeterli değil.

## Diğer

- Python ve JS aynı davranmalı.
- Bağımlılık eklemeyin.
- Tahmini (hesaplanmış) bayram tarihi eklemeyin; sadece Diyanet'in yayımladıklarını.
