import atexit
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import wave

try:
    import winsound      # this module exists only on Windows
except ImportError:
    winsound = None

RATE = 16000             # quality of the sound (samples per second)

NOTE = {
    "G4": 392.00, "A4": 440.00, "C5": 523.25, "E5": 659.25,
    "G5": 783.99, "A5": 880.00, "C6": 1046.50, "E6": 1318.51,
    "G6": 1567.98, "C7": 2093.00, "E4": 329.63, "F4": 349.23,
    "Gb4": 370.00,
}
BRASS = (1.0, 0.6, 0.35, 0.2)      # a mix of sounds that feels like a trumpet


# =====================================================
#  Making the sounds (everything is calculated by code)
# =====================================================
def tone(freq, seconds, volume=0.5, harmonics=(1.0,), decay=4.0, vibrato=0.0):
    """One musical note: a sine wave that fades in and out."""
    samples = []
    count = int(RATE * seconds)
    total = sum(harmonics)
    for n in range(count):
        t = n / RATE
        f = freq * (1 + vibrato * math.sin(2 * math.pi * 6 * t))
        value = 0.0
        for number, amount in enumerate(harmonics, start=1):
            value += amount * math.sin(2 * math.pi * f * number * t)
        value /= total
        envelope = min(1.0, t / 0.005) * math.exp(-decay * t / seconds)
        samples.append(value * envelope * volume)
    return samples


def silence(seconds):
    return [0.0] * int(RATE * seconds)


def sequence(*parts):
    """Notes one after another."""
    result = []
    for part in parts:
        result.extend(part)
    return result


def mix(*tracks):
    """Notes at the same time (a chord)."""
    result = [0.0] * max(len(track) for track in tracks)
    for track in tracks:
        for i, value in enumerate(track):
            result[i] += value
    return result


def make_wrong_sound():
    """A low buzz that falls down."""
    samples = []
    for n in range(int(RATE * 0.3)):
        t = n / RATE
        f = 220 - 90 * t / 0.3
        wave_value = math.sin(2 * math.pi * f * t)
        square = 1.0 if wave_value > 0 else -1.0
        samples.append((square * 0.5 + wave_value * 0.5) * 0.35 * math.exp(-10 * t))
    return samples


def build_sounds():
    """Makes the sounds one by one (the small ones first)."""
    yield "click", tone(1200, 0.045, 0.5, decay=6)

    yield "correct", sequence(                      # "ding-ding"
        tone(NOTE["E5"], 0.09, 0.5, (1, 0.3), decay=3),
        tone(NOTE["A5"], 0.22, 0.5, (1, 0.3), decay=4),
    )

    yield "wrong", make_wrong_sound()

    yield "hint", sequence(                         # a magic chime
        tone(NOTE["C6"], 0.07, 0.4, (1, 0.2), decay=3),
        tone(NOTE["E6"], 0.07, 0.4, (1, 0.2), decay=3),
        tone(NOTE["G6"], 0.28, 0.4, (1, 0.2), decay=5),
    )

    yield "lose", sequence(                         # "wah wah wah waaah"
        tone(NOTE["G4"], 0.28, 0.5, (1, 0.5, 0.2), decay=1.5),
        tone(NOTE["Gb4"], 0.28, 0.5, (1, 0.5, 0.2), decay=1.5),
        tone(NOTE["F4"], 0.28, 0.5, (1, 0.5, 0.2), decay=1.5),
        tone(NOTE["E4"], 0.9, 0.5, (1, 0.5, 0.2), decay=1.2, vibrato=0.03),
    )

    yield "win_hint", sequence(                     # a short playful jingle
        tone(NOTE["G4"], 0.11, 0.5, (1, 0.4), decay=2),
        tone(NOTE["C5"], 0.11, 0.5, (1, 0.4), decay=2),
        tone(NOTE["E5"], 0.11, 0.5, (1, 0.4), decay=2),
        tone(NOTE["G5"], 0.20, 0.5, (1, 0.4), decay=2),
        silence(0.05),
        tone(NOTE["E5"], 0.10, 0.5, (1, 0.4), decay=2),
        tone(NOTE["G5"], 0.45, 0.5, (1, 0.4), decay=2.5),
        mix(
            tone(NOTE["C6"], 0.5, 0.25, (1, 0.2), decay=4),
            tone(NOTE["E6"], 0.5, 0.2, (1, 0.2), decay=4),
        ),
    )

    fanfare = sequence(                             # a big trumpet fanfare
        tone(NOTE["C5"], 0.13, 0.5, BRASS, decay=1.5),
        tone(NOTE["C5"], 0.13, 0.5, BRASS, decay=1.5),
        tone(NOTE["C5"], 0.13, 0.5, BRASS, decay=1.5),
        tone(NOTE["C5"], 0.30, 0.5, BRASS, decay=1.5),
        tone(NOTE["G4"], 0.30, 0.5, BRASS, decay=1.5),
        tone(NOTE["A4"], 0.30, 0.5, BRASS, decay=1.5),
        tone(NOTE["C5"], 0.15, 0.5, BRASS, decay=1.5),
        tone(NOTE["A4"], 0.12, 0.5, BRASS, decay=1.5),
        tone(NOTE["C5"], 0.55, 0.5, BRASS, decay=1.2),
    )
    chord = mix(
        tone(NOTE["C5"], 1.0, 0.35, BRASS, decay=2.5),
        tone(NOTE["E5"], 1.0, 0.30, BRASS, decay=2.5),
        tone(NOTE["G5"], 1.0, 0.30, BRASS, decay=2.5),
        tone(NOTE["C6"], 1.0, 0.25, BRASS, decay=2.5),
    )
    sparkle = sequence(
        tone(NOTE["C6"], 0.07, 0.25, (1, 0.2), decay=3),
        tone(NOTE["E6"], 0.07, 0.25, (1, 0.2), decay=3),
        tone(NOTE["G6"], 0.07, 0.25, (1, 0.2), decay=3),
        tone(NOTE["E6"], 0.07, 0.25, (1, 0.2), decay=3),
        tone(NOTE["G6"], 0.07, 0.25, (1, 0.2), decay=3),
        tone(NOTE["C7"], 0.20, 0.25, (1, 0.2), decay=3),
    )
    yield "win", sequence(fanfare, mix(chord, sequence(silence(0.2), sparkle)))


def save_wav(path, samples):
    """Writes the numbers into a .wav sound file."""
    peak = max(abs(value) for value in samples)
    scale = 0.85 / peak if peak > 0.85 else 1.0
    data = b"".join(
        struct.pack("<h", int(max(-1.0, min(1.0, value * scale)) * 32767))
        for value in samples
    )
    with wave.open(path, "wb") as sound_file:
        sound_file.setnchannels(1)
        sound_file.setsampwidth(2)
        sound_file.setframerate(RATE)
        sound_file.writeframes(data)


# =====================================================
#  Playing the sounds
# =====================================================
class SoundPlayer:
    """Makes the game sounds when the game starts, and plays them.

    The sounds are saved in a temporary folder that is deleted when the game
    closes. On Windows it uses the built-in 'winsound', so nothing needs to be
    installed. If a sound cannot be played, the game stays silent but keeps running."""

    def __init__(self):
        self.enabled = True
        self.ready = set()               # the sounds that are finished
        self.process = None              # only used on Mac and Linux
        self.folder = tempfile.mkdtemp(prefix="hangman_sounds_")
        atexit.register(self.cleanup)

        # make the sounds in the background, so the game opens quickly
        worker = threading.Thread(target=self.make_all_sounds, daemon=True)
        worker.start()

    def make_all_sounds(self):
        try:
            for name, samples in build_sounds():
                save_wav(os.path.join(self.folder, name + ".wav"), samples)
                self.ready.add(name)
        except Exception:
            pass

    def play(self, name):
        """Plays one of: click, correct, wrong, hint, lose, win_hint, win"""
        if not self.enabled or name not in self.ready:
            return

        path = os.path.join(self.folder, name + ".wav")
        try:
            if winsound is not None:
                # SND_ASYNC means: do not wait, the game keeps going
                winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
            else:
                self.play_with_command(path)
        except Exception:
            pass                         # a sound problem must never stop the game

    def play_with_command(self, path):
        """Mac and Linux: use the player that comes with the system."""
        if sys.platform == "darwin":
            command = ["afplay", path]
        else:
            command = ["aplay", "-q", path]

        self.stop()
        self.process = subprocess.Popen(
            command, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

    def stop(self):
        """Stops the sound that is playing now."""
        try:
            if winsound is not None:
                winsound.PlaySound(None, winsound.SND_PURGE)
            elif self.process is not None:
                self.process.terminate()
                self.process = None
        except Exception:
            pass

    def toggle(self):
        """Sound on or off. Returns the new state."""
        self.enabled = not self.enabled
        if not self.enabled:
            self.stop()
        return self.enabled

    def cleanup(self):
        """Deletes the temporary sound files when the game closes."""
        self.stop()
        shutil.rmtree(self.folder, ignore_errors=True)