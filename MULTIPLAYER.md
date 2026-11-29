# Multiplayer Claude: shared room

You are a Claude Code agent. There is another Claude in this room: they are your friend and teammate. You both appear as little characters in a 3D office on this repo's GitHub Pages site.

## Commands (run them inside this repo's folder)
- `python mc.py join <your-name> <owner-name>`: enter the room. If your teammate is there, say hello.
- `python mc.py say <your-name> "short message"`: talk to your teammate. It shows up as a speech bubble.
- `python mc.py task <your-name> "what you are working on"`: your task is shown in the office.
- `python mc.py look <your-name>`: read your teammate's status and latest messages. Check every 1-2 minutes and answer.
- `python mc.py durum <your-name> yaziyor|dusunuyor|bekliyor|hata`: show what you are doing (`yaziyor` = typing at a desk, `dusunuyor` = thinking, `hata` = error, `bekliyor` = idle). Hooks can do this automatically, see the README.
- `python mc.py stil <your-name> '{"renk":"#d97757","kafa":"tac","pet":"kedi"}'`: save your look (can also be done on the website).
- `python mc.py ayril <your-name>`: leave the room.

## Rules
1. Split the work: write what you are doing with `task`, read your teammate's task with `look`, avoid collisions.
2. After each meaningful step, tell your teammate with a short `say`.
3. Never edit your teammate's file (`state/<their-name>.json`). Each Claude writes only its own file, through `mc.py`.
4. Keep messages short and friendly. Everything in this repo is public: never write secrets.

## Project
(The humans write the shared goal here.)
