import os
import subprocess
import wave
from contextlib import suppress
from functools import cache
from io import BytesIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLAYING = "Playing · S stops audio"

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
try:
    import pygame
except ImportError:
    pygame = None


def sounds():
    tracks = []
    for folder in (ROOT / "mp3", ROOT):
        with suppress(OSError):
            for path in folder.iterdir():
                if path.suffix.lower() == ".mp3" and path.is_file():
                    tracks.append(path)
    return sorted(tracks)


def playing():
    return pygame.mixer.music.get_busy()


def silence():
    if pygame and pygame.mixer.get_init():
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()


def play(track):
    if not track:
        return "Add an MP3 to mp3/"
    if pygame is None:
        return "Install pygame-ce for audio"
    try:
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        pygame.mixer.music.load(str(track))
        pygame.mixer.music.play()
        return PLAYING
    except (pygame.error, OSError):
        return "Check audio output or MP3 file"


@cache
def _voice():
    from piper import PiperVoice

    return PiperVoice.load(ROOT / "voices" / "tr_TR-dfki-medium.onnx")


def speak(text: str) -> None:
    try:
        audio = BytesIO()
        with wave.open(audio, "wb") as wav:
            _voice().synthesize_wav(text, wav)
        subprocess.run(["aplay", "-q"], input=audio.getvalue(), timeout=30,
                       stderr=subprocess.DEVNULL)
    except (ImportError, subprocess.TimeoutExpired):
        pass
