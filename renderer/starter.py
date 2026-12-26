"""ChartFlare starter kit. Run python renderer/starter.py --help from the repository root. For the gold line use python reference/render.py -o my-nasdaq.mp4."""
import argparse
import csv
import math
import wave
from pathlib import Path
from tempfile import mkdtemp
from types import SimpleNamespace

import numpy as np

from market_cinema import RATE, effects, render
from timeline import Timeline, read_points


def save(path, signal):
    with wave.open(str(path), "wb") as audio:
        audio.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        audio.writeframes((np.clip(signal, -1, 1) * 32767).astype("<i2").tobytes())


def score(track):
    """Tideglass, 108 BPM. Leave space for the strike and resolve on the pullback."""
    beat = track.beat
    bus = np.zeros(round((track.duration + .5) * RATE))
    rng = np.random.default_rng(108)

    def note(at, length, midi, gain, decay):
        start = round(at * beat * RATE)
        out = bus[start:start + round(length * beat * RATE)]
        t = np.arange(len(out)) / RATE
        phase = 2 * np.pi * 440 * 2 ** ((midi - 69) / 12) * t
        env = np.minimum(t * (200 if decay else 5), 1) * np.exp(-decay*t)
        env *= np.minimum((len(out)/RATE - t)*6, 1)
        out += gain * env * (np.sin(phase) + .24*np.sin(2.003*phase))

    chords = [(38, 53, 57, 64), (34, 53, 57, 62), (41, 57, 60, 67),
              (36, 55, 60, 64), (38, 53, 57, 65), (34, 50, 53, 57),
              (31, 50, 58, 65), (36, 55, 60, 64), (38, 53, 57, 64)]
    for bar, chord in enumerate(chords):
        pos = bar * 4
        for pitch in chord[1:]:
            note(pos, 4.5, pitch, .075, 0)
        for j in range(8):
            at = pos + j/2
            if 18 <= at < 23 or at >= 33:
                continue
            if j % 2 == 0:
                note(at, 1, chord[0], .26, 4)
            if j % 2 == 0 or 8 <= at < 18 or at >= 28:
                pitch = chord[(1, 2, 3, 2, 1, 3, 2, 3)[j]] + 12
                note(at, 1.3, pitch, .128, 5)
                note(at + .75, .8, pitch, .032, 7)
            if at >= 4 and j % 2:
                k = round(at * beat * RATE)
                hat = bus[k:k+3000]
                hat += .028*rng.normal(size=len(hat))*np.exp(-np.arange(len(hat))/650)
    note(33, 4, 38, .19, 1)
    note(33, 4, 74, .15, 1.5)
    return .85 * bus / max(.01, np.max(np.abs(bus)))


def nasdaq(path, target):
    """Sample a local FRED NASDAQCOM file. Keep the first and last valid closes."""
    prices = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        if "NASDAQCOM" not in (rows.fieldnames or []):
            raise ValueError("Expected a FRED NASDAQCOM CSV")
        for row in rows:
            value = row["NASDAQCOM"]
            if value not in ("", ".", None):
                price = float(value)
                if not math.isfinite(price) or price <= 0:
                    raise ValueError("Invalid close")
                prices[row.get("observation_date") or row["DATE"]] = price
    days = sorted(prices)
    if len(days) < 2:
        raise ValueError("Need at least two closes")
    selected = [days[i] for i in np.linspace(0, len(days)-1, min(45, len(days)), dtype=int)]
    moves = [0] + [math.log(prices[b]/prices[a]) for a, b in zip(selected, selected[1:])]
    labels = {}
    for sign, kinds in [(1, ["burst", "burst", "lift", "lift"]), (-1, ["strike", "strike"])]:
        ranked = sorted(range(1, len(moves)), key=lambda i: sign*moves[i], reverse=True)
        for i, kind in zip(ranked, kinds):
            if sign*moves[i] >= .025:
                labels[i] = kind
    with target.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["date", "close", "beat", "event", "effect"])
        for i, day in enumerate(selected):
            writer.writerow([day, prices[day], round(33*i/(len(selected)-1), 5), "", labels.get(i, "")])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nasdaq", type=Path, help="Local NASDAQCOM.csv from FRED")
    parser.add_argument("--font", type=Path)
    parser.add_argument("--audio-only", action="store_true")
    args = parser.parse_args()
    folder = Path(mkdtemp(prefix="chartflare-", dir="."))
    print(folder.resolve(), flush=True)
    source = Path(__file__).resolve().parents[1]/"reference"/"nasdaq.csv"
    title = "纳斯达克综合指数 · 收盘选点"
    if args.nasdaq:
        source = folder / "sampled.csv"
        nasdaq(args.nasdaq, source)
        title = "NASDAQ Composite · FRED · 采样"
    track = Timeline(read_points(source), 108, 30, 0)
    music = folder / "Tideglass.wav"
    save(music, score(track))
    for i, name in enumerate(("lift", "burst", "strike")):
        _, signal = next(effects(SimpleNamespace(hits=[(0, name, i)])))
        save(folder / (name + ".wav"), signal)
    if not args.audio_only:
        render(source, folder / "film.mp4", title, music=music, font=args.font)


if __name__ == "__main__":
    main()