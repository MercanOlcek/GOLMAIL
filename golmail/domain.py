"""Mail values and matching rules. No I/O."""

from typing import NamedTuple
from unicodedata import normalize

LIMIT = 15
Row = tuple[int, str, str]


class Cursor(NamedTuple):
    validity: int
    next_uid: int
    count: int


class Match(NamedTuple):
    keyword: str
    sender: str
    subject: str


def folded(text):
    return normalize("NFC", text).casefold().replace("i\u0307", "i").replace("ı", "i")


def arrivals(previous: Cursor | None, cursor: Cursor, rows: list[Row]):
    if previous is None or previous.validity != cursor.validity:
        return []
    return [row for row in rows if row[0] >= previous.next_uid]


def find_match(rows, keyword, body):
    if not keyword:
        return None
    word = folded(keyword)
    for uid, sender, subject in rows:
        if word in folded(subject) or word in folded(body(uid)):
            return Match(keyword, sender, subject)
    return None
