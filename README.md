# GolMail

**Monitor your Gmail inbox from the terminal.** Play your favorite anthem when new mail arrives. When a message matches a keyword, see the sender and subject at the top of the screen.

[Installation](#installation) · [Autostart](#autostart) · [Spoken summaries](#spoken-summaries-linux) · [Keyword alerts](#keyword-alerts) · [Keyboard shortcuts](#keyboard-shortcuts) · [Development](#development) · [License](#license)

![GolMail sign-in screen with an ASCII logo, falling snow, and a footballer kicking a ball](docs/golmail-login.png)

## How it works

GolMail opens with your **15 most recent messages**, newest first. The first check is silent. While GolMail is running, it checks Gmail about **every 15 seconds**. In MP3 mode, your selected track plays once per check with new mail.

Each message fits on one line. **KİMDEN** shows the sender and **METİN** shows a preview of the message body. If the preview is empty, GolMail shows the subject or a dash (—) if both are empty. Long names and previews end with an ellipsis (…). Widen the terminal to see more text.

| Feature | What you can do |
| --- | --- |
| Full-screen inbox | Scroll with **↑** and **↓**. The sender and preview stay visible in both audio modes. |
| MP3 notifications | Add files, switch tracks, and preview your selection while GolMail is running. |
| Keyword alerts | Watch for a phrase in the subject or body of new messages. A red banner appears for 10 seconds when a message matches. |
| Read-only access | Check mail over IMAP without marking messages as read. |
| Automatic reconnection | Keep using the interface while GolMail retries a lost connection. |
| [Autostart](#autostart) | Open GolMail in your default terminal automatically when you sign in to your desktop. |
| Terminal sessions | On supported Linux systems, reopen GolMail in the same terminal to sign in automatically. |

```text
KİMDEN      │ METİN
Ada         │ Toplantı saat 17.00’ye ertelendi.
Deniz       │ Sunumu yarın sabah göndereceğim.
```

## Spoken summaries (Linux)

![Illustration of the spoken summary controls above the MP3 controls](docs/audio-modes.png)

*Press **D** to switch between the two panels. Only one appears at a time.*

After [installation](#installation), start Ollama locally, make sure ALSA playback (`aplay`) is available, then run the following commands.

```bash
ollama pull llama3
.venv/bin/python -m piper.download_voices --download-dir voices tr_TR-dfki-medium
GOLMAIL_SPEAK=1 .venv/bin/python tracker.py
```

This optional mode sends each new subject and up to 4,000 body characters to Ollama on 127.0.0.1. Piper uses the local Turkish DFKI voice and reads one short Turkish sentence per message aloud. People nearby may hear private information. Press **D** in the inbox to switch between speech and MP3. Enabling speech stops playback and locks MP3 selection, preview and alerts, even if Ollama is unavailable. Press **D** again to restore the previous track. Starting without GOLMAIL_SPEAK=1 selects MP3 mode.

## Installation

You need Python 3.11 or later, an internet connection, and a terminal at least **44 columns × 13 rows**. For easier reading, use an 80 × 24 window or larger.

Run these commands from the project directory.

**Linux and macOS**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python tracker.py
```

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe tracker.py
```

Next time, run only the last command. GolMail uses Blessed for the terminal interface and pygame-ce for audio.

### Sign in to Gmail

1. Enable 2-Step Verification on your Google Account.
2. Create a password for GolMail on the [Google App Passwords](https://myaccount.google.com/apppasswords) page.
3. On the sign-in screen, enter your Gmail address and press **Enter**.
4. Type the 16-character app password Google generated and press **Enter** to connect. Do not use your regular account password.

Some organizations and account security settings restrict app passwords. See [Google’s help page](https://support.google.com/accounts/answer/185833?hl=en) for details.

## Autostart

Once you enable autostart, GolMail opens in your default terminal every time you sign in to your desktop. When you turn on or restart your computer, GolMail waits until your desktop session starts. If your computer signs you in automatically, the GolMail sign-in screen appears as your desktop loads.

To set this up, launch GolMail once and make sure the sign-in screen appears. Then run the **Enable** command for your system once from the project directory. You don’t need administrator privileges. To stop GolMail from opening at login, run the **Disable** command.

| System | Enable | Disable |
| --- | --- | --- |
| Linux and macOS | `.venv/bin/python autostart.py install` | `.venv/bin/python autostart.py uninstall` |
| Windows PowerShell | `.\.venv\Scripts\python.exe autostart.py install` | `.\.venv\Scripts\python.exe autostart.py uninstall` |

If your virtual environment is named `venv`, replace `.venv` with `venv` in the commands. If the environment is already active, run `python autostart.py install` on any platform.

> **Autostart does not sign you in to Gmail.** The startup entry stores neither your Gmail address nor your password. After a restart, sign in again in the new terminal. Closing GolMail pauses mail checks until you reopen it.

- **Linux** — On desktops that support XDG Autostart, GolMail uses `~/.config/autostart/golmail.desktop` and respects `XDG_CONFIG_HOME` if set. It tries `xdg-terminal-exec` first, then `x-terminal-emulator`. If neither is installed, the desktop chooses the terminal.
- **macOS** — The launch agent at `~/Library/LaunchAgents/com.golmail.tracker.plist` opens `GolMail.command` with the default application for that file type.
- **Windows** — GolMail adds a `GolMail` entry to the current user’s `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` registry key. Windows opens the console app in the default terminal.

The install command updates any existing entry. If you move the project or virtual environment, run it again from the new location. Run the disable command before deleting the project. Downloading the repository alone leaves your startup settings unchanged.

## Keyword alerts

In the inbox, press **Ctrl+I**, type `test`, and press **Enter** to save. In the example below, the new message contains `test` in its subject, so GolMail displays the sender and subject under a red heading.

![Red alert showing the sender of a message that matches the keyword test](docs/keyword-alert.png)

- Track one word or phrase of up to 64 characters at a time. Matching ignores case and includes partial matches. For example, `payment` matches `payments`.
- GolMail checks the subject first. If needed, it loads the full message into memory and searches the plain text, falling back to HTML when plain text is unavailable. It skips attachments.
- GolMail scans only new messages. If several match during one check, it displays the newest match. In MP3 mode, new mail triggers playback even when the keyword is absent.
- To disable alerts, press **Ctrl+I**, clear the field, and press **Enter**. GolMail forgets the keyword when you quit.

## Notification sound

Place MP3 files in the [mp3/](mp3/) directory. GolMail scans this directory and the project root every two seconds. At startup, it selects the first track in the sorted list. Use **←** and **→** to switch tracks. Your selection takes effect immediately. Press **P** to preview and **S** to stop.

Only `.mp3` files appear in the list. The inbox and keyword alerts still work without audio files.

## Keyboard shortcuts

| Screen | Key | Action |
| --- | --- | --- |
| Sign-in | Tab / Enter | Switch fields / advance or sign in |
| Inbox | ↑ / ↓ | Scroll through messages |
| Inbox | D | Toggle spoken summaries |
| Inbox | ← / → | Select the previous or next MP3 |
| Inbox | P / S | Play or stop the selected track |
| Inbox | Ctrl+I or Tab | Open the keyword field |
| Keyword field | Enter / Esc | Save or cancel changes |
| Inbox | L | Clear the saved session and return to the sign-in screen |
| Inbox | Q or Esc | Quit and keep the session on supported systems |

## Sessions and privacy

Message previews can include verification codes and other private details. Check what’s visible before sharing your screen or posting a screenshot.

GolMail connects to Gmail over TLS. On Linux systems with `libkeyutils`, GolMail stores your email address and app password in the kernel’s session keyring for up to **12 hours** after the first successful sync. You need to sign in again in a different terminal session. Without keyring support, GolMail prompts you to sign in each time it starts.

The keyring entry may remain in memory after you close the terminal until it expires. Other processes running under the same user account may be able to access it. **On a shared computer, press L to sign out before quitting.**

## Development

The domain and application layers are independent of external adapters. The terminal passes user input to the application. `tracker.py` connects the Gmail, session, and audio adapters. Tests can substitute fake implementations of the same interfaces.

| Location | Responsibility |
| --- | --- |
| [autostart.py](autostart.py) | Adds or removes the current user’s startup entry. |
| [tracker.py](tracker.py) | Connects the adapters and starts the terminal interface. |
| [domain.py](golmail/domain.py) | Identifies new messages and matches keywords. |
| [ports.py](golmail/ports.py) | Defines the mailbox, session, and audio interfaces. |
| [application.py](golmail/application.py) | Checks mail, retries connections, saves verified sessions, and handles notifications. |
| [gmail.py](golmail/adapters/gmail.py) | Handles IMAP connections, message headers, and MIME bodies. |
| [audio.py](golmail/adapters/audio.py) | Finds and plays MP3 files. |
| [session.py](golmail/adapters/session.py) | Manages saved sessions in the Linux keyring. |
| [terminal/](golmail/adapters/terminal/) | Renders screens with Blessed and handles keyboard input. |
| [animations/](golmail/adapters/terminal/animations/) | Animates the snow and footballer on the sign-in screen. |
| [tests/](tests/) | Tests inbox behavior, keyword matching, sessions, and the terminal interface. |

With the virtual environment active, run the offline tests.

```bash
python -m unittest -v
```

## License

GolMail’s source code and documentation are available under the [GNU General Public License, version 3](LICENSE) (`GPL-3.0-only`). This license excludes music files. Check the rights holders’ distribution terms before sharing those files.

© 2026 Mercan Ölçek
