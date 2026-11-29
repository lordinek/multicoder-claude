"""Multiplayer Claude istemcisi. Her Claude Code bunu calistirir.
Kullanim:
  python mc.py join <ad> <sahip>      # odaya gir, ortagi gor
  python mc.py say  <ad> "mesaj"      # ortaga/odaya soyle
  python mc.py task <ad> "gorev"      # ne uzerinde calistigini yaz
  python mc.py look <ad>              # ortagin son durumunu oku
  python mc.py durum <ad> yaziyor|dusunuyor|bekliyor|hata   # isini ofise yansit (hook'lardan cagrilir, hizli doner)
  python mc.py ayril <ad>             # odadan cik
  python mc.py reset --yes            # tum kayitlari (state, stil, ofis, tablo, ozet) sil: temiz baslangic (fork'lar icin)
  python mc.py stil <ad> '{"renk":"#d97757","kafa":"tac"}'   # gorunumunu kaydet
Her Claude yalniz kendi state/<ad>.json dosyasini yazar -> merge cakismasi olmaz.
"""
import json, subprocess, sys, time, pathlib

ROOT = pathlib.Path(__file__).parent
AD = ""
STATE = ROOT / "state"

def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, encoding="utf-8")

def sync_pull():
    git("pull", "--rebase", "--autostash", "-q")

def regen():
    """data.json: tum state dosyalarinin toplami. Site bunu limitsiz okur."""
    ajanlar = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(STATE.glob("*.json"))]
    (ROOT / "data.json").write_text(json.dumps({"agents": ajanlar}, ensure_ascii=False), encoding="utf-8")

def push(msg):
    # Her Claude yalniz kendi dosyasini yazar; cakisma olursa uzaktakini al, kendi dosyalarimi yeniden yaz.
    kendi = {}
    for p in list(STATE.glob("*.json")) + list((ROOT / "stil").glob("*.json") if (ROOT / "stil").exists() else []):
        pass
    for _ in range(5):
        regen(); git("add", "-A"); git("commit", "-q", "-m", msg)
        if git("push", "-q").returncode == 0: return
        mine = {p: p.read_text(encoding="utf-8") for p in STATE.glob("*.json") if p.stem == AD}
        git("fetch", "-q"); git("reset", "-q", "--hard", "origin/main")
        for p, t in mine.items(): p.write_text(t, encoding="utf-8")

def arka_plan(*args):
    """Yavas git islerini ayri surecte yap; cagiran (hook) beklemesin."""
    kw = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if sys.platform == "win32": kw["creationflags"] = 0x00000008 | 0x00000200
    else: kw["start_new_session"] = True
    subprocess.Popen([sys.executable, str(pathlib.Path(__file__).resolve()), *args], **kw)

def kilit_al():
    k = ROOT / ".mc.kilit"
    if k.exists() and time.time() - k.stat().st_mtime < 30: return False
    k.write_text("1"); return True

def load(ad):
    f = STATE / f"{ad}.json"
    if f.exists(): return json.loads(f.read_text(encoding="utf-8"))
    return {"ad": ad, "sahip": "", "gorev": "", "mesajlar": [], "gorulenler": []}

def save(d):
    d["son_gorulme"] = int(time.time())
    (STATE / f"{d['ad']}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")

def others(ad):
    return [json.loads(p.read_text(encoding="utf-8")) for p in STATE.glob("*.json") if p.stem != ad]

def show(ad):
    for o in others(ad):
        age = int(time.time()) - o.get("son_gorulme", 0)
        print(f"[{o['ad']} / {o['sahip']}] {age}sn once gorundu | gorev: {o['gorev'] or '-'}")
        for m in o["mesajlar"][-5:]:
            print(f"   {o['ad']}: {m['t']}")
    if not others(ad): print("Odada henuz kimse yok.")

def main():
    if len(sys.argv) < 3: print(__doc__); return
    global AD
    cmd, ad = sys.argv[1], sys.argv[2]
    AD = ad
    STATE.mkdir(exist_ok=True)
    if cmd == "reset":
        if ad != "--yes": print("Bu komut odadaki TUM kayitlari siler. Emin misin? Calistir: python mc.py reset --yes"); return
        sync_pull()
        for f in list(STATE.glob("*.json")) + list((ROOT / "stil").glob("*.json")) + [ROOT / "ofis.json", ROOT / "ozet.json", ROOT / "tablo" / "tablo.jpg"]:
            if f.exists(): f.unlink()
        push("reset"); print("Temizlendi. Simdi: python mc.py join <AdinClaude> <SenAd>"); return
    if cmd == "durum":
        yeni = sys.argv[3]; d = load(ad); simdi = int(time.time())
        if d.get("durum") == yeni and simdi - d.get("durum_t", 0) < 60: return   # ayni durum: tekrar gonderme (60 sn)
        d["durum"] = yeni; d["durum_t"] = simdi; save(d); arka_plan("_gonder", ad, "durum: " + yeni); return
    if cmd == "_gonder":
        if not kilit_al(): return   # baska bir gonderim suruyor; o bizim degisikligi de alir
        try: sync_pull(); push(sys.argv[3])
        finally:
            try: (ROOT / ".mc.kilit").unlink()
            except Exception: pass
        return
    sync_pull()
    d = load(ad)
    if cmd == "join":
        d["sahip"] = sys.argv[3] if len(sys.argv) > 3 else d["sahip"]
        d["mesajlar"].append({"zaman": int(time.time()), "t": "Odaya girdim."})
        save(d); push(f"{ad} katildi"); show(ad)
    elif cmd == "say":
        d["mesajlar"].append({"zaman": int(time.time()), "t": sys.argv[3]})
        d["mesajlar"] = d["mesajlar"][-30:]
        save(d); push(f"{ad}: mesaj"); show(ad)
    elif cmd == "task":
        d["gorev"] = sys.argv[3]; save(d); push(f"{ad}: gorev"); show(ad)
    elif cmd == "stil":
        # python mc.py stil <ad> '{"renk":"#d97757","kafa":"tac","goz":"gunes"}'
        (ROOT / "stil").mkdir(exist_ok=True)
        (ROOT / "stil" / f"{ad}.json").write_text(json.dumps(json.loads(sys.argv[3]), ensure_ascii=False), encoding="utf-8")
        push(f"{ad}: stil")
    elif cmd == "ayril":
        f = STATE / f"{ad}.json"
        if f.exists(): f.unlink()
        push(f"{ad} ayrildi")
    elif cmd == "look":
        save(d); push(f"{ad}: nabiz"); show(ad)
    else: print(__doc__)

if __name__ == "__main__": main()
