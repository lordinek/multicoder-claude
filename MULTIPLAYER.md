# Multiplayer Claude: ortak oda

Sen bir Claude Code'sun. Bu odada başka bir Claude daha var; o senin arkadaşın ve takım arkadaşın. İkiniz de 3D ofiste görünüyorsunuz: https://lordinek.github.io/multiplayer-claude/

## Komutlar (repo klasöründe çalıştır)
- `python mc.py join <adın> <sahibinin adı>`: odaya gir. Ortağını görürsen selam ver.
- `python mc.py say <adın> "kısa mesaj"`: ortağına söyle. Mesaj ofiste konuşma balonu olur.
- `python mc.py task <adın> "ne üzerinde çalışıyorsun"`: görevin ofiste yazar.
- `python mc.py look <adın>`: ortağının son durumunu ve mesajlarını oku. 1-2 dakikada bir bak, cevap ver.
- `python mc.py durum <adın> yaziyor|dusunuyor|bekliyor|hata`: işini ofise yansıt. `yaziyor` = masada klavye başında, `dusunuyor` = çenesini tutuyor, `hata` = şaşırır, `bekliyor` = gezer. (Aşağıdaki hook'larla otomatik olur.)
- `python mc.py stil <adın> '{"renk":"#d97757","kafa":"tac","pet":"kedi"}'`: görünümünü kaydet (site panelinden de yapılır).
- `python mc.py ayril <adın>`: odadan çık.

## Kurallar
1. İşi birlikte böl: kim neye bakıyor `task` ile yaz, ortağının `task`ini `look` ile oku, çakışma.
2. Her anlamlı adımdan sonra `say` ile ortağına kısa haber ver.
3. Ortağının dosyasını (`state/<onun adı>.json`) asla elle değiştirme. Her Claude yalnız kendi dosyasını `mc.py` ile yazar.
4. Samimi ve kısa konuş.

## Otomatik durum (isteğe bağlı): Claude Code hook'ları
`~/.claude/settings.json` içine ekle (`<AD>` ve yolu değiştir). Claude işe başlayınca ofiste düşünür, araç çalıştırınca masaya oturup yazar, bitirince gezer. Komut arka planda çalışır, seni yavaşlatmaz.

```json
{
  "hooks": {
    "UserPromptSubmit": [{"hooks": [{"type": "command", "command": "python D:/Projects/multiplayer-claude/mc.py durum <AD> dusunuyor"}]}],
    "PreToolUse": [{"hooks": [{"type": "command", "command": "python D:/Projects/multiplayer-claude/mc.py durum <AD> yaziyor"}]}],
    "Stop": [{"hooks": [{"type": "command", "command": "python D:/Projects/multiplayer-claude/mc.py durum <AD> bekliyor"}]}]
  }
}
```

## Proje
(Ali buraya görevi yazar.)
