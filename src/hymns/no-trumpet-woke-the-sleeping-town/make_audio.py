#!/usr/bin/env python3
"""Write hymn.mid (one verse) and hymn.wav (four verses) for SMALL HOURS.

Pure standard library. Notes come from voice_check.py (transcribed from hymn-notes.md).
"""
import math
import struct
import sys
import wave
from array import array
from pathlib import Path

sys.dont_write_bytecode = True
from voice_check import VOICES  # noqa: E402

HERE = Path(__file__).resolve().parent
BPM = 88
RATE = 44100
ORDER = "SATB"


# ---------------------------------------------------------------- MIDI

def vlq(n):
    out = [n & 0x7F]
    while n > 0x7F:
        n >>= 7
        out.append(0x80 | (n & 0x7F))
    return bytes(reversed(out))


def chunk(events):
    """events: list of (absolute tick, bytes)."""
    data, last = b"", 0
    for tick, msg in events:
        data += vlq(tick - last) + msg
        last = tick
    data += vlq(0) + b"\xff\x2f\x00"
    return b"MTrk" + struct.pack(">I", len(data)) + data


def meta(kind, payload):
    return bytes([0xFF, kind]) + vlq(len(payload)) + payload


def write_midi(path, tpq=480):
    tempo = round(60_000_000 / BPM)
    tracks = [chunk([
        (0, meta(0x03, b"No Trumpet Woke the Sleeping Town")),
        (0, meta(0x51, tempo.to_bytes(3, "big"))),
        (0, meta(0x58, bytes([3, 2, 24, 8]))),          # 3/4
        (0, meta(0x59, bytes([0xFF, 0x00]))),           # one flat, major
    ])]
    names = {"S": "Soprano", "A": "Alto", "T": "Tenor", "B": "Bass"}
    for ch, v in enumerate(ORDER):
        ev = [(0, meta(0x03, names[v].encode())), (0, bytes([0xC0 | ch, 19]))]  # church organ
        t = 0
        for pitch, beats in VOICES[v]:
            end = t + beats * tpq
            ev.append((t, bytes([0x90 | ch, pitch, 84 if v == "S" else 72])))
            ev.append((end - 10, bytes([0x80 | ch, pitch, 0])))  # tiny gap: repeats re-articulate
            t = end
        tracks.append(chunk(ev))
    path.write_bytes(b"MThd" + struct.pack(">IHHH", 6, 1, len(tracks), tpq) + b"".join(tracks))


# ---------------------------------------------------------------- Audio

TABLE = 8192
HARMONICS = [(1, 1.0), (2, 0.42), (3, 0.16), (4, 0.11), (5, 0.035), (6, 0.025)]
_wave = [sum(a * math.sin(2 * math.pi * h * i / TABLE) for h, a in HARMONICS) for i in range(TABLE)]
_peak = max(map(abs, _wave))
WAVE = [x / _peak for x in _wave]

GAIN = {"S": 1.0, "A": 0.70, "T": 0.68, "B": 0.82}
PAN = {"S": -0.18, "A": 0.30, "T": -0.38, "B": 0.14}   # -1 left ... +1 right
ATTACK, RELEASE, GAP = 0.07, 0.16, 0.035              # seconds


def beat_times(verses=4):
    """Start time of every beat of the whole performance (plus the final end)."""
    spb = 60 / BPM
    times = [0.6]                                      # short lead-in
    total = 48 * verses
    for i in range(total):
        stretch = 1.0
        from_end = total - i                           # 1 == very last beat
        if 3 <= from_end <= 8:                         # ritardando into the final chord
            stretch = 1.0 + 0.45 * (9 - from_end) / 6
        elif from_end <= 2:                            # held final chord
            stretch = 2.6
        elif i % 48 >= 46:                             # a little breath between verses
            stretch = 1.12
        times.append(times[-1] + spb * stretch)
    return times


def add_note(left, right, pitch, start, end, voice):
    freq = 440.0 * 2 ** ((pitch - 69) / 12)
    n0 = int(start * RATE)
    hold = int((end - GAP - start) * RATE)
    att, rel = int(ATTACK * RATE), int(RELEASE * RATE)
    length = hold + rel

    env = array("d", [1.0]) * length
    for i in range(min(att, length)):
        env[i] = 0.5 - 0.5 * math.cos(math.pi * i / att)
    release_from = env[hold - 1]
    for i in range(rel):
        env[hold + i] = release_from * (0.5 + 0.5 * math.cos(math.pi * (i + 1) / rel))

    # two slightly detuned oscillators give a gentle choir-like shimmer
    table, mask = WAVE, TABLE - 1
    inc1 = freq * 2 ** (-2.0 / 1200) * TABLE / RATE
    inc2 = freq * 2 ** (+2.0 / 1200) * TABLE / RATE
    p1, p2 = (pitch * 977) % TABLE, (pitch * 3571) % TABLE
    # softer in the upper register so the soprano does not glare
    amp = GAIN[voice] * 0.5 * (1.0 - 0.004 * max(0, pitch - 60))
    angle = (PAN[voice] + 1) * math.pi / 4
    gl, gr = amp * math.cos(angle), amp * math.sin(angle)
    for i in range(length):
        s = (table[int(p1 + inc1 * i) & mask] + table[int(p2 + inc2 * i) & mask]) * env[i]
        left[n0 + i] += s * gl
        right[n0 + i] += s * gr


def reverb(dry, delays, wet=0.22, feedback=0.74, damp=0.35):
    """Small Schroeder reverb: four damped combs followed by two all-passes."""
    n = len(dry)
    mix = array("d", bytes(8 * n))
    for d in delays:
        buf, k, low = [0.0] * d, 0, 0.0
        for i in range(n):
            y = buf[k]
            low = y * (1 - damp) + low * damp
            buf[k] = dry[i] + low * feedback
            mix[i] += y * 0.25
            k += 1
            if k == d:
                k = 0
    for d in (556, 225):
        buf, k = [0.0] * d, 0
        for i in range(n):
            y = buf[k]
            x = mix[i]
            buf[k] = x + y * 0.5
            mix[i] = y - x * 0.5
            k += 1
            if k == d:
                k = 0
    for i in range(n):
        mix[i] = dry[i] * (1 - wet * 0.5) + mix[i] * wet
    return mix


def write_wav(path, verses=4):
    times = beat_times(verses)
    n = int((times[-1] + 1.6) * RATE)                  # room for the reverb tail
    left, right = array("d", bytes(8 * n)), array("d", bytes(8 * n))
    for v in ORDER:
        beat = 0
        for _ in range(verses):
            for pitch, beats in VOICES[v]:
                add_note(left, right, pitch, times[beat], times[beat + beats], v)
                beat += beats
    left = reverb(left, (1557, 1617, 1491, 1422))
    right = reverb(right, (1580, 1640, 1514, 1445))

    fade = int(0.8 * RATE)
    for ch in (left, right):
        for i in range(fade):
            ch[n - fade + i] *= 1 - (i + 1) / fade
    peak = max(max(map(abs, left)), max(map(abs, right)))
    scale = 32767 * 10 ** (-1.5 / 20) / peak           # normalise to -1.5 dBFS
    pcm = array("h", bytes(4 * n))
    pcm[0::2] = array("h", (int(round(x * scale)) for x in left))
    pcm[1::2] = array("h", (int(round(x * scale)) for x in right))
    if sys.byteorder == "big":
        pcm.byteswap()
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(pcm.tobytes())
    return n / RATE


if __name__ == "__main__":
    write_midi(HERE / "hymn.mid")
    seconds = write_wav(HERE / "hymn.wav")
    print(f"hymn.mid written; hymn.wav written ({seconds:.1f} s)")
