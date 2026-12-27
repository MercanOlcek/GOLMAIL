"""Footballer and ball, positioned relative to the panel's right edge."""

# End time and pose for each stage of the kick.
POSES = (
    (0.40, ("  O    ", " /|_   ", "/ | \\  ", "  |   /", "  |__/ ", "  |    ")),
    (0.56, ("   O   ", " __|\\  ", "/  | \\ ", "  /|   ", " / |   ", "_/ |_  ")),
    (0.96, ("    O  ", "  /|__ ", " / |  \\", " __|   ", "/  |   ", "   |_  ")),
    (3.00, ("   O   ", "  /|\\  ", " / | \\ ", "   |   ", "  / \\  ", "_/   \\_")),
)


def footballer(t, left, ground, now):
    phase = now % 3
    pose = next(rows for end, rows in POSES if phase < end)
    cells = {}
    for row, line in enumerate(pose):
        color = t.bold_bright_red if row in (1, 2, 3) else t.bold_white
        for col, char in enumerate(line):
            if char != " ":
                cells[left + 4 + col, ground - 5 + row] = color(char)

    # One second in the air, then roll back along the ground.
    elapsed = min(2, max(0, phase - 0.48))
    distance = 1 - abs(1 - elapsed)
    lift = max(0, 12 * elapsed * (1 - elapsed))
    cells[left + 3 - round(3 * distance), ground - round(lift)] = t.bold_yellow("◉")
    return cells
