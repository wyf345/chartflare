"""Render an authored price timeline to H.264 + AAC with no network access."""
from __future__ import annotations

import argparse
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import av
import numpy as np

from timeline import Timeline, read_points
from visuals import Renderer, font_file

RATE = 48000


def music_stream(path):
    """Decode a local song in original order. No looping or automatic edits."""
    with av.open(str(path)) as src:
        if not src.streams.audio:
            raise ValueError("音乐文件没有音轨")
        convert = av.AudioResampler(format="fltp", layout="stereo", rate=RATE)
        for frame in src.decode(audio=0):
            for block in convert.resample(frame):
                yield block.to_ndarray()
        for block in convert.resample(None):
            yield block.to_ndarray()


def effects(track):
    """Return short mono effect buffers paired with sample-accurate start indices."""
    for sec, kind, idx in track.hits:
        rng = np.random.default_rng(8000+idx)
        t = np.arange(RATE*2) / RATE
        air = rng.normal(size=len(t))
        if kind == "strike":
            low = np.convolve(air, np.hanning(301)/10, mode="same")
            cue = .19*air*np.exp(-33*t) + .18*low*np.exp(-2.5*t)*(1-np.exp(-25*t))
        else:
            big = kind == "burst"
            drum = np.sin(2*np.pi*(59*t + 2.8*(1-np.exp(-44*t))))
            cue = (.58 if big else .35)*np.exp(-10*t)*(drum + .28*np.sin(2*np.pi*171*t))
            # The impulse leads the shell. Little crackles decay after the bloom.
            for delay in ([.035, .145, .215] if big else [.045]):
                u = np.maximum(t-delay, 0)
                cue += .095*air*(u>0)*np.exp(-22*u)
            for start in rng.uniform(.1, .7, 32 if big else 9):
                j = round(start*RATE)
                cue[j:j+520] += air[j:j+520]*np.linspace(.095, 0, 520)
        cue *= 1.27 * np.minimum(t/.002, 1)*np.minimum((2-t)/.07, 1)
        yield round(sec*RATE), cue.astype("float32")


def soundtrack(track):
    """Layer optional local recordings over the procedural cues."""
    folder = Path(__file__).resolve().parent / "assets" / "sfx"
    bank = {}
    for key, number in zip(("kick", "fireworks", "thunder", "electric", "zoom"),
                           (455285, 443169, 464187, 386160, 452953)):
        for path in sorted(folder.glob("*")):
            if path.suffix.lower() not in (".mp3", ".wav", ".flac"):
                continue
            if path.stem != key and not path.stem.endswith("-" + str(number)):
                continue
            chunks = []
            count = 0
            for data in music_stream(path):
                chunks.append(data.mean(axis=0))
                count += data.shape[1]
                if count >= RATE * 5:
                    break
            if chunks:
                wave = np.concatenate(chunks)
                active = np.flatnonzero(abs(wave) > .045 * abs(wave).max())
                if active.size:
                    wave = wave[max(0, active[0]-96):]
                    bank[key] = wave / max(.001, abs(wave).max())
            break
    print("Local SFX:", ", ".join(bank) or "none (synthesis only)")

    def layer(dst, key, delay, gain, rate=1):
        if key not in bank:
            return
        src = bank[key]
        out = dst[round(delay*RATE):][:int(len(src)/rate)]
        pos = np.arange(len(out))
        env = np.minimum(1, np.minimum(pos/96, (len(out)-pos)/4800))
        out += gain * env * np.interp(pos*rate, np.arange(len(src)), src)

    opening = track.opening
    def sweep():
        length = round((opening["resume_at"] - opening["reverse_at"])*RATE)
        u = np.arange(length) / length
        a = np.random.default_rng(87).normal(size=length)
        a = np.convolve(a, np.hanning(40)/4, mode="same")
        sound = .08*a + .11*np.sin(2*np.pi*u*length/RATE*(600-257*u))
        return round(opening["reverse_at"]*RATE), (sound*np.sin(np.pi*u)**2).astype("float32")

    inserted = False
    for (start, cue), (_, kind, idx) in zip(effects(track), track.hits):
        if kind == "strike":
            layer(cue, "electric", 0, .58)
            layer(cue, "thunder", .035, .78)
        else:
            big = kind == "burst"
            layer(cue, "kick", 0, .72 if big else .48, .94 if big else 1.06)
            layer(cue, "fireworks", .055, .68 if big else .23)
            if big:
                layer(cue, "fireworks", .24, .37, 1.15)
        if opening and start < opening["reverse_at"]*RATE:
            # Cut the prologue tail before the rewind. The backing track keeps playing.
            cue = cue[:max(0, round(opening["reverse_at"]*RATE)-start)]
            fade = min(len(cue), RATE//14)
            if fade:
                cue[-fade:] *= np.linspace(1.,0.,fade)
        elif opening and not inserted:
            yield sweep()
            inserted = True
        if len(cue):
            yield start, cue
    if opening and not inserted:
        yield sweep()

    t = np.arange(round(3.6*track.beat*RATE))/RATE
    u = t/(3.6*track.beat)
    noise = np.random.default_rng(41).normal(size=len(t))
    sweep = np.convolve(noise, np.hanning(64), mode="same") * .022
    sweep += .13*np.sin(2*np.pi*t*(165-58*u))
    tail = sweep * np.sin(np.pi*u)**2
    layer(tail, "zoom", 0, .47)
    yield round((track.times[-1]+.4*track.beat)*RATE), tail.astype("float32")


def encode(out, view, music=None, fx_gain=1.0):
    track = view.tl
    size = RATE//track.fps
    active = []
    upcoming = iter(soundtrack(track))
    pending = next(upcoming, None)
    song = music_stream(music) if music else iter(())
    buffer = np.zeros((2, 0), dtype="float32")
    with av.open(str(out), "w", options={"movflags": "+faststart"}) as mux:
        video = mux.add_stream("libx264", rate=track.fps)
        video.width, video.height = view.width, view.height
        video.pix_fmt = "yuv420p"
        video.options = {"preset": "veryfast", "crf": "16"}
        audio = mux.add_stream("aac", rate=RATE)
        audio.layout = "stereo"
        audio.bit_rate = 192000
        for i in range(track.frames):
            if i % (2*track.fps) == 0:
                print(f"{i}/{track.frames}", flush=True)
            picture = av.VideoFrame.from_ndarray(view.frame(i), format="rgb24")
            picture.pts, picture.time_base = i, Fraction(1, track.fps)
            for packet in video.encode(picture):
                mux.mux(packet)
            start = i*size
            block = np.zeros((2, size), dtype="float32")
            if music:
                while buffer.shape[1] < size:
                    part = next(song, None)
                    if part is None:
                        raise ValueError(f"音乐不足 {track.duration:.2f} 秒，请另选完整音轨或重新编排")
                    buffer = np.concatenate([buffer, part], axis=1)
                block += .43*buffer[:, :size]
                buffer = buffer[:, size:]
            while pending and pending[0] < start+size:
                active.append(pending)
                pending = next(upcoming, None)
            active = [(a,x) for a,x in active if a+len(x)>start]
            for a, samples in active:
                j = max(0, a-start)
                k = max(0, start-a)
                part = samples[k:k+size-j]
                block[:, j:j+len(part)] += fx_gain*part
            left = (track.frames-i)*size - np.arange(size)
            block *= np.minimum(1, left/(RATE*.32))
            af = av.AudioFrame.from_ndarray(.91*np.tanh(block), format="fltp", layout="stereo")
            af.sample_rate, af.pts, af.time_base = RATE, start, Fraction(1, RATE)
            for packet in audio.encode(af):
                mux.mux(packet)
        for stream in (video, audio):
            for packet in stream.encode():
                mux.mux(packet)


def render(csv_path, output, title, bpm=108, fps=30, offset=0.0, width=540,
           music=None, font=None, fx_gain=1.0, linear=False, opening=None):
    if output.suffix.lower() != ".mp4":
        raise ValueError("输出文件应为 .mp4")
    if output.exists():
        raise FileExistsError(f"已存在 {output}，请换一个输出名")
    if not title.strip() or len(title)>34 or not 0 <= fx_gain <= 2:
        raise ValueError("标题需 1–34 字，效果声音量范围 0–2")
    if width not in (540,1080):
        raise ValueError("支持宽度 540 或 1080")
    track = Timeline(read_points(csv_path, linear=linear), bpm, fps, offset,
                     linear=linear, opening=opening)
    view = Renderer(track, title, font_file(font), width)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as folder:
        tmp = Path(folder)/"render.mp4"
        encode(tmp, view, music, fx_gain)
        with av.open(str(tmp)) as result:
            if result.streams.video[0].frames != track.frames:
                raise RuntimeError("视频帧数不符")
        if output.exists():
            raise FileExistsError(output)
        tmp.rename(output)
    print(f"{output} · {track.duration:.2f} s")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", nargs="?", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("demo.mp4"))
    parser.add_argument("--title")
    parser.add_argument("--music", type=Path)
    parser.add_argument("--font", type=Path)
    parser.add_argument("--bpm", type=float, default=108)
    parser.add_argument("--fps", type=int, choices=[24,30,60], default=30)
    parser.add_argument("--offset", type=float, default=0)
    parser.add_argument("--fx-gain", type=float, default=1)
    parser.add_argument("--width", type=int, choices=[540,1080], default=540)
    parser.add_argument("--linear", action="store_true", help="Linear axis with zero and signed prices")
    parser.add_argument("--opening", type=Path, help="JSON prologue, rewind and landing plan")
    args = parser.parse_args()
    example = Path(__file__).with_name("example.csv")
    source = args.csv or example
    title = args.title or source.stem
    if source.resolve() == example.resolve():
        title = "海风指数 · 虚构示例"
    try:
        render(source, args.output, title, args.bpm, args.fps, args.offset,
               args.width, args.music, args.font, args.fx_gain, args.linear, args.opening)
    except (ValueError, OSError, RuntimeError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()
