from queue import SimpleQueue
from threading import Event, Thread
from time import monotonic, strftime

from golmail.application import LOGIN_ERROR, ONLINE, MailSession
from golmail.ports import Audio, Session
from .ui import Screen, View


SPECIAL_KEYS = {"KEY_ESCAPE": "\x1b", "KEY_ENTER": "\r", "KEY_BACKSPACE": "\b"}


def connect(watch, address, password, get_keyword, *, get_dictation):
    events, stop = SimpleQueue(), Event()
    args = address, password, events, stop, get_keyword
    Thread(target=watch, args=args, kwargs={"get_dictation": get_dictation}, daemon=True).start()
    return events, stop


def dashboard_key(view, key, audio):
    if key.name == "KEY_DOWN":
        view.offset += 1
    elif key.name == "KEY_UP":
        view.offset = max(0, view.offset - 1)
    elif key.lower() == "d":
        audio.silence()
        view.notice = ""
        if view.dictation:
            view.dictation.set()
            view.dictation = None
        else:
            view.dictation = Event()
    elif view.dictation:
        return
    elif key.name in ("KEY_LEFT", "KEY_RIGHT") and view.tracks:
        step = 1 if key.name == "KEY_RIGHT" else -1
        index = (view.tracks.index(view.track) + step) % len(view.tracks)
        view.track = view.tracks[index]
        audio.silence()
        view.notice = ""
    elif key.lower() == "p":
        view.notice = audio.play(view.track)
    elif key.lower() == "s":
        audio.silence()
        view.notice = ""


def refresh_audio(view, audio, now, scan):
    if view.dictation:
        return 0
    if now >= scan:
        view.tracks = audio.sounds()
        if view.track not in view.tracks:
            view.track = view.tracks[0] if view.tracks else None
            view.notice = ""
        scan = now + 2

    if view.notice == audio.PLAYING and not audio.playing():
        view.notice = ""
        audio.silence()
    return scan


def apply_update(view, update, notice, now):
    view.status = update.status
    if notice is not None:
        view.notice = notice
    if update.status == LOGIN_ERROR:
        view.status = view.keyword = ""
        view.draft = view.banner = None
        view.active_field = 1
    if update.rows is not None:
        view.rows, view.offset = update.rows, 0
        view.previews = update.previews or {}
    if update.status == ONLINE:
        view.synced = strftime("%H:%M:%S")
    if update.match:
        view.banner = update.match
        view.expires = now + 10


def edit_keyword(view, key):
    if key == "\x1b":
        view.draft = None
    elif key in ("\r", "\n"):
        view.keyword = view.draft.strip()
        view.draft = None
    elif key in ("\x7f", "\b"):
        view.draft = view.draft[:-1]
    elif key.isprintable() and len(view.draft) < 64:
        view.draft += key


def login_key(view, key, password):
    if key == "\t":
        view.active_field = 1 - view.active_field
    elif key in ("\r", "\n"):
        if "@" not in view.address:
            view.active_field = 0
            view.notice = "Enter your Gmail address"
        elif not view.active_field:
            view.active_field = 1
        elif not password:
            view.notice = "Enter an app password"
        else:
            view.status = "Connecting…"
            view.notice = ""
    elif key in ("\x7f", "\b"):
        if view.active_field:
            password = password[:-1]
        else:
            view.address = view.address[:-1]
    elif key.isascii() and key.isprintable() and key != " ":
        if view.active_field:
            password = (password + key)[:128]
        else:
            view.address = (view.address + key)[:254]
    return password


def main(t, watch, session: Session, audio: Audio, *, dictation=False):
    mail = MailSession(session, audio)
    address, saved = session.load()
    view = View(address, dictation=Event() if dictation else None)
    screen = Screen(t)
    password = ""
    scan = 0
    events = stop = None

    def start(secret):
        return connect(watch, view.address, secret, lambda: view.keyword,
                       get_dictation=lambda: view.dictation)

    if saved:
        events, stop = start(saved)
        saved = ""
        view.status = "Connecting…"
    try:
        while True:
            now = monotonic()
            scan = refresh_audio(view, audio, now, scan)

            if events is not None and not events.empty():
                update = events.get_nowait()
                notice = mail.handle(update, view.track, dictation=bool(view.dictation))
                apply_update(view, update, notice, now)

            if view.banner and now >= view.expires:
                view.banner = None
            view.password_length = len(password)
            screen.draw(view)
            key = t.inkey(timeout=0.2 if view.status else 0.08)
            if not key:
                continue
            edit_key = SPECIAL_KEYS.get(key.name, key)
            if view.draft is not None:
                edit_keyword(view, edit_key)
                continue
            if edit_key == "\x1b":
                break
            if not view.status:
                password = login_key(view, edit_key, password)
                if view.status:
                    events, stop = start(password)
                    mail.pending = view.address, password
                    password = ""
                continue
            if key == "\t":
                view.draft = view.keyword
            elif key.lower() == "q":
                break
            elif key.lower() == "l":
                session.clear()
                return True
            else:
                dashboard_key(view, key, audio)
    finally:
        if stop is not None:
            stop.set()
        audio.silence()
