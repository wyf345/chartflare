"""Six-second silent animation. Python 3.10+, Pillow 10.1+, FFmpeg with libx264."""
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUTPUT = Path("percent-demo.mp4")
FPS = 24
BG, INK, GOLD, MINT = "#0a1528", "#ecf5ff", "#ffcb67", "#67edca"
fonts = {n: ImageFont.load_default(size=n) for n in (22, 30, 46, 92)}


def ease(x):
    x = min(1, max(0, x))
    return x*x*(3-2*x)


def frame(t):
    im = Image.new("RGB", (540, 960), BG)
    d = ImageDraw.Draw(im)

    def label(y, value, size, color=INK, x=270):
        d.text((x, y), value, font=fonts[size], anchor="mm", fill=color)

    label(95, "ChartFlare    /    01", 22, MINT)
    label(185, "100   -50%   +50%   ?", 46)
    label(325, "100" if t < 1.8 else "50" if t < 4 else "75", 92)
    for i in range(4):
        x = 99 + 114*i
        d.ellipse((x-48, 451, x+48, 547), outline="#566682", width=3)
        y = 499
        if i >= 2:
            if t < 1.8:
                y += round(540*ease((t-1)/.8))
            elif i == 2 and t >= 3.2:
                y += round(540*(1-ease((t-3.2)/.8)))
            else:
                continue
        d.ellipse((x-43, y-43, x+43, y+43), fill=MINT if i == 2 and t >= 4 else GOLD)
        label(y, "25", 30, BG, x)
    if 1.8 <= t < 4:
        d.rounded_rectangle((43, 437, 269, 561), 52, outline=MINT, width=4)
    if 1.8 <= t < 3.2 or t >= 4:
        label(669, "50 x 50% = 25" if t < 4 else "50 + 25 = 75", 46, MINT)
    if t >= 4.4:
        label(770, "100 - 75 = 25", 30, GOLD)
    return im


if __name__ == "__main__":
    if OUTPUT.exists():
        raise SystemExit("Move percent-demo.mp4 before running again.")
    with subprocess.Popen(["ffmpeg", "-v", "error", "-n", "-f", "rawvideo",
                           "-pix_fmt", "rgb24", "-s", "540x960", "-r", str(FPS),
                           "-i", "-", "-an", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", str(OUTPUT)], stdin=subprocess.PIPE) as proc:
        for i in range(6*FPS):
            proc.stdin.write(frame(i/FPS).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise SystemExit("FFmpeg failed.")
    print(OUTPUT.resolve())
