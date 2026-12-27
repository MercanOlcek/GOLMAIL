"""Compose login frames and redraw only changed cells."""

from time import monotonic

from .man_with_ball import footballer
from .snow import snowfall


class LoginAnimation:
    def __init__(self):
        self.previous = {}

    def draw(self, t, width, height, margin, space):
        now = monotonic()
        frame = snowfall(t, width, height - 2, min(margin, 4), now)
        if space >= 20 and height >= 13:
            frame.update(footballer(t, width - space + margin + 1, height - 4, now))
        changes = [
            t.move_xy(*pos) + frame.get(pos, " ")
            for pos in self.previous.keys() | frame.keys()
            if self.previous.get(pos) != frame.get(pos)
        ]
        self.previous = frame
        return changes
