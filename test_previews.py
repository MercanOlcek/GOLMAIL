import unittest
from threading import Event
from unittest.mock import Mock

from blessed import Terminal

from golmail.adapters.gmail import Gmail
from golmail.adapters.terminal.app import apply_update
from golmail.adapters.terminal.ui import View, render
from golmail.application import poll


class PreviewTest(unittest.TestCase):
    def test_initial_inbox_shows_html_text_in_both_modes(self):
        client = Mock()
        client.select.return_value = "OK", [b"1"]
        client.response.side_effect = [("UIDVALIDITY", [b"1"]), ("UIDNEXT", [b"2"])]
        client.fetch.return_value = "OK", [(
            b"1 (UID 1 BODY[]<0>",
            b"From: Ada <ada@example.com>\r\nSubject: Toplanti\r\n"
            b"Content-Type: text/html\r\n\r\n<p>Yarin <b>ofiste</b></p>",
        )]
        _, update = poll(Gmail(client), None, "")
        client.uid.assert_not_called()
        view = View("a@b")
        apply_update(view, update, None, 0)
        terminal = Terminal()
        for view.dictation in (None, Event()):
            for width, height in [(44, 13), (80, 24)]:
                lines = render(terminal, width, height, view)
                self.assertEqual(len(lines), height - 1)
                self.assertIn("Toplanti", "".join(lines))
                self.assertIn("Yarin ofiste", "".join(lines))
