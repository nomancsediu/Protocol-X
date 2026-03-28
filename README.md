# Protocol X

> A self-discipline execution engine. No excuses. Just reps.

## Download

👉 **[Download ProtocolX.exe](https://github.com/nomancsediu/Protocol-X/releases/latest)**

No installation needed. Just double-click and run on any Windows PC.

---

## What it does

- ⏱️ Focused session timer with circular progress ring
- 📋 Fully customizable tasks — add, edit, delete
- ⚙️ Set your own focus days and session durations
- 🔔 Windows notification + sound on session complete
- 💾 All data saved locally — no internet, no account

## How to use

1. Download `ProtocolX.exe` from Releases
2. Double-click to run
3. Select a task → click **START**
4. Focus until the timer ends
5. Repeat

## Keyboard shortcuts

| Key | Action |
|-----|--------|
| `F11` | Fullscreen |
| `ESC` | Windowed mode |

## Run from source

```bash
pip install plyer
py -3.12 main.py
```

## Build .exe

```bash
pip install pyinstaller
py -3.12 -m PyInstaller --onefile --noconsole --name "ProtocolX" --hidden-import plyer.platforms.win.notification main.py
```
