'use strict';

// tr-isgunu — Türkiye resmi tatilleri ve iş günü hesabı.
// Tarihler içeride "YYYY-AA-GG" string olarak tutuluyor; Date'in saat dilimi
// sürprizleri (gece yarısı UTC'de bir önceki güne kayma) burada yaşanmasın.

// yıl: [Ramazan Bayramı 1. gün, Kurban Bayramı 1. gün]  (kaynak: Diyanet)
const DINI_BAYRAMLAR = {
  2020: ['2020-05-24', '2020-07-31'],
  2021: ['2021-05-13', '2021-07-20'],
  2022: ['2022-05-02', '2022-07-09'],
  2023: ['2023-04-21', '2023-06-28'],
  2024: ['2024-04-10', '2024-06-16'],
  2025: ['2025-03-30', '2025-06-06'],
  2026: ['2026-03-20', '2026-05-27'],
  2027: ['2027-03-09', '2027-05-16'],
};
const yillar = Object.keys(DINI_BAYRAMLAR).map(Number);
const ILK_YIL = Math.min(...yillar);
const SON_YIL = Math.max(...yillar);

const SABIT_TATILLER = [
  [1, 1, 'Yılbaşı', null],
  [4, 23, 'Ulusal Egemenlik ve Çocuk Bayramı', null],
  [5, 1, 'Emek ve Dayanışma Günü', 2009],
  [5, 19, "Atatürk'ü Anma, Gençlik ve Spor Bayramı", null],
  [7, 15, 'Demokrasi ve Milli Birlik Günü', 2017],
  [8, 30, 'Zafer Bayramı', null],
  [10, 29, 'Cumhuriyet Bayramı', null],
];

class DesteklenmeyenYil extends Error {
  constructor(mesaj) {
    super(mesaj);
    this.name = 'DesteklenmeyenYil';
  }
}

const pad = n => String(n).padStart(2, '0');

function isoGun(t) {
  if (typeof t === 'string') {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(t) || Number.isNaN(Date.parse(t + 'T00:00:00Z'))) {
      throw new RangeError(`Tarih YYYY-AA-GG olmalı: ${t}`);
    }
    return t;
  }
  if (t instanceof Date) {
    if (Number.isNaN(t.getTime())) throw new RangeError('Geçersiz Date');
    // Kullanıcının yerel takvim günü
    return `${t.getFullYear()}-${pad(t.getMonth() + 1)}-${pad(t.getDate())}`;
  }
  throw new TypeError(`tarih Date ya da 'YYYY-AA-GG' olmalı: ${t}`);
}

function gunEkle(iso, n) {
  const d = new Date(iso + 'T00:00:00Z');
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

// 0=pazartesi ... 6=pazar (Python'daki weekday() ile aynı)
const haftaGunu = iso => (new Date(iso + 'T00:00:00Z').getUTCDay() + 6) % 7;

function resmiTatiller(yil, dinBayramlari) {
  const tablo = { ...DINI_BAYRAMLAR, ...(dinBayramlari || {}) };
  if (!tablo[yil]) {
    throw new DesteklenmeyenYil(
      `${yil} için dini bayram tarihleri yok. Yerleşik veri ${ILK_YIL}-${SON_YIL} arasını kapsıyor; ` +
      'Diyanet yeni yılı yayımladığında paket güncellenecek. O zamana kadar dinBayramlari ' +
      'seçeneğiyle kendiniz verebilirsiniz.');
  }
  const liste = [];
  for (const [ay, gun, ad, baslangic] of SABIT_TATILLER) {
    if (baslangic === null || yil >= baslangic) {
      liste.push({ tarih: `${yil}-${pad(ay)}-${pad(gun)}`, ad, yarimGun: false });
    }
  }
  liste.push({ tarih: `${yil}-10-28`, ad: 'Cumhuriyet Bayramı Arifesi', yarimGun: true });

  const [ramazan, kurban] = tablo[yil].map(isoGun);
  liste.push({ tarih: gunEkle(ramazan, -1), ad: 'Ramazan Bayramı Arifesi', yarimGun: true });
  for (let i = 0; i < 3; i++) liste.push({ tarih: gunEkle(ramazan, i), ad: `Ramazan Bayramı ${i + 1}. Gün`, yarimGun: false });
  liste.push({ tarih: gunEkle(kurban, -1), ad: 'Kurban Bayramı Arifesi', yarimGun: true });
  for (let i = 0; i < 4; i++) liste.push({ tarih: gunEkle(kurban, i), ad: `Kurban Bayramı ${i + 1}. Gün`, yarimGun: false });

  return liste
    .filter(t => t.tarih.startsWith(String(yil)))
    .sort((a, b) => (a.tarih < b.tarih ? -1 : a.tarih > b.tarih ? 1 : a.yarimGun - b.yarimGun));
}

class Takvim {
  constructor({
    haftaSonu = [5, 6], yarimGunTatil = false, ekTatiller = [], ekIsGunleri = [], dinBayramlari = null,
  } = {}) {
    this.haftaSonu = new Set(haftaSonu);
    this.yarimGunTatil = yarimGunTatil;
    this.ekTatiller = new Set(ekTatiller.map(isoGun));
    this.ekIsGunleri = new Set(ekIsGunleri.map(isoGun));
    this.dinBayramlari = dinBayramlari;
    this._cache = new Map();
  }

  tatiller(yil) {
    if (!this._cache.has(yil)) {
      const liste = resmiTatiller(yil, this.dinBayramlari);
      const tam = new Set(liste.filter(t => !t.yarimGun).map(t => t.tarih));
      const yarim = new Set(liste.filter(t => t.yarimGun && !tam.has(t.tarih)).map(t => t.tarih));
      this._cache.set(yil, { liste, tam, yarim });
    }
    return this._cache.get(yil).liste;
  }

  _gunler(iso) {
    const yil = Number(iso.slice(0, 4));
    this.tatiller(yil);
    return this._cache.get(yil);
  }

  tatilMi(tarih) {
    const iso = isoGun(tarih);
    if (this.ekTatiller.has(iso)) return true;
    const { tam, yarim } = this._gunler(iso);
    return tam.has(iso) || (this.yarimGunTatil && yarim.has(iso));
  }

  yarimGunMu(tarih) {
    const iso = isoGun(tarih);
    return this._gunler(iso).yarim.has(iso);
  }

  isGunuMu(tarih) {
    const iso = isoGun(tarih);
    if (this.ekIsGunleri.has(iso)) return true;
    return !this.haftaSonu.has(haftaGunu(iso)) && !this.tatilMi(iso);
  }

  isGunuEkle(tarih, gun) {
    let iso = isoGun(tarih);
    if (gun === 0) return this.sonrakiIsGunu(iso, { dahil: true });
    const adim = gun > 0 ? 1 : -1;
    let kalan = Math.abs(gun);
    while (kalan) {
      iso = gunEkle(iso, adim);
      if (this.isGunuMu(iso)) kalan--;
    }
    return iso;
  }

  sonrakiIsGunu(tarih, { dahil = false } = {}) {
    let iso = isoGun(tarih);
    if (!dahil) iso = gunEkle(iso, 1);
    while (!this.isGunuMu(iso)) iso = gunEkle(iso, 1);
    return iso;
  }

  oncekiIsGunu(tarih, { dahil = false } = {}) {
    let iso = isoGun(tarih);
    if (!dahil) iso = gunEkle(iso, -1);
    while (!this.isGunuMu(iso)) iso = gunEkle(iso, -1);
    return iso;
  }

  // İki uç dahil
  isGunuSay(baslangic, bitis) {
    let a = isoGun(baslangic);
    const b = isoGun(bitis);
    let n = 0;
    while (a <= b) {
      if (this.isGunuMu(a)) n++;
      a = gunEkle(a, 1);
    }
    return n;
  }

  isGunleri(baslangic, bitis) {
    const sonuc = [];
    let a = isoGun(baslangic);
    const b = isoGun(bitis);
    while (a <= b) {
      if (this.isGunuMu(a)) sonuc.push(a);
      a = gunEkle(a, 1);
    }
    return sonuc;
  }
}

const varsayilan = new Takvim();

module.exports = {
  Takvim,
  DesteklenmeyenYil,
  resmiTatiller,
  ILK_YIL,
  SON_YIL,
  DINI_BAYRAMLAR,
  tatilMi: t => varsayilan.tatilMi(t),
  isGunuMu: t => varsayilan.isGunuMu(t),
  isGunuEkle: (t, n) => varsayilan.isGunuEkle(t, n),
  isGunuSay: (a, b) => varsayilan.isGunuSay(a, b),
  sonrakiIsGunu: (t, s) => varsayilan.sonrakiIsGunu(t, s),
  oncekiIsGunu: (t, s) => varsayilan.oncekiIsGunu(t, s),
};
