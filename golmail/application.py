"""Inbox monitoring independent of IMAP, terminal input and sound."""

from typing import NamedTuple

from .domain import Cursor, LIMIT, Match, Row, arrivals, find_match
from .ports import Audio, LoginRejected, Mailbox, OpenMailbox, Session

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


class MailSession:
    """Apply session and playback effects on the caller's thread."""

    def __init__(self, session: Session, audio: Audio):
        self.session = session
        self.audio = audio
        self.pending = None

    def handle(self, update: Update, track):
        if update.status == LOGIN_ERROR:
            self.pending = None
            self.session.clear()
            return LOGIN_ERROR
        notice = None
        if update.status == ONLINE and self.pending:
            credentials, self.pending = self.pending, None
            if not self.session.save(*credentials):
                notice = SAVE_ERROR
        if update.alert:
            return self.audio.play(track)
        return notice


def poll(inbox: Mailbox, previous: Cursor | None, keyword: str):
    cursor, rows = inbox.snapshot(previous)
    if rows is None:
        return cursor, Update(ONLINE)

    new = arrivals(previous, cursor, rows)
    match = find_match(new, keyword, inbox.body) if new else None
    return cursor, Update(ONLINE, rows[:LIMIT], bool(new), match)


def watch(open_mailbox: OpenMailbox, address, password, events, stop, get_keyword):
    previous = None
    while not stop.is_set():
        try:
            with open_mailbox(address, password) as inbox:
                while not stop.is_set():
                    previous, update = poll(inbox, previous, get_keyword())
                    events.put(update)
                    if stop.wait(POLL):
                        return
        except LoginRejected:
            events.put(Update(LOGIN_ERROR))
            return
        except OSError:
            events.put(Update(RETRYING))
            stop.wait(POLL)
