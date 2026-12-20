"""A local recording bank. Never mix in procedural substitutes."""
from pathlib import Path

import numpy as np

# Accept short names or the numeric suffixes of the original recording pack.
SOURCES = dict(kick="455285", fireworks="443169", thunder="464187",
               electric="386160", zoom="452953")


def recorded(track, directory, decode, rate):
    folder = Path(directory)
    if not folder.is_dir():
        raise ValueError(f"Missing SFX directory: {folder}")
    bank = {}
    required = set()
    for _, kind, _ in track.hits:
        if kind == "strike":
            required.update(("electric", "thunder"))
        else:
            required.add("kick")
            if kind == "burst":
                required.add("fireworks")
    if track.opening:
        required.update(("kick", "zoom"))
    for key in sorted(required):
        files = [p for p in folder.iterdir() if p.is_file() and
                 p.suffix.lower() in (".wav", ".flac", ".mp3", ".m4a") and
                 (p.stem == key or p.stem.endswith("-"+SOURCES[key]))]
        if len(files) != 1:
            raise ValueError(f"Expected exactly one {key} recording in {folder}, got {len(files)}")
        path = files[0]
        blocks, count = [], 0
        for data in decode(path):
            blocks.append(data)
            count += data.shape[1]
            if count >= rate*8:
                break
        if not count:
            raise ValueError(f"Empty recording: {path}")
        samples = np.concatenate(blocks, axis=1)
        # The original zoom bank contains several passes. Use just one.
        if key == "zoom" and path.stem.endswith("-452953"):
            samples = samples[:, round(3.28*rate):round(5.10*rate)]
        volume = np.max(np.abs(samples), axis=0)
        peak = volume.max(initial=0.)
        if not np.isfinite(peak) or peak < 1e-6:
            raise ValueError(f"Silent or invalid recording: {path}")
        onsets = np.flatnonzero(volume > .055*peak)
        start = 0 if key == "zoom" else max(0, onsets[0]-round(.002*rate))
        bank[key] = samples[:, start:]/peak

    # Schedule before slicing. A late prologue tail must not cross the rewind.
    events = []
    opening = track.opening
    for j, (sec, kind, row) in enumerate(track.hits):
        end = opening["reverse_at"] if opening and sec < opening["reverse_at"] else track.duration
        if getattr(track, "scene", None) and row in track.scene.run_rows and j+1 < len(track.hits):
            end = min(end, track.hits[j+1][0]-.02)
        if kind == "strike":
            events.extend([(sec, "electric", .31, min(end, sec+.44)),
                           (sec+.035, "thunder", .33, min(end, sec+1.38))])
        else:
            events.append((sec, "kick", .45 if kind == "burst" else .32, min(end, sec+.55)))
            if kind == "burst":
                events.append((sec+.061, "fireworks", .24, min(end, sec+1.1)))
    if opening:
        a, b = opening["reverse_at"], opening["resume_at"]
        duration = min(b-a, bank["zoom"].shape[1]/rate)
        events.extend([((a+b-duration)/2, "zoom", .31, (a+b+duration)/2),
                       (b, "kick", .26, min(b+.38, track.duration))])

    for start, key, gain, stop in sorted(events):
        sample = round(start*rate)
        n = min(bank[key].shape[1], round(stop*rate)-sample)
        if n <= 1:
            continue
        src = bank[key]
        # Center a short rewind on the actual swell, with no time stretching.
        left = 0
        if key == "zoom":
            left = int(np.clip(np.argmax(np.max(abs(src), axis=0))-n//2, 0, src.shape[1]-n))
        fade = min(n//2, round(rate*(.17 if key == "zoom" else .055)))
        attack = fade if key == "zoom" else min(fade, round(rate*.002))
        block = src[:, left:left+n].copy()*gain
        block[:, :attack] *= np.linspace(0, 1, attack)
        block[:, -fade:] *= np.linspace(1, 0, fade)
        yield sample, block