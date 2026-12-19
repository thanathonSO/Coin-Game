"""Compose the looping music stems in music/ (offline tool, needs SciPy and FFmpeg).

Run: py -3.13 tools/compose_music.py music
"""

import subprocess
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

RATE = 44100
BPM = 100
BEAT = 60 / BPM
BAR = 4 * BEAT
BARS = 16
LOOP_SECONDS = BARS * BAR
TAIL_SECONDS = 3.0
N = round((LOOP_SECONDS + TAIL_SECONDS) * RATE)
LOOP_N = round(LOOP_SECONDS * RATE)
rng = np.random.default_rng(11)

NOTE = {
    "C": 0,
    "C#": 1,
    "D": 2,
    "D#": 3,
    "E": 4,
    "F": 5,
    "F#": 6,
    "G": 7,
    "G#": 8,
    "A": 9,
    "A#": 10,
    "B": 11,
}


def hz(name: str, octave: int) -> float:
    midi = 12 * (octave + 1) + NOTE[name]
    return 440 * 2 ** ((midi - 69) / 12)


# A minor: i VI III VII, ending F G Em E to lead back to Am
CHORDS = [
    ("A", ["A", "C", "E"]),
    ("F", ["F", "A", "C"]),
    ("C", ["C", "E", "G"]),
    ("G", ["G", "B", "D"]),
] * 3 + [
    ("F", ["F", "A", "C"]),
    ("G", ["G", "B", "D"]),
    ("E", ["E", "G", "B"]),
    ("E", ["E", "G#", "B"]),
]


def chord_octaves(tones):
    """Voice a triad close above A3."""
    out = []
    for tone in tones:
        f = hz(tone, 3)
        if f < hz("G", 3) - 1:
            f *= 2
        out.append(f)
    return sorted(out)


def env_adsr(length, attack, decay, sustain, release):
    n = int(length * RATE)
    t = np.arange(n) / RATE
    e = np.where(
        t < attack,
        t / max(attack, 1e-4),
        sustain + (1 - sustain) * np.exp(-(t - attack) / max(decay, 1e-4)),
    )
    rel_n = int(release * RATE)
    tail = e[-1] * np.exp(-np.arange(rel_n) / RATE / (release / 4))
    return np.concatenate([e, tail])


def saw(phase):
    return 2 * (phase % 1) - 1


def place(buf, start_seconds, signal, pan=0.0, gain=1.0):
    start = round(start_seconds * RATE)
    end = min(start + len(signal), N)
    if end <= start:
        return
    s = signal[: end - start] * gain
    left = np.cos((pan + 1) * np.pi / 4)
    right = np.sin((pan + 1) * np.pi / 4)
    buf[start:end, 0] += s * left * np.sqrt(2)
    buf[start:end, 1] += s * right * np.sqrt(2)


def lowpass(x, cutoff, order=2):
    sos = butter(order, cutoff / (RATE / 2), output="sos")
    return sosfilt(sos, x, axis=0)


def highpass(x, cutoff, order=2):
    sos = butter(order, cutoff / (RATE / 2), btype="high", output="sos")
    return sosfilt(sos, x, axis=0)


def pad_note(freq, length):
    e = env_adsr(length, 0.35, 1.2, 0.75, 1.2)
    t = np.arange(len(e)) / RATE
    sig = sum(saw(freq * d * t + rng.random()) for d in (0.995, 1.0, 1.006)) / 3
    return lowpass(sig, 1600) * e


def bass_note(freq, length):
    e = env_adsr(length, 0.005, 0.18, 0.55, 0.06)
    t = np.arange(len(e)) / RATE
    sig = np.sin(2 * np.pi * freq * t) + 0.35 * lowpass(saw(freq * t), 700)
    return sig * e


def kick():
    t = np.arange(int(0.35 * RATE)) / RATE
    f = 46 + 90 * np.exp(-t * 32)
    phase = 2 * np.pi * np.cumsum(f) / RATE
    return np.sin(phase) * np.exp(-t * 9) * np.minimum(1, t / 0.002)


def clap():
    t = np.arange(int(0.25 * RATE)) / RATE
    noise = highpass(lowpass(rng.standard_normal(len(t)), 5200), 900)
    return noise * np.exp(-t * 18) * 0.6


def hat(open_hat=False):
    length = 0.22 if open_hat else 0.05
    t = np.arange(int(length * RATE)) / RATE
    noise = highpass(rng.standard_normal(len(t)), 7000)
    return noise * np.exp(-t * (14 if open_hat else 70))


def pluck(freq, length=0.32):
    t = np.arange(int(length * RATE)) / RATE
    sig = 0.6 * np.sin(2 * np.pi * freq * t) + 0.4 * lowpass(saw(freq * t), 3200)
    return sig * np.exp(-t * 11) * np.minimum(1, t / 0.003)


def bell(freq, length=1.1):
    t = np.arange(int(length * RATE)) / RATE
    sig = np.sin(
        2 * np.pi * freq * t + 0.8 * np.sin(2 * np.pi * freq * 3.5 * t) * np.exp(-t * 6)
    )
    return sig * np.exp(-t * 3.2) * np.minimum(1, t / 0.002)


def lead(freq, length):
    e = env_adsr(length, 0.02, 0.3, 0.7, 0.18)
    t = np.arange(len(e)) / RATE
    vibrato = 1 + 0.006 * np.sin(2 * np.pi * 5.5 * t) * np.minimum(1, t / 0.3)
    phase = np.cumsum(freq * vibrato) / RATE
    sig = 0.55 * np.sign(np.sin(2 * np.pi * phase)) + 0.45 * saw(phase * 1.003)
    return lowpass(sig, 3800) * e


def sidechain_curve():
    curve = np.ones(N)
    beat_n = int(BEAT * RATE)
    since_beat = np.arange(beat_n) / RATE
    duck = np.exp(-since_beat / 0.09) * np.minimum(1, since_beat / 0.012)
    shape = 1 - 0.45 * duck
    for b in range(int(N / beat_n) + 1):
        s = b * beat_n
        e = min(s + beat_n, N)
        if s < N:
            curve[s:e] = shape[: e - s]
    return curve[:, None]


def wrap_loop(buf):
    """Fold the tail onto the start so the loop is seamless."""
    out = buf[:LOOP_N].copy()
    tail = buf[LOOP_N:]
    out[: len(tail)] += tail
    return out


def echo(buf, delay_beats=0.75, feedback=0.35, mix=0.3):
    """Ping-pong echo: each repeat is quieter, darker and on the other side."""
    delay = int(delay_beats * BEAT * RATE)
    wet = np.zeros_like(buf)
    for repeat in range(1, 5):
        gain = mix * feedback ** (repeat - 1)
        offset = delay * repeat
        shifted = np.zeros_like(buf)
        shifted[offset:] = buf[:-offset]
        if repeat % 2:
            shifted = shifted[:, ::-1]
        wet += gain * lowpass(shifted, 4000, 1)
    return buf + wet


def base_layer():
    buf = np.zeros((N, 2))
    for bar, (root, tones) in enumerate(CHORDS):
        start = bar * BAR
        for i, f in enumerate(chord_octaves(tones)):
            place(buf, start, pad_note(f, BAR), pan=(i - 1) * 0.45, gain=0.16)
        root_f = hz(root, 2) if hz(root, 2) > 70 else hz(root, 2) * 2
        for step in range(8):
            if step in (0, 3, 4, 6):
                place(
                    buf,
                    start + step * BEAT / 2,
                    bass_note(root_f, BEAT / 2 * 0.9),
                    gain=0.30,
                )
    buf *= sidechain_curve()
    for b in range(BARS * 4):
        place(buf, b * BEAT, kick(), gain=0.55 if b % 2 == 0 else 0.42)
        if b % 2 == 1:
            place(buf, b * BEAT, clap(), pan=0.05, gain=0.22)
    return wrap_loop(buf)


def drive_layer():
    buf = np.zeros((N, 2))
    pattern = (0, 1, 2, 1, 3, 2, 1, 2)
    for bar, (_, tones) in enumerate(CHORDS):
        voiced = chord_octaves(tones)
        arp = [voiced[0] * 2, voiced[1] * 2, voiced[2] * 2, voiced[0] * 4]
        for step in range(16):
            note = arp[pattern[step % 8]]
            pan = 0.35 * np.sin(step * 0.7)
            accent = 1.0 if step % 4 == 0 else 0.7
            place(
                buf,
                bar * BAR + step * BEAT / 4,
                pluck(note),
                pan=pan,
                gain=0.22 * accent,
            )
        for step in range(8):
            place(
                buf,
                bar * BAR + step * BEAT / 2,
                hat(),
                pan=0.3,
                gain=0.03 if step % 2 else 0.02,
            )
        for beat in range(4):
            place(
                buf,
                bar * BAR + beat * BEAT + BEAT / 2,
                hat(open_hat=True),
                pan=-0.3,
                gain=0.02,
            )
    buf = echo(buf)
    return wrap_loop(buf * sidechain_curve() ** 0.5)


MELODY = (  # (beat offset within 4 bars, note, octave, beats)
    (0, "E", 5, 1.5),
    (1.5, "D", 5, 0.5),
    (2, "C", 5, 1),
    (3, "E", 5, 1),
    (4, "A", 5, 1.5),
    (5.5, "G", 5, 0.5),
    (6, "F", 5, 1),
    (7, "E", 5, 1),
    (8, "G", 5, 1),
    (9, "E", 5, 1),
    (10, "C", 5, 1),
    (11, "E", 5, 1),
    (12, "D", 5, 1.5),
    (13.5, "B", 4, 0.5),
    (14, "D", 5, 1),
    (15, "G", 5, 1),
)


def frenzy_layer():
    buf = np.zeros((N, 2))
    for phrase in range(4):
        base = phrase * 4 * BAR
        for offset, name, octave, beats in MELODY:
            if phrase == 3 and offset >= 8:
                name, octave = {
                    8: ("G", 5),
                    9: ("A", 5),
                    10: ("B", 5),
                    11: ("G#", 5),
                    12: ("B", 5),
                    13.5: ("E", 5),
                    14: ("G#", 5),
                    15: ("B", 5),
                }.get(offset, (name, octave))
            place(
                buf,
                base + offset * BEAT,
                lead(hz(name, octave), beats * BEAT * 0.92),
                pan=0.0,
                gain=0.10,
            )
        for step in range(16):
            tone = CHORDS[phrase * 4 + step // 4][1][step % 3]
            place(
                buf,
                base + step * BEAT,
                bell(hz(tone, 6)),
                pan=0.6 if step % 2 else -0.6,
                gain=0.035,
            )
    buf = echo(buf, 0.75, 0.4, 0.35)
    return wrap_loop(buf)


def menu_layer():
    buf = np.zeros((N, 2))
    for bar, (root, tones) in enumerate(CHORDS):
        start = bar * BAR
        for i, f in enumerate(chord_octaves(tones)):
            place(buf, start, pad_note(f, BAR), pan=(i - 1) * 0.5, gain=0.15)
        place(
            buf,
            start,
            bass_note(hz(root, 2) * (2 if hz(root, 2) < 70 else 1), BAR * 0.95),
            gain=0.16,
        )
        voiced = chord_octaves(tones)
        for step in range(8):
            if step in (0, 2, 3, 5, 6):
                f = voiced[(step * 2) % 3] * 2
                place(
                    buf,
                    start + step * BEAT / 2,
                    bell(f, 1.4),
                    pan=0.5 * np.sin(step),
                    gain=0.05,
                )
    buf = lowpass(echo(buf, 1.5, 0.45, 0.35), 6000)
    return wrap_loop(buf)


def master(buf, peak):
    buf = buf - buf.mean(axis=0)
    buf = np.tanh(buf * 1.2) / 1.2
    return buf * (peak / np.abs(buf).max())


def write(name, buf, out_dir: Path):
    pcm = (np.clip(buf, -1, 1) * 32767).astype("<i2")
    raw = out_dir / f"{name}.raw"
    raw.write_bytes(pcm.tobytes())
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-loglevel",
            "error",
            "-f",
            "s16le",
            "-ar",
            str(RATE),
            "-ac",
            "2",
            "-i",
            str(raw),
            "-c:a",
            "libvorbis",
            "-q:a",
            "4",
            str(out_dir / f"{name}.ogg"),
        ],
        check=True,
    )
    raw.unlink()


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    stems = {
        "game_base": (base_layer(), 0.55),
        "game_drive": (drive_layer(), 0.40),
        "game_frenzy": (frenzy_layer(), 0.40),
        "menu_theme": (menu_layer(), 0.55),
    }
    for name, (buf, peak) in stems.items():
        write(name, master(buf, peak), out)
        print(name, round(len(buf) / RATE, 2), "s")
