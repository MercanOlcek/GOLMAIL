from math import sin


def snowfall(t, width, height, margin, now):
    """Draw slow dots and faster flakes in the two outer margins."""
    flakes = {}
    if margin < 1 or height < 1:
        return flakes
    symbols = (t.cyan("·"), t.white("•"), t.bold_white("*"))
    for side in range(2):
        for i in range(max(3, height // 3)):
            layer = i % 3
            phase = i * 2.4 + side
            y = int(now * (2 + layer) + i * 3 + side * 1.5) % height
            drift = (1 + sin(now * 0.8 + phase)) / 2
            x = int(drift * min(margin - 1, 3 + y * 0.4))
            if side:
                x = width - 1 - x
            if (x, y) != (width - 1, height - 1):
                flakes[x, y] = symbols[layer]
    return flakes
