<div align="center">

<img src="assets/chartflare.svg" alt="ChartFlare" width="300">

**Turn market history into cinematic motion.**

[简体中文](README.md) · [English](README.en.md) · [SSE-02](SSE-02.md) · [Download ZIP](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip)

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![MIT License](https://img.shields.io/badge/License-MIT-2ea44f) ![Offline](https://img.shields.io/badge/Rendering-Offline-475569)

</div>

![Four frames from the ChartFlare Python renderer](storyboard.png)

**ChartFlare** turns a CSV into a vertical market film. Set the beat for each headline and price move. The camera follows the chart, then pulls back to reveal the whole story.

The fictional offshore wind index above tells a story in two beats. At beat 18 a typhoon shuts down the turbines. At beat 20.25 the index drops from 79 to 61 and lightning strikes. The gap gives viewers time to read the headline.

## Why ChartFlare?

- **Event-driven:** schedule headlines, price changes and effects independently.
- **Cinematic camera:** follow the chart and pull back for the full story.
- **Offline rendering:** export a vertical MP4 from CSV without market API keys.

## Try before installing

[Download the standalone HTML preview](https://raw.githubusercontent.com/wyf345/chartflare/main/docs/index.html), save as `index.html`, and open in your browser. Play, pause or scrub the fictional timeline. This illustrates beat mapping; it is not the full video renderer.

## Run the demo

Extract the ZIP and open a terminal in the project folder. Use Python 3.10 or later.

```sh
python -m pip install -r requirements.txt
python preview.py example.en.csv --title "Offshore Wind"
python market_cinema.py example.en.csv --title "Offshore Wind"
```

- **preview.png** shows four frames. The renderer looks for a lift, a burst and a strike, fills gaps with time samples and ends on the overview.
- **demo.mp4** runs for about 20.6 seconds with synthesized drums, fireworks and thunder. Music is optional. The default is 540 × 960 at 30 fps, with H.264 video and AAC audio.

Rendering works offline after installation. No API keys are needed. Use a new output name with `-o` on subsequent runs. For the Chinese demo, install Microsoft YaHei, PingFang or Noto Sans CJK. Both commands accept `--font` with a local font path.

To reproduce the four Chinese storyboard shots above, specify times in seconds. Each time snaps to the nearest frame.

```sh
python preview.py --at 6.42 9.48 11.27 20.5 -o shots.png
```

## Tell your own story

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
| date | Increasing YYYY-MM-DD dates |
| close | Positive price in consistent units, adjusted on the same basis |
| beat | Increasing beat numbers starting at zero. Fractions are welcome |
| low / high | Optional interval extremes. Each defaults to close |
| event | Optional headline of up to 34 characters. Stays until the next headline |
| effect | Optional `lift` or `burst` on a rise, `strike` on a fall. Leave the first row blank for this field |

```sh
python preview.py story.csv --title "Wind power" --bpm 104 -o story.png
python market_cinema.py story.csv --title "Wind power" --bpm 104 -o story.mp4
```

Beat 8 arrives at 4 seconds at 120 BPM. The final camera move takes four more beats. Prices use a log scale. Samples are spaced equally regardless of calendar gaps. Bars join successive closes. The top readout shows the latest reached price and the change since the first point.

## Score the film

```sh
python market_cinema.py story.csv --title "Wind power" --music song.wav --bpm 104 --offset 0.3 --fx-gain 0.85 --width 1080 --fps 60 -o final.mp4
```

Use a track you have permission to use. It plays continuously from the beginning at its original speed and fades at the end. The command rejects short tracks. Here, the first beat lands 0.3 seconds into the music. Match the BPM, offset and frame rate when previewing.

Choose a width of 540 or 1080, 24/30/60 fps and an effects gain from 0 to 2. Keep the final data point within 15 minutes. Supply your own data and tempo. ChartFlare does not fetch quotes or detect beats.

## Explore the code

[Timeline](timeline.py) · [Camera and effects](visuals.py) · [Audio and export](market_cinema.py) · [Production notes in Chinese](SSE-02.md)

Run `python -m unittest -v` to test the project. Please use a small fictional CSV when reporting issues.

[MIT License](LICENSE) · The storyboard is generated from the included fictional data.

