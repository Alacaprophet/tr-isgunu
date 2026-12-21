import datetime as dt

import pytest

from tr_isgunu import (
    DesteklenmeyenYil, Takvim, is_gunu_ekle, is_gunu_mu, is_gunu_say,
    onceki_is_gunu, resmi_tatiller, sonraki_is_gunu, tatil_mi,
)
from tr_isgunu.veri import DINI_BAYRAMLAR

D = dt.date


def test_2026_tatil_listesi():
    t = resmi_tatiller(2026)
    assert [(x.tarih, x.ad, x.yarim_gun) for x in t] == [
        (D(2026, 1, 1), "Yılbaşı", False),
        (D(2026, 3, 19), "Ramazan Bayramı Arifesi", True),
        (D(2026, 3, 20), "Ramazan Bayramı 1. Gün", False),
        (D(2026, 3, 21), "Ramazan Bayramı 2. Gün", False),
        (D(2026, 3, 22), "Ramazan Bayramı 3. Gün", False),
        (D(2026, 4, 23), "Ulusal Egemenlik ve Çocuk Bayramı", False),
        (D(2026, 5, 1), "Emek ve Dayanışma Günü", False),
        (D(2026, 5, 19), "Atatürk'ü Anma, Gençlik ve Spor Bayramı", False),
        (D(2026, 5, 26), "Kurban Bayramı Arifesi", True),
        (D(2026, 5, 27), "Kurban Bayramı 1. Gün", False),
        (D(2026, 5, 28), "Kurban Bayramı 2. Gün", False),
        (D(2026, 5, 29), "Kurban Bayramı 3. Gün", False),
        (D(2026, 5, 30), "Kurban Bayramı 4. Gün", False),
        (D(2026, 7, 15), "Demokrasi ve Milli Birlik Günü", False),
        (D(2026, 8, 30), "Zafer Bayramı", False),
        (D(2026, 10, 28), "Cumhuriyet Bayramı Arifesi", True),
        (D(2026, 10, 29), "Cumhuriyet Bayramı", False),
    ]


def test_ust_uste_binen_tatiller():
    # 2027'de Kurban Bayramı'nın 4. günü 19 Mayıs'a denk geliyor
    gunler = [t for t in resmi_tatiller(2027) if t.tarih == D(2027, 5, 19)]
    assert {t.ad for t in gunler} == {"Kurban Bayramı 4. Gün", "Atatürk'ü Anma, Gençlik ve Spor Bayramı"}


@pytest.mark.parametrize("yil, ramazan, kurban", [
    (2024, D(2024, 4, 10), D(2024, 6, 16)),
    (2025, D(2025, 3, 30), D(2025, 6, 6)),
    (2027, D(2027, 3, 9), D(2027, 5, 16)),
])
def test_dini_bayram_tarihleri(yil, ramazan, kurban):
    assert DINI_BAYRAMLAR[yil] == (ramazan, kurban)


def test_dini_bayramlar_mantikli():
    # Hicri takvim her yıl ~10-12 gün geri kayar. 1 Şevval -> 10 Zilhicce:
    # iki ay (29 ya da 30 gün) + 9 gün = 67-69 gün
    yillar = sorted(DINI_BAYRAMLAR)
    for y in yillar:
        r, k = DINI_BAYRAMLAR[y]
        assert r.year == y and k.year == y
        assert 67 <= (k - r).days <= 69, y
    for a, b in zip(yillar, yillar[1:]):
        fark = (DINI_BAYRAMLAR[a][0] - DINI_BAYRAMLAR[b][0].replace(year=a)).days
        assert 9 <= fark <= 13, (a, b, fark)


def test_tatil_mi_ve_is_gunu_mu():
    assert tatil_mi("2026-10-29")
    assert not is_gunu_mu("2026-10-29")
    assert tatil_mi(D(2025, 4, 1))             # Ramazan Bayramı 3. gün
    assert is_gunu_mu("2026-12-21")            # sıradan pazartesi
    assert not is_gunu_mu("2026-12-20")        # pazar
    assert not tatil_mi("2026-12-20")          # pazar ama resmi tatil değil


def test_yarim_gunler():
    assert is_gunu_mu("2026-10-28")
    assert not tatil_mi("2026-10-28")
    t = Takvim(yarim_gun_tatil=True)
    assert t.tatil_mi("2026-10-28") and not t.is_gunu_mu("2026-10-28")
    assert t.yarim_gun_mu("2026-03-19")
    assert not t.yarim_gun_mu("2026-03-20")


def test_is_gunu_ekle():
    assert is_gunu_ekle("2026-03-18", 2) == D(2026, 3, 23)
    assert is_gunu_ekle("2026-12-18", 1) == D(2026, 12, 21)    # cuma + 1 = pazartesi
    assert is_gunu_ekle("2026-12-21", -1) == D(2026, 12, 18)
    assert is_gunu_ekle("2026-05-25", 1) == D(2026, 5, 26)     # arefe iş günü
    assert is_gunu_ekle("2026-05-26", 1) == D(2026, 6, 1)      # bayram + hafta sonu
    assert is_gunu_ekle("2026-12-19", 0) == D(2026, 12, 21)    # cumartesi -> pazartesi
    assert is_gunu_ekle("2026-12-21", 0) == D(2026, 12, 21)


def test_ekle_ve_geri_al_tutarli():
    t = Takvim()
    gun = D(2024, 1, 2)
    while gun.year < 2027:
        if t.is_gunu_mu(gun):
            for n in (1, 5, 22):
                assert t.is_gunu_ekle(t.is_gunu_ekle(gun, n), -n) == gun
        gun += dt.timedelta(days=7)


def test_sonraki_onceki():
    assert sonraki_is_gunu("2026-03-19") == D(2026, 3, 23)
    assert onceki_is_gunu("2026-03-23") == D(2026, 3, 19)
    assert sonraki_is_gunu("2026-12-21", dahil=True) == D(2026, 12, 21)
    assert onceki_is_gunu("2026-12-20", dahil=True) == D(2026, 12, 18)


def test_is_gunu_say():
    assert is_gunu_say("2026-12-21", "2026-12-25") == 5
    assert is_gunu_say("2026-12-25", "2026-12-21") == 0
    assert is_gunu_say("2026-03-16", "2026-03-22") == 4   # 20 Mart bayram, hafta sonu
    # 2026: 365 gün - 104 hafta sonu - hafta içine düşen tam gün tatiller
    tam_hafta_ici = {t.tarih for t in resmi_tatiller(2026) if not t.yarim_gun and t.tarih.weekday() < 5}
    assert is_gunu_say("2026-01-01", "2026-12-31") == 365 - 104 - len(tam_hafta_ici)


def test_cumartesi_calisan_isyeri():
    t = Takvim(hafta_sonu={6})
    assert t.is_gunu_mu("2026-12-19")
    assert t.is_gunu_ekle("2026-12-18", 1) == D(2026, 12, 19)


def test_ek_tatil_ve_ek_is_gunu():
    t = Takvim(ek_tatiller=["2026-12-31"], ek_is_gunleri=["2026-12-19"])
    assert not t.is_gunu_mu("2026-12-31")
    assert t.is_gunu_mu("2026-12-19")


def test_desteklenmeyen_yil():
    with pytest.raises(DesteklenmeyenYil):
        is_gunu_mu("2028-03-01")
    t = Takvim(dini_bayramlar={2028: ("2028-02-26", "2028-05-05")})
    assert not t.is_gunu_mu("2028-02-28")      # verilen Ramazan 3. günü
    assert t.tatiller(2028)[0].ad == "Yılbaşı"


def test_datetime_ve_hatali_girdi():
    assert not is_gunu_mu(dt.datetime(2026, 10, 29, 9, 30))
    with pytest.raises(TypeError):
        is_gunu_mu(20261029)
    with pytest.raises(ValueError):
        is_gunu_mu("29.10.2026")
