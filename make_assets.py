import math
import os
import random
import struct
import wave

from PIL import Image, ImageDraw

OUT = "/home/claude/hangman_update"
os.makedirs(OUT + "/images", exist_ok=True)
os.makedirs(OUT + "/sounds", exist_ok=True)

# =====================================================
#  GIFs
# =====================================================
S = 4                      # we draw 4 times bigger, then shrink (smooth edges)
W, H = 180, 140
BG = (243, 227, 188)       # same as the parchment card (#F3E3BC)
FACE = (255, 210, 63)
FACE_OUT = (201, 138, 27)
INK = (43, 29, 20)
CHEEK = (255, 158, 138)
MOUTH = (122, 46, 29)
TONGUE = (232, 112, 122)
SLEEVE = (46, 94, 140)
WHITE = (255, 255, 255)
SHADOW = (222, 203, 160)


def s(value):
    return int(round(value * S))


def box(cx, cy, rx, ry):
    return [s(cx - rx), s(cy - ry), s(cx + rx), s(cy + ry)]


def star(d, x, y, r, fill=WHITE, outline=FACE_OUT):
    points = []
    for k in range(8):
        angle = math.pi / 4 * k - math.pi / 2
        radius = r if k % 2 == 0 else r * 0.38
        points.append((s(x + radius * math.cos(angle)), s(y + radius * math.sin(angle))))
    d.polygon(points, fill=fill, outline=outline)


def eye_open(d, x, y):
    d.ellipse(box(x, y, 5, 7), fill=INK)
    d.ellipse(box(x - 1.5, y - 3, 1.8, 2), fill=WHITE)


def eye_wink(d, x, y):
    d.arc(box(x, y - 3, 9, 6), start=20, end=160, fill=INK, width=s(4))


def eye_happy(d, x, y):
    d.arc(box(x, y + 4, 9, 7), start=200, end=340, fill=INK, width=s(4))


def draw_face(d, cx, cy, r=46, wink=False, laugh=False, grin=True):
    d.ellipse(box(cx, cy, r, r), fill=FACE, outline=FACE_OUT, width=s(3))
    for side in (-1, 1):
        d.ellipse(box(cx + side * r * 0.63, cy + 12, 8, 5.5), fill=CHEEK)

    # left eye
    if laugh:
        eye_happy(d, cx - 16, cy - 10)
    else:
        eye_open(d, cx - 16, cy - 10)

    # right eye
    if wink:
        eye_wink(d, cx + 16, cy - 10)
        d.arc(box(cx + 16, cy - 20, 9, 5), start=200, end=340, fill=INK, width=s(3))
    elif laugh:
        eye_happy(d, cx + 16, cy - 10)
    else:
        eye_open(d, cx + 16, cy - 10)

    # mouth
    if grin:
        d.chord(box(cx, cy + 14, 24, 16), start=0, end=180, fill=MOUTH, outline=INK, width=s(2))
        d.rectangle([s(cx - 16), s(cy + 14), s(cx + 16), s(cy + 19)], fill=WHITE)
        d.ellipse(box(cx, cy + 26, 7, 3.5), fill=TONGUE)
    else:
        d.arc(box(cx, cy + 10, 24, 16), start=20, end=160, fill=INK, width=s(4))


def draw_thumbs_up(d, x, y, k=1.15):
    def p(dx, dy):
        return s(x + dx * k), s(y + dy * k)

    x1, y1 = p(20, 2)
    x2, y2 = p(38, 36)
    d.rounded_rectangle([x1, y1, x2, y2], radius=s(8), fill=FACE, outline=FACE_OUT, width=s(2))   # thumb

    x1, y1 = p(0, 30)
    x2, y2 = p(14, 60)
    d.rectangle([x1, y1, x2, y2], fill=SLEEVE, outline=INK, width=s(2))                           # sleeve

    x1, y1 = p(14, 26)
    x2, y2 = p(58, 60)
    d.rounded_rectangle([x1, y1, x2, y2], radius=s(8), fill=FACE, outline=FACE_OUT, width=s(2))   # fist

    for line_y in (36, 43, 50):
        xa, ya = p(40, line_y)
        xb, yb = p(56, line_y)
        d.line([xa, ya, xb, yb], fill=FACE_OUT, width=s(2))


def new_image():
    return Image.new("RGB", (W * S, H * S), BG)


def wink_frames():
    frames = []
    n = 12
    for i in range(n):
        t = i / n
        bounce = -9 * abs(math.sin(2 * math.pi * t))
        winking = (i % 6) in (2, 3, 4)
        img = new_image()
        d = ImageDraw.Draw(img)

        # soft shadow on the ground (smaller when the face is up)
        shadow = 30 + bounce * 0.8
        d.ellipse(box(90, 128, shadow, 5), fill=SHADOW)

        cx, cy = 90, 74 + bounce
        draw_face(d, cx, cy, wink=winking, grin=False)

        if winking:
            star(d, cx + 56, cy - 28, 8)
            star(d, cx - 58, cy - 20, 5)
        else:
            star(d, cx + 58, cy - 24, 4)
        frames.append(img)
    return frames


def smile_frames():
    frames = []
    n = 12
    for i in range(n):
        t = i / n
        bounce = -7 * abs(math.sin(2 * math.pi * t))
        thumb_up = -9 * abs(math.sin(2 * math.pi * t + 0.9))
        laugh = (i % 6) in (2, 3)
        img = new_image()
        d = ImageDraw.Draw(img)

        d.ellipse(box(60, 128, 28 + bounce * 0.7, 5), fill=SHADOW)

        draw_face(d, 58, 74 + bounce, r=44, laugh=laugh, grin=True)
        draw_thumbs_up(d, 108, 44 + thumb_up)

        if (i % 4) < 2:
            star(d, 24, 28, 7)
            star(d, 166, 30, 5)
        else:
            star(d, 30, 22, 5)
            star(d, 160, 24, 8)
        frames.append(img)
    return frames


def save_gif(frames, path, duration=90):
    """Saves an animated GIF where EVERY frame is a full picture.
    (Tkinter cannot rebuild frames that only store the changed area.)"""
    small = [f.resize((W, H), Image.Resampling.LANCZOS) for f in frames]
    paletted = []
    for index, frame in enumerate(small):
        p = frame.quantize(colors=96, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        palette = list(p.getpalette())
        palette += [0] * (768 - len(palette))
        # a spare color that is almost the same as the background (2 levels different)
        palette[3 * 250:3 * 250 + 3] = [BG[0] + 2, BG[1] + 2, BG[2] + 2]
        p.putpalette(palette)
        if index % 2 == 1:
            # change two corner pixels, so the GIF stores the whole frame
            p.putpixel((0, 0), 250)
            p.putpixel((W - 1, H - 1), 250)
        paletted.append(p)
    paletted[0].save(
        path, save_all=True, append_images=paletted[1:],
        duration=duration, loop=0, disposal=1,
    )


save_gif(wink_frames(), OUT + "/images/wink.gif")
save_gif(smile_frames(), OUT + "/images/smile.gif")
print("GIFs done")

# =====================================================
#  Sounds
# =====================================================
RATE = 22050


def tone(freq, seconds, volume=0.5, harmonics=(1.0,), decay=4.0, attack=0.005, vibrato=0.0):
    """One note: a sine wave (plus extra harmonics) with a fade in and out."""
    count = int(RATE * seconds)
    samples = []
    for n in range(count):
        t = n / RATE
        f = freq * (1 + vibrato * math.sin(2 * math.pi * 6 * t))
        value = 0.0
        for h, amount in enumerate(harmonics, start=1):
            value += amount * math.sin(2 * math.pi * f * h * t)
        value /= sum(harmonics)
        envelope = min(1.0, t / attack) * math.exp(-decay * t / seconds)
        samples.append(value * envelope * volume)
    return samples


def silence(seconds):
    return [0.0] * int(RATE * seconds)


def mix(*tracks):
    length = max(len(t) for t in tracks)
    out = [0.0] * length
    for track in tracks:
        for i, v in enumerate(track):
            out[i] += v
    return out


def sequence(*parts):
    out = []
    for p in parts:
        out.extend(p)
    return out


def write_wav(name, samples):
    peak = max(1e-9, max(abs(v) for v in samples))
    scale = 0.85 / peak if peak > 0.85 else 1.0
    data = b"".join(
        struct.pack("<h", int(max(-1, min(1, v * scale)) * 32767)) for v in samples
    )
    with wave.open(OUT + "/sounds/" + name + ".wav", "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(data)


NOTE = {
    "C4": 261.63, "D4": 293.66, "E4": 329.63, "F4": 349.23, "G4": 392.00,
    "A4": 440.00, "B4": 493.88, "C5": 523.25, "D5": 587.33, "E5": 659.25,
    "F5": 698.46, "G5": 783.99, "A5": 880.00, "B5": 987.77, "C6": 1046.50,
    "E6": 1318.51, "G6": 1567.98,
}
BRASS = (1.0, 0.6, 0.35, 0.2)

# click: a very short tick
write_wav("click", tone(1200, 0.045, 0.5, decay=6))

# correct: two rising notes, "ding-ding"
write_wav("correct", sequence(
    tone(NOTE["E5"], 0.09, 0.5, (1, 0.3), decay=3),
    tone(NOTE["A5"], 0.22, 0.5, (1, 0.3), decay=4),
))

# wrong: a low, falling buzz
buzz = []
for n in range(int(RATE * 0.3)):
    t = n / RATE
    f = 220 - 90 * t / 0.3
    value = (1 if math.sin(2 * math.pi * f * t) > 0 else -1) * 0.5 \
        + math.sin(2 * math.pi * f * t) * 0.5
    buzz.append(value * 0.35 * math.exp(-3 * t / 0.3))
write_wav("wrong", buzz)

# hint: a magic chime
write_wav("hint", sequence(
    tone(NOTE["C6"], 0.07, 0.4, (1, 0.2), decay=3),
    tone(NOTE["E6"], 0.07, 0.4, (1, 0.2), decay=3),
    tone(NOTE["G6"], 0.28, 0.4, (1, 0.2), decay=5),
))

# win (no hint): a big fanfare with a sparkle at the end
fanfare = sequence(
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
sparkle = sequence(*[
    tone(f, 0.07, 0.25, (1, 0.2), decay=3)
    for f in (NOTE["C6"], NOTE["E6"], NOTE["G6"], NOTE["E6"], NOTE["G6"], NOTE["C6"] * 2)
])
write_wav("win", sequence(fanfare, mix(chord, sequence(silence(0.2), sparkle))))

# win with a hint: a shorter, playful jingle (like a wink)
write_wav("win_hint", sequence(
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
))

# lose: a sad slide down ("wah wah wah waaah")
write_wav("lose", sequence(
    tone(NOTE["G4"], 0.28, 0.5, (1, 0.5, 0.2), decay=1.5),
    tone(392.0 * 0.944, 0.28, 0.5, (1, 0.5, 0.2), decay=1.5),
    tone(NOTE["F4"], 0.28, 0.5, (1, 0.5, 0.2), decay=1.5),
    tone(NOTE["E4"], 0.9, 0.5, (1, 0.5, 0.2), decay=1.2, vibrato=0.03),
))

print("Sounds done")