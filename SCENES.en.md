# Editing a scene

[简体中文](SCENES.md) · [Quick start](README.en.md)

The [CSV](examples/island.en.csv) sets price timing. The [opening](examples/island.en.json) sets the rewind. Edit the [scene](examples/island.en.scene.json) to change how long a headline stays up. Try moving the first factory headline from beat 13.5 to 13 while leaving the price and the buyer unchanged.

## Check the edit

Run these commands from the project root after installing the dependencies.

```sh
python market_cinema.py examples/island.en.csv --linear --opening examples/island.en.json --scene examples/island.en.scene.json --bpm 108 --inspect
python preview.py examples/island.en.csv --linear --opening examples/island.en.json --scene examples/island.en.scene.json --bpm 108 --at 3.17 10 14 19.9 -o island.en.shots.png
python cinema_demo.py --scene --en
```

The first command reports timing, hits, recording count and warnings without encoding. The second takes four times in seconds. The third renders the fictional example with the built-in score. Use a fresh output name or move an existing file before rendering again.

## How beats work

In a version 1 scene, each track holds ordered `[beat, value]` pairs. Values persist until replaced or cleared with `null`. Beat zero is the first downbeat of the finished film. Screen time in seconds equals `offset + beat × 60 / bpm`. Six opening beats and three rewind beats put CSV row 3 on beat 9, five seconds in at 108 BPM and zero offset.

- A supplied `title` or `detail` track controls that line independently. Use up to 34 or 60 characters respectively. Omit the track to keep the CSV text.
- Define each participant in `actors` with a `name` and optional `icon` file inside the scene folder. Set `left` and `right` by ID. The short `relation` line can change without swapping either participant.
- Define `places` as longitude and latitude in degrees. On the `map` track, use `["island"]` for a point, `["island","grid"]` for a link and `["island","grid","break"]` for an interruption. The [offline coastline](assets/COAST.md) shows no national boundaries.
- The optional `comparison` uses a beat window (`start`, `end`), a series `name` and at least two increasing `[row, price]` pairs in `points`. Count CSV rows from zero without the header. All referenced rows must already be visible by the start. Use `focus` for a sampled row and `primary` for the main label. Row 13 compares −22 and 34 in the same unit. Use `--linear` for nonpositive values.
- For repeated dates, include a `time` column with strictly increasing local times on that day, such as `09:30` and `09:30:01`. Normalize time zones before importing.

## Bring your own audio

Use a track and recordings you have permission to publish. Replace the example paths, tempo and in-point below. Run once with `--inspect` in place of `-o cut.mp4` to check the media first.

```sh
python market_cinema.py examples/island.en.csv --linear --opening examples/island.en.json --scene examples/island.en.scene.json --bpm 108 --music song.wav --music-start 12.5 --music-gain 0.43 --sfx-dir assets/sfx -o cut.mp4
```

The music starts 12.5 seconds into the file and plays at its original speed. Supply enough audio for the entire cut. Scene mode in `market_cinema.py` adds no automatic score or synthetic effects. Omit `--sfx-dir` for music alone. The release attachments reuse the public v1.0.0 mix.

The [recording directory](README.en.md#layered-sound-effects) accepts WAV, FLAC, MP3 and M4A. A rise uses `kick`, a burst adds `fireworks`, a fall needs `electric` and `thunder`, and the rewind uses `zoom` and a landing `kick`. Each required sound must match exactly one file. Missing or duplicate matches stop the render.