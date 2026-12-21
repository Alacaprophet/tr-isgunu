'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const g = require('..');

test('2026 tatilleri', () => {
  const t = g.resmiTatiller(2026);
  assert.equal(t.length, 17);
  assert.deepEqual(t[1], { tarih: '2026-03-19', ad: 'Ramazan Bayramı Arifesi', yarimGun: true });
  assert.deepEqual(t.at(-1), { tarih: '2026-10-29', ad: 'Cumhuriyet Bayramı', yarimGun: false });
});

test('üst üste binen tatiller', () => {
  const ayni = g.resmiTatiller(2027).filter(t => t.tarih === '2027-05-19').map(t => t.ad).sort();
  assert.deepEqual(ayni, ["Atatürk'ü Anma, Gençlik ve Spor Bayramı", 'Kurban Bayramı 4. Gün']);
});

test('tatil ve iş günü', () => {
  assert.ok(g.tatilMi('2026-10-29'));
  assert.equal(g.isGunuMu('2026-10-29'), false);
  assert.ok(g.isGunuMu('2026-10-28'));               // yarım gün
  assert.ok(g.tatilMi('2025-04-01'));
  assert.ok(g.isGunuMu('2026-12-21'));
  assert.equal(g.isGunuMu('2026-12-20'), false);
  assert.equal(g.isGunuMu(new Date(2026, 9, 29, 23, 59)), false);
});

test('iş günü ekleme', () => {
  assert.equal(g.isGunuEkle('2026-03-18', 2), '2026-03-23');
  assert.equal(g.isGunuEkle('2026-12-18', 1), '2026-12-21');
  assert.equal(g.isGunuEkle('2026-12-21', -1), '2026-12-18');
  assert.equal(g.isGunuEkle('2026-05-26', 1), '2026-06-01');
  assert.equal(g.isGunuEkle('2026-12-19', 0), '2026-12-21');
  assert.equal(g.sonrakiIsGunu('2026-03-19'), '2026-03-23');
  assert.equal(g.oncekiIsGunu('2026-12-20', { dahil: true }), '2026-12-18');
});

test('iş günü sayma', () => {
  assert.equal(g.isGunuSay('2026-12-21', '2026-12-25'), 5);
  assert.equal(g.isGunuSay('2026-12-25', '2026-12-21'), 0);
  assert.equal(g.isGunuSay('2026-03-16', '2026-03-22'), 4);
});

test('ayarlar', () => {
  const t = new g.Takvim({ haftaSonu: [6], ekTatiller: ['2026-12-31'], ekIsGunleri: ['2026-12-27'] });
  assert.ok(t.isGunuMu('2026-12-19'));       // cumartesi çalışılıyor
  assert.ok(t.isGunuMu('2026-12-27'));       // pazar ama ek iş günü
  assert.equal(t.isGunuMu('2026-12-31'), false);
  const y = new g.Takvim({ yarimGunTatil: true });
  assert.equal(y.isGunuMu('2026-10-28'), false);
  assert.ok(y.yarimGunMu('2026-03-19'));
});

test('desteklenmeyen yıl ve hatalı girdi', () => {
  assert.throws(() => g.isGunuMu('2028-03-01'), g.DesteklenmeyenYil);
  const t = new g.Takvim({ dinBayramlari: { 2028: ['2028-02-26', '2028-05-05'] } });
  assert.equal(t.isGunuMu('2028-02-28'), false);
  assert.throws(() => g.isGunuMu('29.10.2026'), RangeError);
  assert.throws(() => g.isGunuMu(20261029), TypeError);
});
