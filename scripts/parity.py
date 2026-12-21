"""Python ve JS sürümleri her gün için aynı cevabı veriyor mu?

    python scripts/parity.py
"""

import datetime as dt
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "python", "src"))

from tr_isgunu import ILK_YIL, SON_YIL, Takvim, resmi_tatiller  # noqa: E402

JS = r"""
const g = require(process.argv[1]);
const { gunler } = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const t1 = new g.Takvim(), t2 = new g.Takvim({ yarimGunTatil: true, haftaSonu: [6] });
const out = {
  tatiller: Object.fromEntries([...Array(g.SON_YIL - g.ILK_YIL + 1).keys()].map(i => {
    const y = g.ILK_YIL + i;
    return [y, g.resmiTatiller(y).map(t => [t.tarih, t.ad, t.yarimGun])];
  })),
  gunler: gunler.map(d => [t1.isGunuMu(d), t2.isGunuMu(d), t1.isGunuEkle(d, 3), t1.isGunuEkle(d, -2)]),
};
process.stdout.write(JSON.stringify(out));
"""


def main():
    gunler = []
    d = dt.date(ILK_YIL, 1, 1)
    # Son yılın sonunda ileri ekleme bir sonraki (desteklenmeyen) yıla taşabilir
    while d <= dt.date(SON_YIL, 12, 20):
        gunler.append(d)
        d += dt.timedelta(days=1)
    # Baştaki geri ekleme de önceki yıla taşmasın
    gunler = [g for g in gunler if g >= dt.date(ILK_YIL, 1, 10)]

    t1, t2 = Takvim(), Takvim(yarim_gun_tatil=True, hafta_sonu={6})
    py = {
        "tatiller": {str(y): [[t.tarih.isoformat(), t.ad, t.yarim_gun] for t in resmi_tatiller(y)]
                     for y in range(ILK_YIL, SON_YIL + 1)},
        "gunler": [[t1.is_gunu_mu(g), t2.is_gunu_mu(g), t1.is_gunu_ekle(g, 3).isoformat(),
                    t1.is_gunu_ekle(g, -2).isoformat()] for g in gunler],
    }
    res = subprocess.run(["node", "-e", JS, os.path.join(ROOT, "js")],
                         input=json.dumps({"gunler": [g.isoformat() for g in gunler]}),
                         capture_output=True, text=True, check=True)
    js = json.loads(res.stdout)

    fark = 0
    if py["tatiller"] != js["tatiller"]:
        print("tatil listeleri farklı")
        fark += 1
    for g, a, b in zip(gunler, py["gunler"], js["gunler"]):
        if a != b:
            fark += 1
            if fark < 10:
                print("  %s py=%s js=%s" % (g, a, b))
    print("%d gün denendi, %d fark" % (len(gunler), fark))
    return 1 if fark else 0


if __name__ == "__main__":
    sys.exit(main())
