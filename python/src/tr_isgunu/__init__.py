"""Türkiye resmi tatilleri ve iş günü hesabı.

    >>> from tr_isgunu import is_gunu_mu, is_gunu_ekle
    >>> is_gunu_mu("2026-10-29")          # Cumhuriyet Bayramı
    False
    >>> is_gunu_ekle("2026-03-18", 2)     # 19 Mart arefe (yarım gün), sonra bayram + hafta sonu
    datetime.date(2026, 3, 23)
"""

from .takvim import DesteklenmeyenYil, Takvim, Tatil, resmi_tatiller
from .veri import ILK_YIL, SON_YIL

__version__ = "0.1.0"

__all__ = [
    "Takvim", "Tatil", "DesteklenmeyenYil", "resmi_tatiller",
    "tatil_mi", "is_gunu_mu", "is_gunu_ekle", "is_gunu_say",
    "sonraki_is_gunu", "onceki_is_gunu", "ILK_YIL", "SON_YIL",
]

_varsayilan = Takvim()

tatil_mi = _varsayilan.tatil_mi
is_gunu_mu = _varsayilan.is_gunu_mu
is_gunu_ekle = _varsayilan.is_gunu_ekle
is_gunu_say = _varsayilan.is_gunu_say
sonraki_is_gunu = _varsayilan.sonraki_is_gunu
onceki_is_gunu = _varsayilan.onceki_is_gunu
