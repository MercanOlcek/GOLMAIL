"""Register GolMail for the current user's next desktop login."""

import argparse
import os
import shutil
import shlex
import subprocess
import sys
from contextlib import suppress
from pathlib import Path

# Keep the virtual environment's interpreter path, even if it is a symlink.
COMMAND = [sys.executable, str(Path(__file__).resolve().with_name("tracker.py"))]
LABEL = "com.golmail.tracker"


def desktop_arg(value):
    # Desktop entries unescape the value before parsing quoted arguments.
    value = value.replace("%", "%%")
    for char in '\\"$`':
        value = value.replace(char, "\\" + char)
    return '"' + value.replace("\\", "\\\\") + '"'


def launch_linux():
    xdg = shutil.which("xdg-terminal-exec")
    if xdg and subprocess.run([xdg, "--", *COMMAND]).returncode == 0:
        return
    terminal = shutil.which("x-terminal-emulator")
    if not terminal:
        raise ValueError("Varsayılan terminal açılamadı.")
    # Ptyxis expects a single command string with -e. Preserve argv via --.
    options = ["--new-window", "--"] if Path(terminal).resolve().name == "ptyxis" else ["-e"]
    os.execv(terminal, [terminal, *options, *COMMAND])


def linux_entry():
    launcher = shutil.which("xdg-terminal-exec") or shutil.which("x-terminal-emulator")
    args = [sys.executable, str(Path(__file__).resolve()), "launch"] if launcher else COMMAND
    command = " ".join(map(desktop_arg, args))
    return f"""[Desktop Entry]
Type=Application
Name=GolMail
Terminal={"false" if launcher else "true"}
Exec={command}
""".encode()


def mac_entry(script):
    import plistlib

    return plistlib.dumps({
        "Label": LABEL,
        "ProgramArguments": ["/usr/bin/open", str(script)],
        "RunAtLoad": True,
        "LimitLoadToSessionType": "Aqua",
    })


def windows_entry(install):
    import winreg

    path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    if not install:
        with suppress(FileNotFoundError), winreg.OpenKey(
            winreg.HKEY_CURRENT_USER, path, 0, winreg.KEY_SET_VALUE
        ) as key:
            winreg.DeleteValue(key, "GolMail")
        return

    command = subprocess.list2cmdline(COMMAND)
    if len(command) > 260:
        raise ValueError("GolMail klasörünü daha kısa bir yola taşıyın.")
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, path) as key:
        winreg.SetValueEx(key, "GolMail", 0, winreg.REG_SZ, command)


def configure(install):
    if sys.platform == "win32":
        return windows_entry(install)
    if sys.platform == "darwin":
        path = Path.home() / "Library/LaunchAgents" / f"{LABEL}.plist"
        script = Path.home() / "Library/Application Support/GolMail/GolMail.command"
        if install:
            script.parent.mkdir(parents=True, exist_ok=True)
            script.write_text("#!/bin/sh\nexec " + shlex.join(COMMAND) + "\n")
            script.chmod(0o700)
        else:
            script.unlink(missing_ok=True)
        entry = mac_entry(script)
    elif sys.platform == "linux":
        config = os.getenv("XDG_CONFIG_HOME") or Path.home() / ".config"
        path = Path(config) / "autostart/golmail.desktop"
        entry = linux_entry()
    else:
        raise ValueError("Windows, macOS veya Linux gerekiyor.")

    if install:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(entry)
    else:
        path.unlink(missing_ok=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["install", "uninstall", "launch"])
    action = parser.parse_args().action
    install = action == "install"
    try:
        if action == "launch":
            launch_linux()
            sys.exit(0)
        configure(install)
    except (OSError, ValueError) as error:
        parser.exit(1, f"GolMail: {error}\n")
    print("GolMail oturum açıldığında başlayacak." if install else "Otomatik başlatma kaldırıldı.")
