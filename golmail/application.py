"""Inbox monitoring independent of IMAP, terminal input and sound."""

from contextlib import contextmanager
from functools import cache, partial
from queue import SimpleQueue
from threading import Thread
from typing import NamedTuple

from .domain import Cursor, LIMIT, Match, Row, arrivals, find_match
from .ports import Audio, LoginRejected, Mailbox, OpenMailbox, Session, Speak, Summarize

POLL = 15
LOGIN_ERROR = "Check your email and app password"
ONLINE = "Online"
RETRYING = "Offline · retrying"
SAVE_ERROR = "Oturum kaydedilemedi"


class Update(NamedTuple):
    status: str
    rows: list[Row] | None = None
    alert: bool = False
    match: Match | None = None
    previews: dict[int, str] | None = None


class MailSession:
    """Apply session and playback effects on the caller's thread."""

    def __init__(self, session: Session, audio: Audio):
        self.session = session
        self.audio = audio
        self.pending = None

    def handle(self, update: Update, track, *, dictation=False):
        if update.status == LOGIN_ERROR:
            self.pending = None
            self.session.clear()
            return LOGIN_ERROR
        notice = None
        if update.status == ONLINE and self.pending:
            credentials, self.pending = self.pending, None
            if not self.session.save(*credentials):
                notice = SAVE_ERROR
        if update.alert and not dictation:
            return self.audio.play(track)
        return notice


def poll(inbox: Mailbox, previous: Cursor | None, keyword: str, enqueue=None):
    cursor, rows = inbox.snapshot(previous)
    if rows is None:
        return cursor, Update(ONLINE)

    new = arrivals(previous, cursor, rows)
    body = cache(inbox.body) if enqueue else inbox.body
    match = find_match(new, keyword, body) if new else None
    if enqueue:
        for uid, _, subject in reversed(new):
            try:
                content = body(uid)
            except OSError:
                content = ""
            enqueue((subject, content[:4000]))
    return cursor, Update(ONLINE, rows[:LIMIT], bool(new), match, inbox.previews)


def announce(messages, stop, summarize: Summarize, speak: Speak):
    while not stop.is_set():
        message = messages.get()
        if message is None:
            return
        cancelled, subject, body = message
        if cancelled.is_set():
            continue
        try:
            summary = summarize(subject, body)
            if summary and not stop.is_set() and not cancelled.is_set():
                speak(summary)
        except OSError:
            continue


@contextmanager
def announcements(stop, summarize, speak):
    if not summarize or not speak:
        yield None
        return
    messages = SimpleQueue()
    Thread(target=announce, args=(messages, stop, summarize, speak), daemon=True).start()
    try:
        def submit(cancelled, message):
            messages.put((cancelled, *message))

        yield submit
    finally:
        messages.put(None)


def watch(open_mailbox: OpenMailbox, address, password, events, stop, get_keyword,
          *, get_dictation=lambda: None, summarize: Summarize | None = None, speak: Speak | None = None):
    with announcements(stop, summarize, speak) as enqueue:
        previous = None
        while not stop.is_set():
            try:
                with open_mailbox(address, password) as inbox:
                    while not stop.is_set():
                        cancelled = get_dictation()
                        submit = partial(enqueue, cancelled) if cancelled and enqueue else None
                        previous, update = poll(inbox, previous, get_keyword(), submit)
                        events.put(update)
                        if stop.wait(POLL):
                            return
            except LoginRejected:
                events.put(Update(LOGIN_ERROR))
                return
            except OSError:
                events.put(Update(RETRYING))
                stop.wait(POLL)
