#!/usr/bin/env python3
"""Voice-leading check for "No Trumpet Woke the Sleeping Town" (tune SMALL HOURS).

Pitches are transcribed from hymn-notes.md as (MIDI pitch, beats); ties are one note.
This script only reports; it never changes the music.
"""
from itertools import combinations

NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
_BASE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(name):
    step, rest = name[0], name[1:]
    alter = 0
    if rest[0] == "b":
        alter, rest = -1, rest[1:]
    return 12 * (int(rest) + 1) + _BASE[step] + alter


def voice(text):
    return [(midi(n), int(d)) for n, d in (tok.split(":") for tok in text.split() if tok != "|")]


# Bars:  pickup | 1 | 2 | ... | 16   (a note tied over a barline is written once, at its start)
S = voice("C4:1 | F4:2 G4:1 | A4:2 F4:1 | Bb4:2 A4:1 | G4:2 G4:1 | A4:2 Bb4:1 | C5:2 D5:1 | C5:5 | C5:1 |"
          " D5:2 C5:1 | Bb4:2 A4:1 | G4:2 F4:1 | D4:2 D4:1 | F4:2 G4:1 | A4:1 Bb4:1 G4:1 | F4:5")
A = voice("C4:1 | C4:2 C4:1 | C4:2 D4:1 | F4:2 F4:1 | E4:2 E4:1 | F4:2 G4:1 | F4:2 F4:1 | E4:5 | F4:1 |"
          " F4:2 F4:1 | F4:2 F4:1 | E4:2 D4:1 | Bb3:2 Bb3:1 | C4:2 D4:1 | C4:2 Bb3:1 | A3:5")
T = voice("A3:1 | A3:2 G3:1 | F3:2 A3:1 | Bb3:2 C4:1 | C4:2 C4:1 | C4:2 D4:1 | C4:2 B3:1 | G3:3 | Bb3:2 A3:1 |"
          " Bb3:2 C4:1 | D4:2 D4:1 | Bb3:2 A3:1 | G3:2 F3:1 | F3:2 F3:1 | F3:1 E3:1 E3:1 | F3:5")
B = voice("F3:1 | F3:2 E3:1 | F3:2 D3:1 | D3:2 C3:1 | C3:2 C3:1 | F3:2 Bb3:1 | A3:2 G3:1 | C3:5 | F3:1 |"
          " Bb3:2 A3:1 | G3:2 F3:1 | C3:2 D3:1 | G2:2 Bb2:1 | A2:2 Bb2:1 | C3:2 C3:1 | F2:5")

VOICES = {"S": S, "A": A, "T": T, "B": B}
RANGES = {"S": ("C4", "F5"), "A": ("G3", "D5"), "T": ("C3", "G4"), "B": ("E2", "C4")}
TOTAL = 48


def name(p):
    return f"{NAMES[p % 12]}{p // 12 - 1}"


def position(beat):
    """Beat offset from the start -> 'bar N beat M' (pickup is bar 0, beat 3)."""
    if beat == 0:
        return "pickup"
    bar, b = divmod(int(beat) - 1, 3)
    return f"bar {bar + 1} beat {b + 1}"


def timeline(notes):
    out, t = [], 0
    for p, d in notes:
        out.append((t, t + d, p))
        t += d
    return out


def sounding(tl, t):
    return next(p for a, b, p in tl if a <= t < b)


def chord_label(pitches):
    """Rough chord name from the pitch classes (bass-aware), for reading the listing."""
    pcs = {p % 12 for p in pitches}
    bass = min(pitches) % 12
    shapes = [("", {0, 4, 7}), ("m", {0, 3, 7}), ("dim", {0, 3, 6}), ("7", {0, 4, 7, 10}),
              ("maj7", {0, 4, 7, 11}), ("m7", {0, 3, 7, 10}), ("m7b5", {0, 3, 6, 10}),
              ("sus4", {0, 5, 7}), ("7sus4", {0, 5, 7, 10})]
    found = []
    for root in range(12):
        rel = {(p - root) % 12 for p in pcs}
        for suffix, shape in shapes:
            omit5 = shape - {7} if len(shape) == 4 else None
            omit5_triad = {0, 4} if suffix == "" else {0, 3} if suffix == "m" else None
            if rel == shape or rel == omit5 or rel == omit5_triad:
                rank = (0 if rel == shape else 1, 0 if root == bass else 1)
                label = NAMES[root] + suffix + ("" if root == bass else "/" + NAMES[bass])
                found.append((rank, label + ("" if rel == shape else " (no 5th)")))
    return min(found)[1] if found else "(non-triadic / open)"


def main():
    print("== Durations ==")
    for v, notes in VOICES.items():
        total = sum(d for _, d in notes)
        print(f"{v}: {total} beats {'OK' if total == TOTAL else 'MISMATCH (expected 48)'}")

    tls = {v: timeline(n) for v, n in VOICES.items()}
    onsets = sorted({a for tl in tls.values() for a, _, _ in tl})
    chords = [(t, {v: sounding(tl, t) for v, tl in tls.items()}) for t in onsets]

    print("\n== Chords at each onset (S A T B) ==")
    for t, c in chords:
        print(f"{position(t):13s} " + " ".join(f"{name(c[v]):4s}" for v in "SATB") + f"  {chord_label(c.values())}")

    parallels, contrary = [], []
    for (t0, c0), (t1, c1) in zip(chords, chords[1:]):
        for x, y in combinations("SATB", 2):
            if c0[x] == c1[x] or c0[y] == c1[y]:
                continue
            i0, i1 = c0[x] - c0[y], c1[x] - c1[y]
            if i0 % 12 != i1 % 12 or i1 % 12 not in (0, 7):
                continue
            kind = "fifth" if i1 % 12 == 7 else ("unison" if i1 == 0 else "octave")
            line = (f"{x}-{y} {kind}: {position(t0)} -> {position(t1)}: "
                    f"{x} {name(c0[x])}->{name(c1[x])}, {y} {name(c0[y])}->{name(c1[y])}")
            same_direction = (c1[x] - c0[x]) * (c1[y] - c0[y]) > 0
            (parallels if same_direction else contrary).append(line)

    crossing, ranges, spacing = [], [], []
    for t, c in chords:
        for x, y in (("S", "A"), ("A", "T"), ("T", "B")):
            if c[x] < c[y]:
                crossing.append(f"{position(t)}: {x} {name(c[x])} below {y} {name(c[y])}")
        for x, y in (("S", "A"), ("A", "T")):
            if c[x] - c[y] > 12:
                spacing.append(f"{position(t)}: {x} {name(c[x])} / {y} {name(c[y])} ({c[x] - c[y]} semitones)")
    for v, tl in tls.items():
        lo, hi = map(midi, RANGES[v])
        for a, _, p in tl:
            if not lo <= p <= hi:
                ranges.append(f"{v} {position(a)}: {name(p)} outside {RANGES[v][0]}-{RANGES[v][1]}")

    for title, items in (("Parallel perfect fifths / octaves / unisons (similar motion)", parallels),
                         ("Consecutive fifths / octaves by contrary motion (for information)", contrary),
                         ("Voice crossing", crossing), ("Out of range", ranges),
                         ("Spacing over an octave (S-A, A-T)", spacing)):
        print(f"\n== {title} ==")
        print("\n".join(items) if items else "none")


# Every part needs a note to start on every syllable. Syllables start on each soprano note
# except the second note of the bar 14 slur (beat offset 41).
MELISMA_BEATS = {41}


def onsets(notes):
    return {start for start, _, _ in timeline(notes)}


def syllable_check():
    print("\n== Syllables with no note to sing them on (A, T, B) ==")
    syllables = onsets(S) - MELISMA_BEATS
    missing = [f"{k}: {position(b)}" for k in "ATB" for b in sorted(syllables - onsets(VOICES[k]))]
    print("\n".join(missing) if missing else "none")
    return not missing


if __name__ == "__main__":
    main()
    raise SystemExit(0 if syllable_check() else 1)
