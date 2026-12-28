import unittest
from queue import SimpleQueue
from threading import Event
from unittest.mock import Mock, patch

from golmail.adapters.ollama import summarize
from golmail.application import announce, poll
from golmail.domain import Cursor


class SummaryTest(unittest.TestCase):
    def test_only_new_messages_oldest_first_and_body_fetched_once(self):
        inbox = Mock()
        inbox.snapshot.return_value = Cursor(1, 4, 3), [
            (3, "Ada", "B"), (2, "Ali", "A"), (1, "Can", "Old")]
        inbox.body.side_effect = lambda uid: str(uid)
        messages = []
        poll(inbox, None, "", messages.append)
        _, update = poll(inbox, Cursor(1, 2, 1), "2", messages.append)
        self.assertEqual(update.match.sender, "Ali")
        self.assertEqual(messages, [("A", "2"), ("B", "3")])
        self.assertEqual(inbox.body.call_count, 2)

    def test_failure_does_not_block_next_summary(self):
        messages = SimpleQueue()
        for item in [(Event(), "A", ""), (Event(), "B", ""), None]:
            messages.put(item)
        speak = Mock()
        announce(messages, Event(), Mock(side_effect=[OSError(), "Özet."]), speak)
        speak.assert_called_once_with("Özet.")

    @patch("golmail.adapters.ollama.HTTPConnection")
    def test_first_sentence_only(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = b'{"response":"Toplanti yarin. Ek bilgi."}'
        self.assertEqual(summarize("A", "B"), "Toplanti yarin.")


class DictationTest(unittest.TestCase):
    def test_toggle_locks_mp3_and_restores_selection(self):
        from pathlib import Path
        from blessed.keyboard import Keystroke
        from golmail.adapters.terminal.app import dashboard_key, refresh_audio
        from golmail.adapters.terminal.ui import View
        from golmail.application import MailSession, Update

        tracks = [Path("a.mp3"), Path("b.mp3")]
        view = View("a@b", tracks=tracks, track=tracks[0])
        audio = Mock()
        mail = MailSession(Mock(), audio)
        right = Keystroke(name="KEY_RIGHT")
        dashboard_key(view, Keystroke("d"), audio)
        audio.silence.assert_called_once()
        cancelled = view.dictation
        refresh_audio(view, audio, 10, 0)
        audio.sounds.assert_not_called()
        dashboard_key(view, right, audio)
        dashboard_key(view, Keystroke("p"), audio)
        mail.handle(Update("Online", alert=True), view.track, dictation=bool(view.dictation))
        audio.play.assert_not_called()
        dashboard_key(view, Keystroke("D"), audio)
        self.assertTrue(cancelled.is_set())
        self.assertEqual(view.track, tracks[0])
        dashboard_key(view, right, audio)
        dashboard_key(view, Keystroke("p"), audio)
        audio.play.assert_called_once_with(tracks[1])

    def test_disable_during_generation_discards_current_and_queued_speech(self):
        cancelled, messages, speak = Event(), SimpleQueue(), Mock()
        messages.put((cancelled, "A", ""))
        messages.put((cancelled, "B", ""))
        messages.put(None)

        def generate(subject, body):
            self.assertEqual(subject, "A")
            cancelled.set()
            return "Özet."

        announce(messages, Event(), generate, speak)
        speak.assert_not_called()


class MissingSubjectTest(unittest.TestCase):
    @patch("golmail.adapters.ollama.HTTPConnection")
    def test_missing_subject_uses_only_body(self, connection):
        import json
        from golmail.adapters.gmail import parse_headers

        raw = b"From: Ada <ada@example.org>\r\n\r\n"
        [(uid, sender, subject)] = parse_headers([(b"1 (UID 1 BODY", raw)], 2)
        self.assertEqual(subject, "")
        summarize(subject, "Toplantı yarın.")
        payload = connection.return_value.request.call_args.args[2]
        self.assertEqual(json.loads(payload)["prompt"], "Metin: Toplantı yarın.")

    @patch("golmail.adapters.ollama.HTTPConnection")
    def test_empty_message_does_not_invent_a_summary(self, connection):
        self.assertEqual(summarize("", " "), "Yeni bir e-posta geldi.")
        connection.assert_not_called()
