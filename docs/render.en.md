# Can the local tools express this scene?

Use the dedicated reference script for the gold line. Generic previews choose effect cues automatically. Scene exports without music or effects may be silent. Use `--font` with a local CJK font if text fails.

[Home](../README.en.md) · [Shot menu](expressions.en.md) · [Track settings](tracks.en.md)

Decide what should survive the cut. For a custom scene beyond the supported tracks, use an independent implementation.

## Reproduce a known comparison

Open `reference/nasdaq.mp4` to watch offline. For a new film, ask your AI assistant to prepare sourced prices, a storyboard and audio under projects/cut/. Run commands from the repository root with Python 3.10+. Use `--font` with a local CJK font if needed.

```sh
python -m pip install -r renderer/requirements.txt
python reference/render.py -o my-nasdaq.mp4
```

## Check data before styling

Use UTF-8 CSV with date, close and beat. Start at beat zero without effects. Dates and beats increase strictly. Include time for same-day quotes. Optional columns are low, high, event, chapter, detail and effect. Use lift or burst on a rise, strike on a fall. `--offset` locates the first beat in the film. `--music-start` sets the source in-point in seconds. `--music-gain` sets the level.

Replace example paths, BPM and times with your own. Inspect first, preview frames, then export.

The following three commands assume those local files and at least nine seconds of footage. Keep the same `--linear` and `--opening` settings in preview, inspection and export. The default uses positive prices on a log scale. Zero and negative prices require a linear scale.

```sh
python renderer/market_cinema.py projects/cut/story.csv --scene projects/cut/scene.json --bpm 108 --inspect
python renderer/preview.py projects/cut/story.csv --scene projects/cut/scene.json --at 1 3 6 9 -o projects/cut/frames.png
python renderer/market_cinema.py projects/cut/story.csv --title "My story" --scene projects/cut/scene.json --music projects/cut/song.wav --sfx-dir projects/cut/sfx --bpm 108 --fps 60 --width 1080 -o projects/cut/film.mp4
```

## Check sound and rights

The reference uses the built-in Tideglass score with local recordings. Edit CARDS and RecordLine in [the shot script](../reference/render.py) for its text and horizontal record line. Rebuilding defaults to synthesized effects unless a recording directory is supplied. Scene mode uses explicit audio inputs. Match one WAV, FLAC, MP3 or M4A per required role. Pixabay search IDs include kick 455285, fireworks 443169, electric 386160, thunder 464187 and zoom 452953. Keep [licensing records](https://pixabay.com/service/license-summary/) for the material you use.

## Migrating older work

Source files and requirements now live under renderer/. To run tests, change to that directory and run `python -m unittest discover -s tests`. Older packages remain available under [Releases](https://github.com/wyf345/chartflare/releases).