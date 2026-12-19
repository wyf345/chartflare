"""Render the fictional island market with a continuous, synthesized score."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from market_cinema import render
from starter import save, score
from timeline import Timeline, read_points


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--en", action="store_true")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--relay", action="store_true", help="Three-way call and price cascade")
    parser.add_argument("--sfx-dir", type=Path)
    mode.add_argument("--scene", action="store_true",
                        help="Add map, independent titles and a price comparison")
    parser.add_argument("--font", type=Path)
    parser.add_argument("-o", type=Path)
    args = parser.parse_args()
    name = "island.en" if args.en else "island"
    folder = Path(__file__).parent / "examples"
    source, plan = folder / (name+".csv"), folder / (name+".json")
    scene = folder / (name+".scene.json") if args.scene else None
    title = "Island power / fictional" if args.en else "海岛电价 · 虚构示例"
    if args.relay:
        name = "relay.en" if args.en else "relay"
        source, plan, scene = folder/"relay.csv", None, folder/(name+".scene.json")
    track = Timeline(read_points(source, linear=True), linear=True, opening=plan, scene=scene)
    with TemporaryDirectory() as tmp:
        wav = Path(tmp) / "Tideglass.wav"
        save(wav, score(track))
        render(source, args.o or Path(name+('.scene.mp4' if scene else '.mp4')), title, music=wav, font=args.font,
               linear=True, opening=plan, scene=scene, sfx_dir=args.sfx_dir)


if __name__ == "__main__":
    main()