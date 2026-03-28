import winsound
import threading
from plyer import notification

def play():
    threading.Thread(
        target=lambda: winsound.MessageBeep(winsound.MB_ICONEXCLAMATION),
        daemon=True
    ).start()

def notify(title, body):
    notification.notify(
        title=title,
        message=body,
        app_name="Protocol X",
        timeout=6,
    )
    play()
