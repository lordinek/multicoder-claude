"""Ortak proje deposunun son kayitlarini ozet.json'a cevirir; site uzay panosunda gosterir.
Kullanim: python ozet.py <proje_klasoru> <gosterilecek_proje_adi>
Not: ozet.json bu (public) depoya yazilir. Ozel depodan alinan metin de herkese acik olur.
Okudugu: ORTAK_NOTLAR.md icindeki '## faruk: 2026-11-29 02:40' / '## mina: ...' basliklari ve 'Ne yapildi' satiri.
"""
import json, re, subprocess, sys, pathlib, datetime, time

ROOT = pathlib.Path(__file__).parent

def notlar(klasor):
    f = pathlib.Path(klasor) / "ORTAK_NOTLAR.md"
    if not f.exists(): return []
    satirlar = f.read_text(encoding="utf-8").splitlines(); girdiler = []
    for i, s in enumerate(satirlar):
        m = re.match(r"^##\s+(faruk|mina):\s*(\d{4}-\d\d-\d\d)\s+(\d\d:\d\d)", s, re.I)
        if not m: continue
        zaman = int(datetime.datetime.strptime(m.group(2) + " " + m.group(3), "%Y-%m-%d %H:%M").timestamp())
        metin = ""
        for t in satirlar[i + 1:i + 8]:
            k = re.search(r"\*\*Ne yap[ıi]ld[ıi]:\*\*\s*(.+)", t)
            if k: metin = k.group(1); break
        if not metin: metin = s.split(":", 1)[1].strip()
        metin = re.sub(r"[`*]", "", metin)
        if len(metin) > 170: metin = metin[:167].rsplit(" ", 1)[0] + "..."
        girdiler.append({"kim": m.group(1).lower(), "t": metin, "zaman": zaman})
    return girdiler

def main():
    klasor, ad = sys.argv[1], sys.argv[2]
    g = sorted(notlar(klasor), key=lambda e: -e["zaman"])[:8]
    (ROOT / "ozet.json").write_text(json.dumps({"proje": ad, "guncelleme": int(time.time()), "girdiler": g}, ensure_ascii=False), encoding="utf-8")
    subprocess.run(["git", "-C", str(ROOT), "add", "ozet.json"]); subprocess.run(["git", "-C", str(ROOT), "commit", "-q", "-m", "ozet"])
    subprocess.run(["git", "-C", str(ROOT), "pull", "--rebase", "--autostash", "-q"]); subprocess.run(["git", "-C", str(ROOT), "push", "-q"])
    print(len(g), "kayit yazildi")

if __name__ == "__main__": main()
