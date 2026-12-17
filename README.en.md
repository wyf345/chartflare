<div align="center">

<img src="assets/chartflare.svg" alt="ChartFlare" width="300">

**Turn market history into cinematic motion.**

[简体中文](README.md) · [English](README.en.md) · [SSE-02](SSE-02.md) · [Download ZIP](https://github.com/wyf345/chartflare/archive/refs/heads/main.zip)

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![MIT License](https://img.shields.io/badge/License-MIT-2ea44f) ![Offline](https://img.shields.io/badge/Rendering-Offline-475569)

</div>

![Four frames from the ChartFlare Python renderer](storyboard.png)

## Make data tell a story.

ChartFlare is an open-source tool for cinematic market animations. Arrange prices, key events and musical beats on one timeline, then render them into a vertical video.

Show more than the move. Tell the story behind it.

| Narrative | Camera | Rhythm |
| :--- | :--- | :--- |
| Reveal key events at the right moment | Follow the chart, then pull back for the bigger picture | Time breakthroughs, declines and effects to the beat |

## From data to film

**CSV data → Events and beats → Animated render → MP4 video**

The storyboard above uses a fictional offshore wind index. A typhoon warning appears before the price drops and lightning strikes. Independent timing gives viewers room to follow the story.

[Try the interactive preview (download HTML)](https://raw.githubusercontent.com/wyf345/chartflare/main/docs/index.html) · [Explore sample data](example.en.csv)

> Save the HTML and open it in a browser to play, pause or scrub the timeline. The preview includes the final audio mix. Render with Python for full camera motion and effects.

## Quick start

Requires Python 3.10+. Download and extract the project, open a terminal in its folder, and run:

```sh
python -m pip install -r requirements.txt
python preview.py example.en.csv --title "Offshore Wind"
python market_cinema.py example.en.csv --title "Offshore Wind"
```

Two files are generated:

| File | Output |
| --- | --- |
| `preview.png` | Four key frames for a quick storyboard review |
| `demo.mp4` | A 20.6-second vertical video with synthesized sound effects |

Works offline after installation. No API keys required.

## Generate a starter pack

Run `python starter.py` after installation. Each new `chartflare-*` folder contains a scored fictional film and four reusable WAVs. Use `python starter.py --audio-only` to skip video encoding.

[Tideglass and the cues](starter.py) are synthesized locally. The continuous 108 BPM score thins out at beat 18 and resolves at beat 33. Use `lift` for a low drum and sparks, `burst` for fireworks or `strike` for lightning and thunder in the CSV effect column. Each cue is also exported separately.

For real data, [download NASDAQCOM.csv](https://fred.stlouisfed.org/graph/fredgraph.csv?id=NASDAQCOM) and run `python starter.py --nasdaq NASDAQCOM.csv`. Up to 45 closes are sampled evenly by observation number over 33 beats. Only selected interval moves of at least 2.5% receive effects. Sampling can omit extremes. Add verified headlines to the resulting `sampled.csv` yourself. Review [source and usage notes](https://fred.stlouisfed.org/series/NASDAQCOM) before publishing. Third-party prices are not bundled.

## Create your own film

Copy [example.en.csv](example.en.csv) to `story.csv`, enter your own prices, events and beats, then run:

```sh
python market_cinema.py story.csv --title "My Market Story" -o story.mp4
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

[Production notes (Chinese)](SSE-02.md) · [Changelog](CHANGELOG.md) · [Timeline](timeline.py) · [Camera and effects](visuals.py) · [Audio and export](market_cinema.py)

Run `python -m unittest -v` to execute the tests. Feedback and reproducible issues are welcome.

<div align="center">

If ChartFlare is useful to you, consider giving the project a Star ⭐

[MIT License](LICENSE) · The storyboard uses the included fictional data.

</div>
