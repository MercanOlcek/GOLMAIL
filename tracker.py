import os
from functools import partial

from blessed import Terminal

from golmail.adapters import audio, ollama, session
from golmail.adapters.gmail import mailbox
from golmail.adapters.terminal.app import main
from golmail.application import watch


if __name__ == "__main__":
    term = Terminal()
    monitor = partial(watch, mailbox, summarize=ollama.summarize, speak=audio.speak)
    try:
        with term.fullscreen(), term.cbreak(), term.hidden_cursor():
            while main(term, monitor, session, audio, dictation=os.getenv("GOLMAIL_SPEAK") == "1"):
                pass
    except KeyboardInterrupt:
        pass
