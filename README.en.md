<div align="center">

<img src="assets/chartflare.svg" alt="ChartFlare" width="300">

**Turn market history into cinematic motion.**

[简体中文](README.md) · [English](README.en.md) · [SSE-03](SSE-03.en.md) · [Download ZIP](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip)

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![MIT License](https://img.shields.io/badge/License-MIT-2ea44f) ![Offline](https://img.shields.io/badge/Rendering-Offline-475569)

</div>

**ChartFlare** turns a price CSV, headlines and musical beats into a vertical 9:16 film. The camera follows the price line through rallies and selloffs, then pulls back to reveal the full history.

[Download ZIP with audio demo](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip) · [Quick start](#quick-start) · [Import Nasdaq data](#import-nasdaq-data) · [Layered sound effects](#layered-sound-effects) · [Recommended playlist](#recommended-playlist)

![Four frames showing a rise, breakout, lightning strike and closing wide shot](storyboard.png)

**Listen first.** Extract the ZIP, open `chartflare-main/docs/index.html` in your browser and press **Play**. No Python installation is needed.

 In the fictional offshore wind story, a typhoon shuts down the turbines at 10 seconds. At 11.25 seconds the index falls from 79 to 61 and thunder hits. The gap gives viewers time to read the headline.

The web demo pairs a simplified chart with a finished mix of *Tideglass* and five recorded effects. Render an MP4 for full camera motion, particles and lightning. See [Layered sound effects](#layered-sound-effects) to add the same recordings locally.

## Quick start

Install Python 3.10 or later and extract the [project ZIP](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip). Open a terminal in the folder containing `starter.py`.

```sh
python -m pip install -r requirements.txt
python starter.py
```

Play **`film.mp4`** in the new `chartflare-*` folder printed in the terminal. The 20.6-second demo uses Chinese captions, the 108 BPM *Tideglass* score and synthesized effects by default. Each run creates a fresh folder. Rendering works offline after installation with no API key.

## One call, two islands, six strikes

A proposed cut comes back unsigned. The grid operator calls both islands at once. A check mark appears, the operator blinks, and the price drops through zero. Watch the gap widen with each beat.

```sh
python cinema_demo.py --relay --en
```

Open `relay.en.scene.mp4`. The fictional demo uses the built-in score. Add your own recordings with `--sfx-dir assets/sfx`. [Adapt a shot](PLAYBOOK.en.md) · [Edit the scene](examples/relay.en.scene.json)

## v1.1.0 · Let the headline stay on screen

Who buys the island’s power when the cable goes down? Keep the wind farm on the left, switch the buyer on the right and break the route on the map. Prices keep moving to the beat. The final shot compares both markets on the same day.

![Island power, cable repairs, negative prices and the closing comparison](examples/scene-en.jpg)

```sh
python cinema_demo.py --scene --en
```

Open `island.en.scene.mp4`. This command uses the built-in Tideglass score. For a cut with effects, download the English MP4 from the [GitHub release](https://github.com/wyf345/chartflare/releases/tag/v1.1.0). The [scene guide](SCENES.en.md) covers custom music, recordings and timing each layer independently.

## Start at the turning point

Why would a power producer pay to sell electricity? A fictional island market drops below zero. Rewind to the wind farm launch, then follow a factory closure, a cable outage and the return of exports.

![Four rendered frames showing the prologue, rewind, wind farm and negative price](examples/island-en.jpg)

After installing the dependencies above, run `python cinema_demo.py --en` to render a 21-second scored film to `island.en.mp4`. Omit `--en` for Chinese. For a custom cut, start with the effects-only command below and optionally add your own music.

```bash
python market_cinema.py examples/island.en.csv --linear --opening examples/island.en.json --bpm 108 --title "Island power / fictional" -o my-cut.mp4
```

- In the [CSV](examples/island.en.csv), `chapter` persists until replaced. `event` and its optional `detail` form a title and supporting line. Limits are 24, 34 and 60 characters. Pair chapter changes with a new event to replace the previous title. Timestamps and beats must each increase.
- The [opening plan](examples/island.en.json) counts data rows from zero, excluding the header. Play `start` through `end` in `beats` beats. Travel back to `land` over `rewind` beats, then play forward. Use 0 ≤ land ≤ start < end, 1–128 beats per section, and 1–38 characters each for `hook` and `back`. Name the actual destination in back. Quotes disappear during rewind. A moving light and separate sound cue signal the change in direction. Omit --opening for a chronological cut.
- Positive prices use a logarithmic axis by default. `--linear` accepts signed prices, marks zero when in view and shows the absolute price difference from the main story's opening row. Identify contract changes. Use one scale per film.
- Both the renderer and `preview.py` accept `--opening`, `--linear` and `--scene`. The web player covers the base example. Check the entire score after changing the opening. See [SSE-03](SSE-03.en.md).

## Generate a starter pack

The same folder includes four synthesized WAVs you can use separately. They contain the score (`Tideglass.wav`), a low drum (`lift.wav`), fireworks (`burst.wav`) and thunder (`strike.wav`).

| Goal | Command | Output |
| --- | --- | --- |
| Generate audio only | `python starter.py --audio-only` | Four WAVs in a fresh folder |
| Check four frames | `python preview.py example.en.csv --title "Offshore Wind"` | `preview.png` |
| Hear effects without music | `python market_cinema.py example.en.csv --title "Offshore Wind"` | `demo.mp4` |

## Import Nasdaq data

Save the [FRED CSV](https://fred.stlouisfed.org/graph/fredgraph.csv?id=NASDAQCOM) as `NASDAQCOM.csv` in the project folder.

```sh
python starter.py --nasdaq NASDAQCOM.csv
```

Up to 45 closes are sampled evenly by observation number over 33 beats. Only selected interval moves of at least 2.5% receive effects. Sampling can omit extremes. Add verified headlines to the resulting `sampled.csv` yourself. Review [source and usage notes](https://fred.stlouisfed.org/series/NASDAQCOM) before publishing. Third-party prices are not bundled.

## Create your own film

Copy [example.en.csv](example.en.csv) to `story.csv`, enter your own prices, events and beats, and save as UTF-8. This first cut uses effects only. See the advanced guide to add music.

```sh
python market_cinema.py story.csv --title "My Market Story" -o first-cut.mp4
```

Customize the music, resolution, frame rate and timing as needed. See the advanced guide for details.

<details>
<summary><b>Advanced guide · CSV format, music and high-resolution export</b></summary>

### CSV format and timeline

Copy [example.en.csv](example.en.csv) to `story.csv` and save it as UTF-8. Select and verify your own price points and headlines before editing. An event can provide context without implying that it caused the move.

```csv
date,close,low,high,beat,event,effect
2024-01-02,10,9,11,0,Factory opens,
2024-02-05,14,10,15,4,First shipment,lift
2024-03-06,22,13,23,8,,burst
2024-04-09,16,15,22,12,Production stops,strike
```

| Column | Meaning |
| --- | --- |
| date | YYYY-MM-DD, in chronological order |
| time | For multiple observations on a date, supply HH:MM or HH:MM:SS on every row that day. Use one time zone and strictly increasing timestamps |
| close | Positive by default, in consistent units, adjusted on the same basis |
| beat | Increasing beat numbers starting at zero. Fractions are welcome |
| low / high | Optional interval extremes. Each defaults to close |
| event | Optional headline of up to 34 characters. Stays until the next headline |
| effect | Optional `lift` or `burst` on a rise, `strike` on a fall. Leave the first row blank for this field |

```sh
python preview.py story.csv --title "Wind power" --bpm 104 -o story.png
python market_cinema.py story.csv --title "Wind power" --bpm 104 -o story.mp4
```

Beat 8 arrives at 4 seconds at 120 BPM. The final camera move takes four more beats. By default, prices use a log scale. Samples are spaced equally regardless of calendar gaps. Bars join successive closes. The top readout shows the latest reached price and the change since the first point.

### Music and high-resolution export

```sh
python market_cinema.py story.csv --title "Wind power" --music song.wav --bpm 104 --offset 0.3 --fx-gain 0.85 --width 1080 --fps 60 -o final.mp4
```

Use a track you have permission to use. It plays continuously from the beginning at its original speed and fades at the end. The command rejects short tracks. Here, the first beat lands 0.3 seconds into the music. Match the BPM, offset and frame rate when previewing.

Choose a width of 540 or 1080, 24/30/60 fps and an effects gain from 0 to 2. Keep the final data point within 15 minutes. Supply your own data and tempo. ChartFlare does not fetch quotes or detect beats.

</details>

<details>
<summary><b>Fonts and storyboard reproduction</b></summary>

```sh
python preview.py --at 6.42 9.48 11.27 20.5 -o shots.png
```

To reproduce the Chinese storyboard, use Microsoft YaHei, PingFang or Noto Sans CJK. Both commands accept `--font` with a local font path. Existing output files are preserved; use `-o` to choose a new filename.

</details>

## Layered sound effects

This section covers the original mode. In scene mode, effects require an explicit `--sfx-dir`. See the [scene guide](SCENES.en.md).

The downloaded HTML plays the finished **Tideglass** mix with five recorded layers. The four playlist songs are excluded. Python renders synthesize cues offline, including the final zoom. To add your own recordings, place any of these files in `assets/sfx/` beside the project code. Both render commands load them automatically. Check the **Local SFX** line in the terminal. A gain of zero mutes effects.

| Local filename | Pixabay ID | Trigger |
| --- | --- | --- |
| kick.mp3 | 455285 | Lift and burst |
| fireworks.mp3 | 443169 | Light bloom or double burst |
| electric.mp3 | 386160 | Lightning contact |
| thunder.mp3 | 464187 | 35 ms after contact |
| zoom.mp3 | 452953 | Closing pullback |

MP3, WAV and FLAC are supported, including filenames ending in a hyphen and the ID. The standalone WAV exports remain synthetic. Recordings in the demo are subject to the [Pixabay license](https://pixabay.com/service/license-summary/) and are excluded from the code license. Keep local recordings out of commits.

## Recommended playlist

For a sustained rally, try **SLAVA FUNK!** first. Pick one continuous build, place successive breakouts on strong beats and save the biggest hit for last. Let the track play through brief pullbacks.

| Track | Artists | Editing idea |
| --- | --- | --- |
| SLAVA FUNK! | MVSTERIOUS, Hxmr, yngastrobeatz, EVO | Build up the drums and fireworks with each breakout |
| SLOW MOTION (CASTLE. Remix) | Jonah Marais, Castle. | Give viewers time to read each turning point in a long history |
| DOMAIN | CHASHKAKEFIRA, DJ PXRPLE, DJ YHR | Reveal the headline first and hold the lightning for the drop |
| BRODYAGA FUNK | Eternxlkz | Land the first strong rebound on a downbeat |

**Source the music yourself and check permissions for your intended use.** No audio or download links for these tracks are included. Try one song per film and measure BPM and first-beat offset on your copy.

## Project resources

[Previous standard (Chinese)](SSE-02.md) · [Changelog](CHANGELOG.md) · [Timeline](timeline.py) · [Camera and effects](visuals.py) · [Audio and export](market_cinema.py)

Run `python -m unittest -v` to execute the tests. Feedback and reproducible issues are welcome.

<div align="center">

If ChartFlare is useful to you, consider giving the project a Star ⭐

[MIT License](LICENSE) · The storyboard uses the included fictional data.

</div>