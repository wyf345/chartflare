"""Render a four-shot ChartFlare contact sheet using generic chart cues. For the gold line use python reference/render.py -o my-nasdaq.mp4."""
import argparse
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from timeline import Timeline, read_points
from visuals import Renderer, font_file


def keyframes(track, seconds=None):
    """Choose lift, burst, contact and overview, with a fallback for quiet charts."""
    if seconds is not None:
        if len(seconds) != 4 or any(not 0 <= s < track.duration for s in seconds):
            raise ValueError(f"请指定四个时间点，每个都在 0 至 {track.duration:.3f} 秒内，不含终点")
        return [min(round(s * track.fps), track.frames - 1) for s in seconds]
    times = []
    for effect, delay in [("lift", .15), ("burst", .30), ("strike", .015)]:
        hit = next((s for s, kind, _ in track.hits if kind == effect), None)
        if hit is not None:
            times.append(hit + delay)
    for fraction in (.25, .55, .8, .4, .65):
        if len(times) == 3:
            break
        span = track.times[-1] - track.times[0]
        t = track.times[0] + fraction * span
        if all(abs(t - x) > .07 * span for x in times):
            times.append(t)
    return sorted(min(round(s * track.fps), track.frames - 2) for s in times) + [track.frames - 1]


def sheet(view, frames):
    paper = Image.new("RGB", (1600, 974), "#10151e")
    ink = ImageDraw.Draw(paper)
    gold, white, grey = "#ffd184", "#f7f9fd", "#a8b6c9"

    def text(x, y, s, size, color, anchor="lt"):
        font = ImageFont.truetype(view.font_path, size)
        ink.text((x, y), s, font=font, fill=color, anchor=anchor)

    ink.line([(52, 92), (77, 61), (94, 78), (122, 41)], fill=gold, width=8)
    for i in range(8):
        a = i * math.pi / 4
        ink.line([(122 + r*math.cos(a), 41 + r*math.sin(a)) for r in (7, 17)], fill=gold, width=3)
    text(164, 37, "ChartFlare", 56, white)
    text(1548, 50, "Turn market history into cinematic motion.", 31, grey, "rt")
    ink.line((52, 141, 1548, 141), fill="#303945", width=2)
    for i, frame in enumerate(frames):
        x = 53 + i * 378
        elapsed = frame/view.tl.fps
        text(x, 176, f"0{i+1}    /    {int(elapsed//60):02d}:{elapsed%60:05.2f}", 23, gold)
        shot = Image.fromarray(view.frame(frame))
        paper.paste(shot.resize((360, 640), Image.Resampling.LANCZOS), (x, 222))
    text(53, 909, "SCENE     /     PREVIEW" if view.tl.scene else "CHART     /     PREVIEW", 21, grey)
    text(1547, 909, f"9:16     /     {view.tl.fps} FPS     /     {view.tl.duration:.2f} S", 21, grey, "rt")
    return paper


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    example = Path(__file__).resolve().parents[1]/"reference"/"nasdaq.csv"
    parser.add_argument("csv", type=Path, nargs="?", default=example)
    parser.add_argument("--title")
    parser.add_argument("--font", type=Path)
    parser.add_argument("--bpm", type=float, default=108)
    parser.add_argument("--fps", type=int, choices=[24, 30, 60], default=30)
    parser.add_argument("--offset", type=float, default=0)
    parser.add_argument("--at", type=float, nargs=4, metavar="SECONDS")
    parser.add_argument("-o", "--output", type=Path, default=Path("preview.png"))
    parser.add_argument("--linear", action="store_true")
    parser.add_argument("--scene", type=Path)
    parser.add_argument("--opening", type=Path)
    args = parser.parse_args()
    if args.output.suffix.lower() != ".png":
        parser.error("预览文件应为 .png")
    try:
        track = Timeline(read_points(args.csv, linear=args.linear), args.bpm, args.fps, args.offset,
                         linear=args.linear, opening=args.opening, scene=args.scene)
        frames = keyframes(track, args.at)
        title = args.title or args.csv.stem
        if not args.title and args.csv.resolve() == example.resolve():
            title = "纳斯达克综合指数 · 收盘选点"
        if not title.strip() or len(title) > 34:
            raise ValueError("标题需 1–34 字")
        view = Renderer(track, title, font_file(args.font))
        image = sheet(view, frames)
        args.output.parent.mkdir(exist_ok=True, parents=True)
        with args.output.open("xb") as out:
            image.save(out, format="PNG")
        print(args.output, "·", frames)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()