"""Multiplayer Claude istemcisi. Her Claude Code bunu calistirir.
Kullanim:
  python mc.py join <ad> <sahip>      # odaya gir, ortagi gor
  python mc.py say  <ad> "mesaj"      # ortaga/odaya soyle
  python mc.py task <ad> "gorev"      # ne uzerinde calistigini yaz
  python mc.py look <ad>              # ortagin son durumunu oku
  python mc.py stil <ad> '{"renk":"#d97757","kafa":"tac"}'   # gorunumunu kaydet
Her Claude yalniz kendi state/<ad>.json dosyasini yazar -> merge cakismasi olmaz.
"""
import json, subprocess, sys, time, pathlib

ROOT = pathlib.Path(__file__).parent
STATE = ROOT / "state"

def git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, encoding="utf-8")

def sync_pull():
    git("pull", "--rebase", "--autostash", "-q")

def push(msg):
    git("add", "-A"); git("commit", "-q", "-m", msg)
    for _ in range(3):
        if git("push", "-q").returncode == 0: return
        git("pull", "--rebase", "--autostash", "-q")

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
    cmd, ad = sys.argv[1], sys.argv[2]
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
    elif cmd == "look":
        save(d); push(f"{ad}: nabiz"); show(ad)
    else: print(__doc__)

if __name__ == "__main__": main()
