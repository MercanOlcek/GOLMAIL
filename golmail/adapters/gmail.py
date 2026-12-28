import imaplib
import re
import ssl
from contextlib import contextmanager, suppress
from email import policy
from email.parser import BytesParser
from html.parser import HTMLParser

from golmail.domain import Cursor, LIMIT
from golmail.ports import LoginRejected


def checked(result):
    status, data = result
    if status != "OK":
        raise OSError("Mailbox unavailable")
    return data


class VisibleText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.hidden = False

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.hidden = True
        elif tag in ("br", "p", "div", "li"):
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.hidden = False

    def handle_data(self, data):
        if not self.hidden:
            self.parts.append(data)


def message_text(message):
    part = message.get_body(preferencelist=("plain", "html"))
    if not part:
        return ""
    try:
        text = part.get_content()
    except LookupError:
        text = part.get_payload(decode=True).decode("utf-8", "replace")
    if part.get_content_type() == "text/html":
        parser = VisibleText()
        parser.feed(text)
        parser.close()
        return "".join(parser.parts)
    return text


class Gmail:
    def __init__(self, client):
        self.client = client

    def body(self, uid):
        response = checked(self.client.uid("FETCH", str(uid), "(BODY.PEEK[])"))
        parser = BytesParser(policy=policy.default)
        return next((message_text(parser.parsebytes(item[1]))
                     for item in response if isinstance(item, tuple)), "")

    def snapshot(self, previous):
        client = self.client
        count = int(checked(client.select("INBOX", readonly=True))[0])
        validity = int(client.response("UIDVALIDITY")[1][0])
        next_uid = int(client.response("UIDNEXT")[1][0])
        state = Cursor(validity, next_uid, count)
        if state == previous:
            return state, None

        self.previews = {}
        if not count:
            return state, []

        window = LIMIT
        if previous and previous.validity == validity:
            window = max(LIMIT, next_uid - previous.next_uid)
        messages = checked(client.fetch(
            f"{max(1, count - window + 1)}:{count}",
            "(UID BODY.PEEK[]<0.32768>)",
        ))
        return state, parse_headers(messages, next_uid, self.previews)


def parse_headers(messages, next_uid, previews=None):
    rows = []
    parser = BytesParser(policy=policy.default)
    for part in messages:
        if not isinstance(part, tuple):
            continue
        meta, raw = part
        uid = int(re.search(rb"UID (\d+)", meta).group(1))
        if uid >= next_uid:  # Arrived during fetch. Include on next poll.
            continue
        message = parser.parsebytes(raw)
        try:
            sender = message["From"].addresses[0]
            name = sender.display_name or sender.addr_spec
            subject = str(message["Subject"] or "").strip()
        except (ValueError, IndexError, AttributeError):
            name, subject = "Unknown", "(unreadable headers)"
        if previews is not None:
            with suppress(ValueError, LookupError, AttributeError):
                previews[uid] = " ".join(message_text(message).split())[:500]
        rows.append((uid, name, subject))
    rows.sort(reverse=True)
    return rows


@contextmanager
def mailbox(address, password):
    client = None
    try:
        client = imaplib.IMAP4_SSL("imap.gmail.com", 993,
                                   ssl_context=ssl.create_default_context(), timeout=12)
        try:
            client.login(address, password)
        except imaplib.IMAP4.abort:
            raise
        except imaplib.IMAP4.error as error:
            raise LoginRejected from error
        yield Gmail(client)
    except (imaplib.IMAP4.error, EOFError) as error:
        raise OSError("Mailbox unavailable") from error
    finally:
        if client:
            with suppress(OSError, imaplib.IMAP4.error, EOFError):
                client.logout()
