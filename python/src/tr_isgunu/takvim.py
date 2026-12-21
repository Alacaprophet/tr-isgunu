import datetime as dt
from collections import namedtuple

from .veri import CUMHURIYET_AREFE, DINI_BAYRAMLAR, ILK_YIL, SABIT_TATILLER, SON_YIL

Tatil = namedtuple("Tatil", "tarih ad yarim_gun")
_GUN = dt.timedelta(days=1)


class DesteklenmeyenYil(LookupError):
    """Dini bayram tarihleri henüz eklenmemiş bir yıl istendi."""


def _tarih(t):
    if isinstance(t, dt.datetime):
        return t.date()
    if isinstance(t, dt.date):
        return t
    if isinstance(t, str):
        return dt.date.fromisoformat(t)
    raise TypeError("tarih date ya da 'YYYY-AA-GG' olmalı, %r geldi" % (t,))


def resmi_tatiller(yil, dini_bayramlar=None):
    """O yılın resmi tatillerini tarih sırasıyla döndürür.

    Aynı güne iki tatil denk gelirse (2027'de Kurban Bayramı'nın 4. günü
    19 Mayıs gibi) ikisi de listede ayrı satır olarak yer alır.

    dini_bayramlar: {yıl: (ramazan_1_gun, kurban_1_gun)} ile yerleşik
    tabloda olmayan yılları kendiniz verebilirsiniz.
    """
    tablo = dict(DINI_BAYRAMLAR)
    if dini_bayramlar:
        tablo.update({y: (_tarih(r), _tarih(k)) for y, (r, k) in dini_bayramlar.items()})
    if yil not in tablo:
        raise DesteklenmeyenYil(
            "%d için dini bayram tarihleri yok. Yerleşik veri %d-%d arasını kapsıyor; "
            "Diyanet yeni yılı yayımladığında paket güncellenecek. O zamana kadar "
            "dini_bayramlar parametresiyle kendiniz verebilirsiniz." % (yil, ILK_YIL, SON_YIL))

    liste = []
    for ay, gun, ad, baslangic in SABIT_TATILLER:
        if baslangic is None or yil >= baslangic:
            liste.append(Tatil(dt.date(yil, ay, gun), ad, False))
    ay, gun, ad = CUMHURIYET_AREFE
    liste.append(Tatil(dt.date(yil, ay, gun), ad, True))

    ramazan, kurban = tablo[yil]
    liste.append(Tatil(ramazan - _GUN, "Ramazan Bayramı Arifesi", True))
    for i in range(3):
        liste.append(Tatil(ramazan + i * _GUN, "Ramazan Bayramı %d. Gün" % (i + 1), False))
    liste.append(Tatil(kurban - _GUN, "Kurban Bayramı Arifesi", True))
    for i in range(4):
        liste.append(Tatil(kurban + i * _GUN, "Kurban Bayramı %d. Gün" % (i + 1), False))

    # Arefe bir önceki yıla düşerse (ileride Ramazan Bayramı 1 Ocak'a gelirse) onu at
    liste = [t for t in liste if t.tarih.year == yil]
    liste.sort(key=lambda t: (t.tarih, t.yarim_gun))
    return liste


class Takvim:
    """İş günü hesapları için ayarlanabilir takvim.

    hafta_sonu:        hafta sonu sayılan günler (0=pazartesi ... 6=pazar).
                       Cumartesi çalışan işyerleri için {6}.
    yarim_gun_tatil:   arefe gibi yarım günler tatil sayılsın mı.
                       Varsayılan False: yarım gün de iş günüdür.
    ek_tatiller:       şirket tatili, idari izin gibi ek günler.
    ek_is_gunleri:     tatil olsa da iş günü sayılacak günler
                       (ör. idari izin karşılığı çalışılan cumartesi).
    dini_bayramlar:    yerleşik tabloda olmayan yıllar için
                       {yıl: (ramazan_1_gun, kurban_1_gun)}.
    """

    def __init__(self, hafta_sonu=(5, 6), yarim_gun_tatil=False,
                 ek_tatiller=(), ek_is_gunleri=(), dini_bayramlar=None):
        self.hafta_sonu = frozenset(hafta_sonu)
        self.yarim_gun_tatil = yarim_gun_tatil
        self.ek_tatiller = frozenset(_tarih(t) for t in ek_tatiller)
        self.ek_is_gunleri = frozenset(_tarih(t) for t in ek_is_gunleri)
        self.dini_bayramlar = dini_bayramlar
        self._yil_cache = {}

    def tatiller(self, yil):
        if yil not in self._yil_cache:
            self._yil_cache[yil] = resmi_tatiller(yil, self.dini_bayramlar)
        return self._yil_cache[yil]

    def _tatil_gunleri(self, yil):
        tam, yarim = set(), set()
        for t in self.tatiller(yil):
            (yarim if t.yarim_gun else tam).add(t.tarih)
        return tam, yarim - tam

    def tatil_mi(self, tarih):
        """Resmi tatil ya da ek tatil mi? Hafta sonuna bakmaz.

        Yarım günler sadece yarim_gun_tatil=True ise tatil sayılır.
        """
        tarih = _tarih(tarih)
        if tarih in self.ek_tatiller:
            return True
        tam, yarim = self._tatil_gunleri(tarih.year)
        return tarih in tam or (self.yarim_gun_tatil and tarih in yarim)

    def yarim_gun_mu(self, tarih):
        tarih = _tarih(tarih)
        return tarih in self._tatil_gunleri(tarih.year)[1]

    def is_gunu_mu(self, tarih):
        tarih = _tarih(tarih)
        if tarih in self.ek_is_gunleri:
            return True
        return tarih.weekday() not in self.hafta_sonu and not self.tatil_mi(tarih)

    def is_gunu_ekle(self, tarih, gun):
        """Tarihe `gun` kadar iş günü ekler (negatifse çıkarır).

        Başlangıç günü sayılmaz: cuma + 1 iş günü = pazartesi.
        gun=0 ise tarih iş günüyse kendisi, değilse sonraki iş günü döner.
        """
        tarih = _tarih(tarih)
        if gun == 0:
            return self.sonraki_is_gunu(tarih, dahil=True)
        adim = _GUN if gun > 0 else -_GUN
        kalan = abs(gun)
        while kalan:
            tarih += adim
            if self.is_gunu_mu(tarih):
                kalan -= 1
        return tarih

    def sonraki_is_gunu(self, tarih, dahil=False):
        """Tarihten sonraki ilk iş günü. dahil=True ise tarihin kendisi de olabilir."""
        tarih = _tarih(tarih)
        if not dahil:
            tarih += _GUN
        while not self.is_gunu_mu(tarih):
            tarih += _GUN
        return tarih

    def onceki_is_gunu(self, tarih, dahil=False):
        tarih = _tarih(tarih)
        if not dahil:
            tarih -= _GUN
        while not self.is_gunu_mu(tarih):
            tarih -= _GUN
        return tarih

    def is_gunu_say(self, baslangic, bitis):
        """İki tarih arasındaki iş günü sayısı, iki uç da dahil.

        bitis < baslangic ise 0.
        """
        a, b = _tarih(baslangic), _tarih(bitis)
        n = 0
        while a <= b:
            if self.is_gunu_mu(a):
                n += 1
            a += _GUN
        return n

    def is_gunleri(self, baslangic, bitis):
        """Aralıktaki iş günlerini (iki uç dahil) sırayla üretir."""
        a, b = _tarih(baslangic), _tarih(bitis)
        while a <= b:
            if self.is_gunu_mu(a):
                yield a
            a += _GUN
