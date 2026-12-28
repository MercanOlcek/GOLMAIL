"""Blessed views for GolMail."""

from dataclasses import dataclass, field
from pathlib import Path
from threading import Event

from golmail.application import LOGIN_ERROR, ONLINE, RETRYING
from golmail.domain import Match, Row
from .animations import LoginAnimation

VERSION = "Version 1"
CREDIT = "this app developed by mercan ölçek in 2026"
LOGO = (
    ("█████ █████ █    ", "█   █  ███  ███ █    "),
    ("█     █   █ █    ", "██ ██ █   █  █  █    "),
    ("█ ███ █   █ █    ", "█ █ █ █████  █  █    "),
    ("█   █ █   █ █    ", "█   █ █   █  █  █    "),
    ("█████ █████ █████", "█   █ █   █ ███ █████"),
)
TREE = ("    ★    ", "   /▲\\   ", "  /o ▲\\  ", " /▲ o ▲\\ ", "    ▥    ")
LABELS = {
    ONLINE: "Çevrimiçi",
    "Connecting…": "Bağlanıyor…",
    RETRYING: "Yeniden bağlanıyor",
    "Enter your Gmail address": "Gmail adresini gir",
    "Enter an app password": "Uygulama şifreni gir",
    LOGIN_ERROR: "Adresini ve uygulama şifreni kontrol et",
    "Playing · S stops audio": "Çalıyor   S  Durdur",
    "Check audio output or MP3 file": "Ses çıkışını veya MP3 dosyasını kontrol et",
    "Install pygame-ce for audio": "Ses için pygame-ce gerekli",
    "Add an MP3 to mp3/": "mp3/ klasörüne bir MP3 ekle",
}


@dataclass
class View:
    address: str
    password_length: int = 0
    active_field: int = 0
    status: str = ""
    notice: str = ""
    synced: str = ""
    dictation: Event | None = None
    tracks: list[Path] = field(default_factory=list)
    track: Path | None = None
    rows: list[Row] = field(default_factory=list)
    previews: dict[int, str] = field(default_factory=dict)
    offset: int = 0
    keyword: str = ""
    draft: str | None = None
    banner: Match | None = None
    expires: float = 0


def render(t, width, height, view):
    if width < 44 or height < 13:
        return [t.truncate("GolMail · En az 44 × 13", max(1, width - 1))]

    w = width
    if not view.status:
        padding = 22 if width >= 62 else 12
        w = min(66, max(42, width - padding))

    lines = []
    red, green, gold = t.bold_bright_red, t.bold_bright_green, t.bold_yellow
    snow, muted = t.bold_white, t.cyan
    inner = w - 4

    def fit(text, size):
        if not text.isprintable():
            text = "".join(c if c.isprintable() else " " for c in text)
        length = t.length(text)
        if length > size:
            return t.ljust(t.truncate(text, size - 1) + "…", size)
        return text + " " * (size - length)

    def center(text):
        lines.append(t.center(text, w))

    def border(left, right, title=""):
        label = f" {title} " if title else ""
        n = (w - 2 - len(label)) // 2
        lines.append(muted(left + "─" * n) + gold(label)
                     + muted("─" * (w - 2 - n - len(label)) + right))

    def row(text="", style=str):
        lines.append(muted("│ ") + style(t.ljust(text, inner)) + muted(" │"))

    message = LABELS.get(view.notice, view.notice)

    if not view.status:
        if height >= 20:
            gap = " " * min(5, (w - 59) // 2)
            for i, (gol, mail) in enumerate(LOGO):
                logo = red(gol) + "   " + snow(mail)
                if w >= 63:
                    tree = gold(TREE[i])
                    if 1 <= i <= 3:
                        tree = green(TREE[i]).replace("o", red("o") + green)
                    logo = tree + gap + logo + gap + tree
                center(logo)
        else:
            center(gold("✦  ") + red("GOL") + snow(" MAIL") + gold("  ✦"))

        lines.append("")
        border("╭", "╮", "GİRİŞ")
        fields = ("Gmail", view.address), ("Uygulama şifresi", "•" * view.password_length)
        for i, (label, value) in enumerate(fields):
            active = view.active_field == i
            prefix = (green("› ") if active else "  ") + (green if active else muted)(label + ": ")
            space = inner - t.length(prefix) - 1
            row(prefix + snow(value[-space:]) + (gold("▏") if active else ""))
        border("├", "┤")
        row(fit(message or "Google uygulama şifrenle giriş yap.", inner), red if view.notice else muted)
        border("╰", "╯")
        center(gold("Tab") + " Alan değiştir   " + gold("Enter") +
               (" Giriş" if view.active_field else " İleri") + "   " + gold("Esc") + " Çık")
    else:
        border("╭", "╮")
        state = "● " + LABELS.get(view.status, view.status)
        row(snow(fit(view.address, inner - len(state) - 1)) + " " +
            (green if view.status == ONLINE else gold)(state))
        if view.banner:
            match = view.banner
            if height >= 15:
                lines.append(gold("╞" + "═" * (w - 2) + "╡"))
            title = fit(f"  !  KELİME EŞLEŞTİ   “{match.keyword}”", w - 2)
            lines.append(gold("║") + t.bold_white_on_red(title) + gold("║"))
            for label, value in (("Kimden", match.sender), ("Konu", match.subject or "Konusuz")):
                lines.append(gold(f"║ {label:<8}") + snow(fit(value, inner - 8)) + gold(" ║"))
            if height >= 15:
                lines.append(gold("╞" + "═" * (w - 2) + "╡"))
        elif view.dictation:
            border("├", "┤", "DİKTE AÇIK")
            row("Yeni postalar sesli özetlenir", snow)
            row("D  Dikteyi kapat", green)
        else:
            border("├", "┤", "MP3   ·   D  Dikteyi aç")
            name, count = "MP3 bulunamadı", ""
            if view.track:
                name = view.track.stem.removeprefix("mp3indirdur-").replace("-", " ")
                count = f" {view.tracks.index(view.track) + 1}/{len(view.tracks)}"
            row(gold("‹ ") + snow(fit(name, inner - 4 - len(count))) + gold(" ›") + muted(count))
            controls = "← →  Seç     P  Dinle     S  Durdur"
            row(fit(message or controls, inner), gold if view.notice else green)
        if view.draft is None:
            row(muted("Ctrl+I  ") + fit("Kelime · " + (view.keyword or "Kapalı"), inner - 8))
        else:
            visible = view.draft
            while t.length(visible) > inner - 9:
                visible = visible[1:]
            row(gold("Kelime  ") + snow(visible + "▏"))
        border("├", "┤", "GELEN KUTUSU")
        col = min(40, inner // 3)
        row("KİMDEN".ljust(col) + "KONU", muted)
        available = height - len(lines) - 3
        page = max(1, available // 2)
        view.offset = min(view.offset, max(0, len(view.rows) - page))
        visible_rows = view.rows[view.offset:view.offset + page]
        for uid, sender, subject in visible_rows:
            preview = view.previews.get(uid) or "Önizleme yok"
            title = subject or "Konusuz"
            if available == 1:
                title = fit(title, (inner - col) // 2).rstrip() + " · " + preview
            row(green(fit(sender, col - 1)) + " " + fit(title, inner - col))
            if available > 1:
                row(fit("  " + preview, inner), muted)
        if not view.rows:
            row("Gelen kutusu boş" if view.synced else "Gmail bekleniyor…", muted)
        blank = muted("│ ") + " " * inner + muted(" │")
        lines.extend([blank] * (height - len(lines) - 3))
        span = "0"
        if view.rows:
            end = min(len(view.rows), view.offset + page)
            span = f"{view.offset + 1}–{end}/{len(view.rows)}"
        border("╰", "╯", f"{span}   ·   Son kontrol {view.synced or '—'}")
        if view.draft is not None:
            center(gold("Enter") + " Kaydet   " + gold("Esc") + " İptal   Boş bırak → Kapat")
        else:
            center(gold("↑ ↓") + " Kaydır    " + gold("L") + " Oturumu kapat    " + gold("Q") + " Çık")

    return lines


class Screen:
    def __init__(self, terminal):
        self.terminal = terminal
        self.last = None
        self.layout = None

    def draw(self, view):
        t = self.terminal
        width, height = t.width, t.height
        state = width, height, vars(view)
        output = []
        if state != self.last:
            lines = render(t, width, height, view)
            layout = width, height, bool(view.status)
            if layout != self.layout:
                self.layout = layout
                self.space = width - t.length(lines[0])
                self.margin = self.space // 2
                if self.space >= 20:
                    self.margin = max(2, min(self.margin, self.space - 20))
                self.top = (height - len(lines) - 1) // 2
                self.lines = [None] * len(lines)
                self.animation = LoginAnimation()
                output.append(t.home + t.clear)
                if width >= 44 and height >= 13:
                    credit_x = (width - len(CREDIT)) // 2
                    credit_y = height - 1
                    if not view.status:
                        output.append(t.move_xy(1, height - 1) + t.bold_yellow(VERSION))
                        if credit_x < len(VERSION) + 2:
                            credit_y -= 1
                    output.append(t.move_xy(credit_x, credit_y) + t.cyan(CREDIT))

            for i, line in enumerate(lines):
                if line != self.lines[i]:
                    output.append(t.move_xy(self.margin, self.top + i) + line)
            self.lines = lines
            self.last = width, height, vars(view).copy()

        if not view.status:
            output.extend(self.animation.draw(t, width, height, self.margin, self.space))
        if output:
            print("".join(output), end="", flush=True)

