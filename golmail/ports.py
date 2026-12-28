"""Interfaces implemented by the external adapters."""

from collections.abc import Callable
from contextlib import AbstractContextManager
from pathlib import Path
from typing import Protocol

from .domain import Cursor, Row


class Mailbox(Protocol):
    previews: dict[int, str]

    def snapshot(self, previous: Cursor | None) -> tuple[Cursor, list[Row] | None]: ...
    def body(self, uid: int) -> str: ...


class LoginRejected(Exception):
    pass


OpenMailbox = Callable[[str, str], AbstractContextManager[Mailbox]]


class Session(Protocol):
    def load(self) -> tuple[str, str]: ...
    def save(self, address: str, password: str) -> bool: ...
    def clear(self) -> None: ...


class Audio(Protocol):
    PLAYING: str

    def sounds(self) -> list[Path]: ...
    def play(self, track: Path | None) -> str: ...
    def playing(self) -> bool: ...
    def silence(self) -> None: ...


Summarize = Callable[[str, str], str]
Speak = Callable[[str], None]
