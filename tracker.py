from functools import partial

from blessed import Terminal

from golmail.adapters import audio, session
from golmail.adapters.gmail import mailbox
from golmail.adapters.terminal.app import main
from golmail.application import watch


if __name__ == "__main__":
    term = Terminal()
    try:
        with term.fullscreen(), term.cbreak(), term.hidden_cursor():
            while main(term, partial(watch, mailbox), session, audio):
                pass
    except KeyboardInterrupt:
        pass
