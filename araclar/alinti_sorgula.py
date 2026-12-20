#!/usr/bin/env python3
"""
umran-kulliyati — Terminalden etiketli, kaynaklı alıntı sorgulama aracı.

Kullanım örnekleri:
    python araclar/alinti_sorgula.py --rastgele
    python araclar/alinti_sorgula.py --yazar "İbn Haldun"
    python araclar/alinti_sorgula.py --etiket iktidar
    python araclar/alinti_sorgula.py --ara "anlam"
    python araclar/alinti_sorgula.py --tur dogrudan_ceviri --limit 5
    python araclar/alinti_sorgula.py --etiketler
    python araclar/alinti_sorgula.py --istatistik
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path
from typing import Any

# Windows terminallerinde UTF-8 çıktıyı garanti altına al
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

VARSAYILAN_VERI_YOLU = Path(__file__).resolve().parent.parent / "veri" / "alintilar.json"

TUR_ETIKETLERI = {
    "dogrudan_ceviri": "Doğrudan Çeviri",
    "kavramsal_aktarim": "Kavramsal Aktarım",
    "kavramsal_ozet": "Kavramsal Özet",
}


def turkce_kucult(metin: str) -> str:
    """Türkçe karakterleri (İ/I) doğru biçimde küçük harfe çevirir."""
    return metin.replace("İ", "i").replace("I", "ı").lower()


def alintilari_yukle(yol: Path) -> list[dict[str, Any]]:
    if not yol.exists():
        print(f"Hata: Veri dosyası bulunamadı -> {yol}", file=sys.stderr)
        sys.exit(1)
    with yol.open("r", encoding="utf-8") as f:
        veri = json.load(f)
    if not isinstance(veri, list):
        print("Hata: alintilar.json bir JSON dizisi olmalıdır.", file=sys.stderr)
        sys.exit(1)
    return veri


def alinti_bicimlendir(kayit: dict[str, Any], not_goster: bool = True) -> str:
    tur_adi = TUR_ETIKETLERI.get(kayit.get("tur", ""), kayit.get("tur", ""))
    etiketler = ", ".join(f"#{e}" for e in kayit.get("etiketler", []))
    yil = kayit.get("yil", "")
    yil_str = f" ({yil})" if yil else ""

    satirlar = [
        f'"{kayit["metin"]}"',
        f"— {kayit['yazar']}, {kayit['eser']}{yil_str}  [{tur_adi}]",
    ]
    if etiketler:
        satirlar.append(f"  Etiketler: {etiketler}  |  ID: {kayit['id']}")
    if not_goster and kayit.get("not"):
        satirlar.append(f"  Not: {kayit['not']}")
    return "\n".join(satirlar)


def filtrele(
    alintilar: list[dict[str, Any]],
    yazar: str | None = None,
    etiket: str | None = None,
    tur: str | None = None,
    ara: str | None = None,
    alinti_id: str | None = None,
) -> list[dict[str, Any]]:
    sonuc = alintilar

    if alinti_id:
        hedef = turkce_kucult(alinti_id)
        sonuc = [a for a in sonuc if turkce_kucult(a.get("id", "")) == hedef]

    if yazar:
        hedef = turkce_kucult(yazar)
        sonuc = [a for a in sonuc if hedef in turkce_kucult(a.get("yazar", ""))]

    if etiket:
        hedef = turkce_kucult(etiket)
        sonuc = [
            a
            for a in sonuc
            if any(hedef in turkce_kucult(e) for e in a.get("etiketler", []))
        ]

    if tur:
        sonuc = [a for a in sonuc if a.get("tur") == tur]

    if ara:
        hedef = turkce_kucult(ara)
        sonuc = [
            a
            for a in sonuc
            if hedef in turkce_kucult(a.get("metin", ""))
            or hedef in turkce_kucult(a.get("eser", ""))
            or hedef in turkce_kucult(a.get("yazar", ""))
            or hedef in turkce_kucult(a.get("not", ""))
        ]

    return sonuc


def istatistik_yazdir(alintilar: list[dict[str, Any]]) -> None:
    yazarlar = Counter(a.get("yazar", "Bilinmiyor") for a in alintilar)
    turler = Counter(a.get("tur", "belirsiz") for a in alintilar)
    etiketler = Counter(e for a in alintilar for e in a.get("etiketler", []))

    print("umran-kulliyati — Alıntı Havuzu İstatistikleri")
    print("=" * 48)
    print(f"Toplam alıntı sayısı : {len(alintilar)}")
    print(f"Farklı yazar sayısı  : {len(yazarlar)}")
    print(f"Farklı etiket sayısı : {len(etiketler)}")
    print("\nTür Dağılımı:")
    for tur_kodu, sayi in turler.most_common():
        print(f"  - {TUR_ETIKETLERI.get(tur_kodu, tur_kodu):20s}: {sayi}")
    print("\nEn Çok Geçen 10 Etiket:")
    for et, sayi in etiketler.most_common(10):
        print(f"  - #{et:22s}: {sayi}")
    print("\nEn Çok Alıntılanan 10 Düşünür:")
    for yz, sayi in yazarlar.most_common(10):
        print(f"  - {yz:25s}: {sayi}")


def arguman_ayristirici() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="alinti_sorgula",
        description="umran-kulliyati — Doğrulanmış ve etiketli sosyoloji alıntıları sorgulama aracı",
    )
    parser.add_argument("--veri", type=Path, default=VARSAYILAN_VERI_YOLU, help="alintilar.json dosya yolu")
    parser.add_argument("--id", dest="alinti_id", help="Belirli bir alıntı ID'si ile getir")
    parser.add_argument("-y", "--yazar", help="Yazar adına göre filtrele (kısmi eşleşme destekler)")
    parser.add_argument("-e", "--etiket", help="Etikete göre filtrele (ör. umran, iktidar, sosyoloji-101)")
    parser.add_argument(
        "-t",
        "--tur",
        choices=["dogrudan_ceviri", "kavramsal_aktarim", "kavramsal_ozet"],
        help="Alıntı türüne göre filtrele",
    )
    parser.add_argument("-a", "--ara", help="Metin, eser, yazar veya not içinde anahtar kelime ara")
    parser.add_argument("-r", "--rastgele", action="store_true", help="Filtrelenmiş sonuçlardan rastgele bir alıntı seç")
    parser.add_argument("-n", "--limit", type=int, default=0, help="Gösterilecek en fazla kayıt sayısı (0 = tümü)")
    parser.add_argument("--notsuz", action="store_true", help="Kaynak/doğruluk notlarını gizle")
    parser.add_argument("--json", dest="json_cikti", action="store_true", help="Sonuçları ham JSON olarak yazdır")
    parser.add_argument("--etiketler", action="store_true", help="Tüm etiketleri kullanım sayılarıyla listele")
    parser.add_argument("--yazarlar", action="store_true", help="Tüm yazarları listele")
    parser.add_argument("--istatistik", action="store_true", help="Alıntı havuzu özet istatistiklerini göster")
    return parser


def main() -> int:
    parser = arguman_ayristirici()
    args = parser.parse_args()
    alintilar = alintilari_yukle(args.veri)

    if args.istatistik:
        istatistik_yazdir(alintilar)
        return 0

    if args.etiketler:
        sayac = Counter(e for a in alintilar for e in a.get("etiketler", []))
        for et, sayi in sorted(sayac.items(), key=lambda x: (-x[1], x[0])):
            print(f"#{et} ({sayi})")
        return 0

    if args.yazarlar:
        sayac = Counter(a.get("yazar", "") for a in alintilar)
        for yz, sayi in sorted(sayac.items(), key=lambda x: (-x[1], x[0])):
            print(f"{yz} ({sayi})")
        return 0

    sonuclar = filtrele(
        alintilar,
        yazar=args.yazar,
        etiket=args.etiket,
        tur=args.tur,
        ara=args.ara,
        alinti_id=args.alinti_id,
    )

    if not sonuclar:
        print("Eşleşen alıntı bulunamadı.", file=sys.stderr)
        return 1

    if args.rastgele or not any([args.yazar, args.etiket, args.tur, args.ara, args.alinti_id, args.limit]):
        if args.rastgele or not any([args.yazar, args.etiket, args.tur, args.ara, args.alinti_id]):
            sonuclar = [random.choice(sonuclar)]

    if args.limit and args.limit > 0:
        sonuclar = sonuclar[: args.limit]

    if args.json_cikti:
        print(json.dumps(sonuclar, ensure_ascii=False, indent=2))
        return 0

    ayirac = "\n" + "-" * 60 + "\n"
    print(ayirac.join(alinti_bicimlendir(k, not_goster=not args.notsuz) for k in sonuclar))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
